// Exposed synthetic cases. Grade the primary suggestion separately from LLM answers.
const optimize = require('../src/shake_bake/web/optimizer.js');
const cases = [
  ['code', 'Compare the retry handlers.', 'Compare alternatives'],
  ['code', 'Explain why the worker stops.', 'Explain behavior'],
  ['search', 'Where is the config file?', 'Locate evidence'],
  ['code', 'Find the coverage check. Do not edit.', 'Locate evidence'],
  ['documents', 'Provide a summary of the changelog.', 'Summarize'],
  ['troubleshoot', 'Why does startup fail?', 'Diagnose a failure'],
  ['code', 'Implement a retry cap.', 'Propose changes'],
  ['code', 'Audit the diff for mistakes.', 'Review changes'],
  ['search', 'Proceed logically.', 'Locate evidence'],
  ['documents', 'Proceed logically.', 'Review documentation'],
  ['troubleshoot', 'Proceed logically.', 'Diagnose a failure'],
  ['code', 'Proceed logically.', 'Review code'],
  ['code', 'Do not publish this draft.', 'Constraint detected'],
  ['code', 'Create a summary of parser changes.', 'Summarize'],
  ['documents', 'How do the two guides differ?', 'Compare alternatives'],
  ['code', 'Pinpoint the line handling expiry.', 'Locate evidence']
];
const misses = [];
for (const [kind, text, expected] of cases) {
  const actual = optimize.predictIntent(text,kind).split(' · ')[0];
  if (actual !== expected) misses.push({kind,text,expected,actual});
}
const times = [];
for(let i=0;i<10100;i++){
  const [kind,text] = cases[i % cases.length];
  const start = performance.now();
  optimize.predictIntent(text,kind);
  optimize(text);
  if(i>=100) times.push(performance.now()-start);
}
times.sort((a,b)=>a-b);
console.log(JSON.stringify({node:process.version, cases:cases.length,
  correct:cases.length-misses.length, misses, combined_p95_ms:times[9499]},null,2));
