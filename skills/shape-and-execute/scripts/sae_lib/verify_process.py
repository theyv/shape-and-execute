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
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
        streams = {proc.stdout: stdout, proc.stderr: stderr}
        code = None
        try:
            # A child can keep either output pipe open after the shell exits.
            while streams or proc.poll() is None:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                ready, _, _ = select.select([sys.stdin, *streams], [], [],
                                            remaining if streams else min(0.05, remaining))
                # Only the CLI owns the write end. EOF signals that it exited or was killed.
                if sys.stdin in ready:
                    return
                for stream in ready:
                    chunk = os.read(stream.fileno(), 64 * 1024)
                    if chunk:
                        streams[stream].write(chunk)
                    else:
                        del streams[stream]
            else:
                code = proc.returncode
        finally:
            # Even a shell that already exited can leave children in its group.
            with contextlib.suppress(ProcessLookupError):
                os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
            proc.stdout.close()
            proc.stderr.close()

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
