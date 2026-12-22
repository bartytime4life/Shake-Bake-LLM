"""Inspect local Linux prerequisites. Supply --build SOURCE OUTPUT to compile generic CUDA."""
import argparse
import json
import platform
import subprocess
import sys
from pathlib import Path

PIN = "2e978aafe3319ac1bcd1f229f055f7f6fd884932"


def run(*args):
    return subprocess.check_output(args, text=True, timeout=60).strip()


def check(report, build):
    report["stage"] = "hardware"
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise ValueError("Requires Linux x86_64")
    gpu = run("nvidia-smi", "--query-gpu=name,compute_cap,driver_version,memory.free",
              "--format=csv,noheader,nounits")
    report["devices"] = gpu.splitlines()
    if not any("RTX 5080" in line and line.split(",")[1].strip() == "12.0"
               for line in gpu.splitlines()):
        raise ValueError("No RTX 5080 SM120 detected")
    report["stage"] = "toolchain"
    report["nvcc"] = run("nvcc", "--version")
    report["cmake"] = run("cmake", "--version").splitlines()[0]
    if "sm_120" not in run("nvcc", "--list-gpu-code").split():
        raise ValueError("nvcc lacks sm_120")
    if not build:
        report["stage"] = "preflight_pass"
        return
    src, out = map(Path.resolve, build)
    report["stage"] = "source"
    if run("git", "-C", src, "rev-parse", "HEAD") != PIN or run(
            "git", "-C", src, "status", "--porcelain", "--ignored"):
        raise ValueError("Use a clean, dedicated v0.10.1 checkout")
    if out == src or src in out.parents:
        raise ValueError("Choose an output directory outside the source")
    out.mkdir(mode=0o700)
    report["stage"] = "configure"
    subprocess.run(["cmake", "-S", src, "-B", out, "-DGGML_CUDA=ON",
                    "-DCMAKE_CUDA_ARCHITECTURES=120", "-DBEL_GLIMMER_BASINKV=",
                    "-DLLAMA_BUILD_TESTS=OFF", "-DCMAKE_BUILD_TYPE=Release",
                    "-DFETCHCONTENT_FULLY_DISCONNECTED=ON", "-DLLAMA_BUILD_UI=OFF"],
                   check=True, stdout=sys.stderr)
    report["stage"] = "compile"
    subprocess.run(["cmake", "--build", out, "--target", "bel-server", "-j", "4"],
                   check=True, stdout=sys.stderr)
    report["stage"] = "binary"
    report["version"] = run(out / "bin/bel-server", "--version")
    lib = next((out / "bin").glob("libggml-cuda.so*"), None)
    if not lib or "sm_120" not in run("cuobjdump", "--list-elf", lib):
        raise ValueError("Missing SM120 CUDA image")
    report["stage"] = "generic_build_pass"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", nargs=2, type=Path, metavar=("SOURCE", "OUTPUT"))
    args = parser.parse_args()
    result = dict(commit=PIN, optimized_glimmer="blocked_sm86_only", inference="untested")
    try:
        check(result, args.build)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        result["error"] = str(exc)
    print(json.dumps(result, indent=2))
    sys.exit(int("error" in result))
