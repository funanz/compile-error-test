#!/usr/bin/env python3
"""
Copyright 2025 funanz
https://opensource.org/license/mit
"""
import sys
import signal
import re
import argparse
import shlex
import multiprocessing
import asyncio

from typing import TypeVar, Any
from collections.abc import (Sequence, Iterable, Iterator, AsyncIterator,
                             Callable, Coroutine)
from argparse import ArgumentParser, RawTextHelpFormatter

DEFAULT_COMPILER = "g++ -std=c++20 -fsyntax-only"
DEFAULT_JOBS = multiprocessing.cpu_count()
DEFAULT_PREFIX = "COMPILE_ERROR_TEST_"

class Options:
    _opt: argparse.Namespace

    def __init__(self, args: Sequence[str]) -> None:
        p = ArgumentParser(description="Compile error test runner.",
                           formatter_class=RawTextHelpFormatter)

        p.add_argument("-c", "--compiler", type=str, default=DEFAULT_COMPILER,
                       help=("compiler command to use\n"
                             f"default: '{DEFAULT_COMPILER}'"))
        p.add_argument("-j", "--jobs", type=int, default=DEFAULT_JOBS,
                       help=("number of parallel jobs to run\n"
                             f"default: {DEFAULT_JOBS} (number of CPU cores)"))
        p.add_argument("-p", "--prefix", type=str, default=DEFAULT_PREFIX,
                       help=("prefix for compile error test names\n"
                             f"default: '{DEFAULT_PREFIX}'"))
        p.add_argument("-v", "--verbose", action="store_true",
                       help="enable verbose output")
        p.add_argument("source_file", type=str, nargs="+",
                       help="source files to test for compile errors")

        self._opt = p.parse_args(args)

    @property
    def compiler(self) -> Sequence[str]: return shlex.split(self._opt.compiler)
    @property
    def jobs(self) -> int: return self._opt.jobs
    @property
    def prefix(self) -> str: return self._opt.prefix
    @property
    def verbose(self) -> bool: return self._opt.verbose
    @property
    def files(self) -> Sequence[str]: return self._opt.source_file

def ansi_red(text: str) -> str:
    if sys.stdout.isatty():
        return f"\x1b[01;31m{text}\x1b[m"
    else:
        return text

class Test:
    _command: Sequence[str]
    _display_name: str
    _file: str

    def __init__(self,compiler: Sequence[str], file: str, test_name: str,
                 prefix: str) -> None:
        self._command = tuple(compiler) + ("-D", test_name, file)
        self._display_name = test_name.removeprefix(prefix)
        self._file = file

    async def run(self, verbose) -> "Test.Result":
        if verbose:
            dest = asyncio.subprocess.PIPE
        else:
            dest = asyncio.subprocess.DEVNULL

        proc = await asyncio.create_subprocess_exec(
            *self._command, stdout=dest, stderr=dest
        )

        if verbose:
            stdout, stderr = await proc.communicate()
            print(shlex.join(self._command))
            print(stdout.decode(), end="")
            print(stderr.decode(), end="")

        return Test.Result(await proc.wait(), self)

    class Result:
        passed: bool
        test: "Test"

        def __init__(self, retcode: int, test: "Test") -> None:
            self.passed = retcode != 0
            self.test = test

        def text(self) -> str:
            status = "OK" if self.passed else ansi_red("Failed")
            return f"{status}\t{self.test._display_name}\t{self.test._file}"

def extract_test_names(file: str, prefix: str) -> Iterator[str]:
    pattern = re.compile(rf"^\s*#\s*(?:if|elif)\s+({re.escape(prefix)}\w*)")
    seen: set[str] = set()

    with open(file) as f:
        for line in f:
            if match := pattern.match(line):
                test_name = match.group(1)
                if test_name not in seen:
                    seen.add(test_name)
                    yield test_name

def extract_tests(files: Iterable[str], prefix: str,
                  compiler: Sequence[str]) -> Iterator[Test]:
    for file in files:
        for test_name in extract_test_names(file, prefix):
            yield Test(compiler, file, test_name, prefix)

T = TypeVar('T')
R = TypeVar('R')

async def amap(func: Callable[[T], Coroutine[Any, Any, R]],
               iterable: Iterable[T], jobs: int) -> AsyncIterator[R]:
    queue = asyncio.Queue[asyncio.Task[R] | None](jobs * 3)
    sem = asyncio.Semaphore(jobs)

    async with asyncio.TaskGroup() as tg:
        async def producer() -> None:
            for item in iterable:
                await sem.acquire()
                task = tg.create_task(func(item))
                task.add_done_callback(lambda _: sem.release())
                await queue.put(task)

            await queue.put(None)

        tg.create_task(producer())

        while (task := await queue.get()) is not None:
            yield await task

async def run_tests(tests: Iterable[Test], verbose: bool, jobs: int) -> bool:
    passed, failed = 0, 0

    results = amap(lambda test: test.run(verbose), tests, jobs)
    async for result in results:
        if result.passed:
            passed += 1
        else:
            failed += 1

        print(result.text(), flush=True)

    print(f"Results: {passed} passed, {failed} failed", file=sys.stderr)
    return failed == 0

async def main() -> int:
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)

    try:
        opt = Options(sys.argv[1:])

        all_tests = extract_tests(opt.files, opt.prefix, opt.compiler)
        all_tests_passed = await run_tests(all_tests, opt.verbose, opt.jobs)

        return 0 if all_tests_passed else 1
    except* asyncio.CancelledError:
        print(file=sys.stderr)
    except* (FileNotFoundError, UnicodeDecodeError) as eg:
        for e in eg.exceptions:
            print(e, file=sys.stderr)
    return 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
