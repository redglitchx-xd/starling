#!/usr/bin/env python3
"""Run a CI command, echo output, and annotate the tail on failure.

Annotations make compiler diagnostics visible through the GitHub checks API when
runner log downloads are inaccessible. The original command's exit status is kept.
"""
from collections import deque
import subprocess
import sys


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: annotate_failure.py command [args...]")
    try:
        process = subprocess.Popen(
            sys.argv[1:], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, errors="replace", bufsize=1,
        )
    except OSError as error:
        print(f"::error::{error}", flush=True)
        return 1
    tail = deque(maxlen=200)
    assert process.stdout is not None
    for line in process.stdout:
        print(line, end="", flush=True)
        tail.append(line[-4000:])
    result = process.wait()
    if result:
        text = "".join(tail)[-30000:] or "Command produced no output."
        for start in range(0, len(text), 6000):
            chunk = text[start:start + 6000].replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
            print(f"::error::{chunk}", flush=True)
    return result if result >= 0 else 128 - result


if __name__ == "__main__":
    sys.exit(main())
