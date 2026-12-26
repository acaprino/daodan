"""pytest plugin: how many of the tests to run have ended, for whoever started pytest (`tool_progress`). The container
carries it into an environment of the project's, so it is of the standard library and pytest alone.

    DAODAN_PROGRESS=<file> python -m pytest      ->  the file has `tests 612 1840`, and an empty line when pytest ends

The total is what pytest will run, after its own selection (`pytest_collection_finish`). Under pytest-xdist the
controller collects nothing: each worker tells it what it collected, the same tests for all, and each end reaches it as
usual. The variable is taken away as it is read, so the pytest a test starts, and xdist's workers, count nothing.
A suite that runs pytest more than once starts again from zero.

CPU and memory: it counts none and sizes nothing. One short write to a file as each test ends.

`pragma: no cover` on each statement of the module: a project that asks for its coverage without saying of what
(`pytest --cov --cov-fail-under=100`) has every file outside the installed packages measured, this one with them.
"""
import os  # pragma: no cover

import pytest  # pragma: no cover

_open, _write, _close = os.open, os.write, os.close  # pragma: no cover (a test may replace them)


class Count:  # pragma: no cover
    def __init__(self, path):
        self.path, self.done, self.total = path, set(), 0

    def say(self):
        if self.total:
            self.write(b"tests %d %d\n" % (min(len(self.done), self.total), self.total))

    def write(self, line):
        try:
            file = _open(self.path, os.O_WRONLY | os.O_APPEND)
            try:
                _write(file, line)
            finally:
                _close(file)
        except OSError:
            pass  # how far the tests are is never a reason to stop them

    @pytest.hookimpl(optionalhook=True)
    def pytest_collection_finish(self, session):
        self.total = len(session.items)
        self.say()

    @pytest.hookimpl(optionalhook=True)
    def pytest_xdist_node_collection_finished(self, ids):
        self.total = len(ids)
        self.say()

    @pytest.hookimpl(optionalhook=True)
    def pytest_runtest_logfinish(self, nodeid):
        self.done.add(nodeid)  # by its name: a test tried again ends more than once
        self.say()

    @pytest.hookimpl(optionalhook=True)
    def pytest_unconfigure(self):
        self.write(b"\n")  # no count any more: the command can go on with something else


def pytest_configure(config):  # pragma: no cover
    path = os.environ.pop("DAODAN_PROGRESS", None)
    if path:
        config.pluginmanager.register(Count(path), "daodan-progress-count")
