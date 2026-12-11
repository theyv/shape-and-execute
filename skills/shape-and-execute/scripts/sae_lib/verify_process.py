"""Supervise one verify command, including when its invoking CLI dies."""

import contextlib
import os
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time


def supervise(command, timeout):
    deadline = time.monotonic() + timeout
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        proc = subprocess.Popen(command, shell=True, stdin=subprocess.DEVNULL,
                                stdout=stdout, stderr=stderr, start_new_session=True)
        try:
            while proc.poll() is None:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                # Only the CLI owns the write end. EOF signals that it exited or was killed.
                if select.select([sys.stdin], [], [], min(0.05, remaining))[0]:
                    return
            code = proc.returncode
        finally:
            # Even a shell that already exited can leave children in its group.
            with contextlib.suppress(ProcessLookupError):
                os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()

        output = sys.stdout.buffer
        output.write(f"{124 if code is None else code}\n".encode())
        if code is None:
            output.write(f"timeout after {timeout} s\n".encode())
        for stream in (stdout, stderr):
            stream.seek(0)
            shutil.copyfileobj(stream, output)


if __name__ == "__main__":
    # The inherited job lock stays open until this process has stopped the command group.
    supervise(sys.argv[1], int(sys.argv[2]))
