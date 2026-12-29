"""Runs the checkers inside the container.

    python3 -m bench.run answers SET...   one process per file; writes /out/answers/<set>.jsonl
    python3 -m bench.run speed SET        all files at once, on 1 and on 4 cores; writes /out/speed.jsonl
"""
import json
import os
import signal
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from .tools import TOOLS, NoResult

FILES, OUT, LIMIT = "/files", "/out", 120
REPEATS = 5


def run(command):
    """-> output, seconds, peak memory of the largest process in MB, exit code or "timeout"."""
    with open("/tmp/stdout", "w+b") as out:
        started = time.perf_counter()
        process = subprocess.Popen(command, stdout=out, stderr=subprocess.DEVNULL, start_new_session=True)
        timed_out = threading.Event()

        def stop():
            timed_out.set()
            os.killpg(process.pid, signal.SIGKILL)

        timer = threading.Timer(LIMIT, stop)
        timer.start()
        _, status, usage = os.wait4(process.pid, 0)
        seconds = time.perf_counter() - started
        timer.cancel()
        process.returncode = os.waitstatus_to_exitcode(status)
        out.seek(0)
        code = "timeout" if timed_out.is_set() else process.returncode
        return out.read(), seconds, usage.ru_maxrss / 1024, code


def answers(name):
    files = sorted(os.listdir(f"{FILES}/{name}"))
    tools = list(TOOLS)
    for tool in tools:  # Fills caches, so that the first file is like the others.
        run(TOOLS[tool].command + [f"{FILES}/{name}/{files[0]}"])
    os.makedirs(f"{OUT}/answers", exist_ok=True)
    with open(f"{OUT}/answers/{name}.jsonl", "w") as log:
        for index, file in enumerate(files):
            turn = index % len(tools)  # Another tool starts each time.
            for tool in tools[turn:] + tools[:turn]:
                raw, seconds, memory, code = run(TOOLS[tool].command + [f"{FILES}/{name}/{file}"])
                row = {"file": file, "tool": tool, "seconds": round(seconds, 4), "mb": round(memory, 1), "exit": code}
                try:
                    if code == "timeout":
                        raise NoResult("timeout")
                    report = TOOLS[tool].read(raw)
                    row |= {"failed": dict(sorted(report.failed.items())), "advice": dict(sorted(report.advice.items()))}
                except NoResult as error:
                    row["none"] = str(error)
                log.write(json.dumps(row) + "\n")
                log.flush()


def speed(name):
    folder = f"{FILES}/{name}"
    files = [f"{folder}/{file}" for file in sorted(os.listdir(folder))]
    cpus = sorted(os.sched_getaffinity(0))
    if len(cpus) < 4:
        raise SystemExit("needs 4 cores")
    with open(f"{OUT}/speed.jsonl", "w") as log:
        for cores in (1, 4):
            os.sched_setaffinity(0, cpus[:cores])
            for repeat in range(REPEATS):
                for tool, spec in TOOLS.items():
                    command = spec.command + spec.batch_args(cores)
                    started = time.perf_counter()
                    if spec.batch == "one":
                        with ThreadPoolExecutor(cores) as pool:
                            list(pool.map(lambda file: silent(command + [file]), files))
                    else:
                        silent(command + ([folder] if spec.batch == "directory" else files))
                    row = {"set": name, "files": len(files), "tool": tool, "cores": cores, "repeat": repeat,
                           "seconds": round(time.perf_counter() - started, 3)}
                    log.write(json.dumps(row) + "\n")
                    log.flush()
    os.sched_setaffinity(0, cpus)


def silent(command):
    code = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    if code not in (0, 1, 2, 6, 9):
        print(f"exit code {code}: {command[0]}", file=sys.stderr)


if __name__ == "__main__":
    if sys.argv[1] == "answers":
        for each in sys.argv[2:]:
            answers(each)
    elif sys.argv[1] == "speed":
        speed(sys.argv[2])
