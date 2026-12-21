"""Trusted Linux launcher for the explicitly configured local speech executable."""

import ctypes
import os
import resource
import signal
import sys


def main():
    from .speech import DEADLINE_SECONDS, MAX_OUTPUT_BYTES
    if sys.platform != "linux" or len(sys.argv) != 5:
        return 1
    parent, executable, model, audio = map(int, sys.argv[1:])
    if ctypes.CDLL(None, use_errno=True).prctl(1, signal.SIGKILL, 0, 0, 0) != 0 or os.getppid() != parent:
        return 1
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_OUTPUT_BYTES, MAX_OUTPUT_BYTES))
    resource.setrlimit(resource.RLIMIT_CPU, (DEADLINE_SECONDS * 4, DEADLINE_SECONDS * 4))
    signal.signal(signal.SIGALRM, signal.SIG_DFL)
    signal.alarm(DEADLINE_SECONDS)
    for fd in (executable, model, audio):
        os.set_inheritable(fd, True)
    os.execve(f"/proc/self/fd/{executable}", ["whisper-cli", "-m", f"/proc/self/fd/{model}",
              "-f", f"/proc/self/fd/{audio}", "-nt", "-np", "-ng", "-l", "en", "-t", "4"],
              {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"})
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
