"""Offline paired prompt trial. Requires Node and a local GGUF with chat template."""
import argparse
import hashlib
import json
import statistics
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Prefix, task, strict expected answer. Empty prefixes are unchanged controls.
CASES = [
    ("Hello, could you please ", "Return only the port in http://localhost:8798/api.", "8798"),
    ("I would like you to ", "Find the largest integer in 7, 22, 14. Output only digits.", "22"),
    ("Please ", "Calculate 13 + 29. Return only the number.", "42"),
    ("I was wondering if you could ", "Identify the file extension of main.py. Output only the letters.", "py"),
    ("Would you please ", "Give the value of x after x = 4; x *= 3. Reply with digits only.", "12"),
    ("Hey! can you ", "Check whether 17 is even. Reply YES or NO only.", "NO"),
    ("I need you to ", "Return just the second field of alpha,beta,gamma.", "beta"),
    ("Could you ", "List only the missing number in 2, 4, 6, _, 10.", "8"),
    ("I want you to ", "Show only the HTTP status code for Not Found.", "404"),
    ("Hi, would you please ", "Find the first failed job in A:ok B:failed C:failed. Reply with one letter.", "B"),
    ("Please ", "Return only the branch name from git checkout -b feature/abc.", "feature/abc"),
    ("I was wondering if you could ", "Calculate 7 times 9 minus 1. Return only digits.", "62"),
    ("", "Return only the word HOLD.", "HOLD"),
    ("", "What is 6 + 2? Reply with digits only.", "8"),
    ("", "Please return the literal string abc without quotes.", "abc"),
    ("", "Give only the value of a in this JSON: {\"a\":3}", "3"),
    ("", "Please return only the first line below.\nHello\nWorld", "Hello"),
    ("", "Write only the number of letters in cat.", "3"),
    ("", "Return only the smaller of -3 and 2.", "-3"),
    ("", "Output just the last letter of ABC.", "C"),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("gguf", type=Path)
    args = parser.parse_args()
    import llama_cpp

    originals = [prefix + task for prefix, task, _ in CASES]
    script = """
    const optimize = require('./src/shake_bake/web/optimizer.js');
    const inputs = JSON.parse(require('fs').readFileSync(0,'utf8'));
    const times = [];
    for(let i=0;i<10100;i++){
      const start = performance.now();
      const result = optimize(inputs[i % inputs.length]);
      if(i>=100) times.push(performance.now()-start);
    }
    times.sort((a,b)=>a-b);
    console.log(JSON.stringify([inputs.map(optimize),times[9499],process.version]));
    """
    suggestions, p95, node = json.loads(subprocess.check_output(
        ["node", "-e", script], cwd=ROOT, input=json.dumps(originals), text=True))
    if suggestions != [task for _, task, _ in CASES]:
        raise ValueError("unexpected edit")
    with args.gguf.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    model = llama_cpp.Llama(model_path=str(args.gguf), n_threads=3, n_threads_batch=3,
                            n_ctx=512, n_gpu_layers=0, seed=42, verbose=False)

    def run(prompt):
        model.reset()
        start = time.perf_counter()
        response = model.create_chat_completion(messages=[dict(role="user", content=prompt)],
                                                temperature=0, max_tokens=16)
        elapsed = (time.perf_counter() - start) * 1000
        return response["choices"][0]["message"]["content"].strip(), elapsed, response["usage"]

    print(json.dumps(dict(sha256=digest, runtime=llama_cpp.__version__, node=node, rule_p95_ms=p95)))
    run("Return only OK.")
    rows = []
    for i, (prefix, _, expected) in enumerate(CASES):
        arms = [("original", originals[i]), ("optimized", suggestions[i])]
        for arm, prompt in (arms[::-1] if i % 2 else arms):
            answer, ms, usage = run(prompt)
            row = dict(case=i, changed=bool(prefix), arm=arm, answer=answer, correct=answer == expected,
                       ms=ms, **usage)
            print(json.dumps(row), flush=True)
            rows.append(row)
    for arm in ("original", "optimized"):
        group = [r for r in rows if r["arm"] == arm]
        totals = {k: sum(r[k] for r in group) for k in ("correct", "prompt_tokens", "total_tokens")}
        print(json.dumps(dict(arm=arm, median_ms=statistics.median(r["ms"] for r in group), **totals)))


if __name__ == "__main__":
    main()
