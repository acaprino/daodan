"""How many of the tests to run have ended, for whoever started pytest, unittest or Django's tests (`tool_progress`). The
container carries it into an environment of the project's, so it is of the standard library and of the tool alone. That
leaves out the reports that exist, pytest-reportlog and unittest-xml-reporting, which are packages to install there. The
second writes only once all the tests have ended.

    DAODAN_PROGRESS=<file> python -m pytest                    with the module `daodan_progress` among its plugins
    DAODAN_PROGRESS=<file> python -m daodan_progress discover  in the place of `python -m unittest discover`
    DAODAN_PROGRESS=<file> python manage.py test --testrunner=daodan_progress.Runner

        ->  the file has `tests 612 1840`, and an empty line when the tests end

pytest: the total is what it will run, after its own selection (`pytest_collection_finish`). Under pytest-xdist the
controller collects nothing: each worker tells it what it collected, the same tests for all, and each end reaches it as
usual. A suite that runs pytest more than once starts again from zero.

unittest and Django: the total is what they loaded (`countTestCases`), and a test has ended when its result hears so
(`stopTest`). The tests of a class whose `setUpClass` fails never start: that count ends below its total. Django keeps
what the project's TEST_RUNNER does, and with `--parallel` hears of the tests of a class together, as the class ends.

The variable is taken away as it is read, so the pytest a test starts, and xdist's workers, count nothing.

CPU and memory: it counts none and sizes nothing. One short write to a file as each test ends.
"""
import os
import sys

_open, _write, _close = os.open, os.write, os.close  # a test may replace them


class Count:
    def __init__(self, path):
        self.path, self.total = path, 0

    def say(self, done):
        if self.total:
            self.write(b"tests %d %d\n" % (min(done, self.total), self.total))

    def write(self, line):
        try:
            file = _open(self.path, os.O_WRONLY | os.O_APPEND)
            try:
                _write(file, line)
            finally:
                _close(file)
        except OSError:
            pass  # how far the tests are is never a reason to stop them


def pytest_configure(config):
    path = os.environ.pop("DAODAN_PROGRESS", None)
    if not path:
        return
    import pytest  # not above: where unittest or Django runs the tests there may be none

    count, ended, optional = Count(path), set(), pytest.hookimpl(optionalhook=True)

    class Plugin:
        @optional
        def pytest_collection_finish(self, session):
            count.total = len(session.items)
            count.say(len(ended))

        @optional
        def pytest_xdist_node_collection_finished(self, ids):
            count.total = len(ids)
            count.say(len(ended))

        @optional
        def pytest_runtest_logfinish(self, nodeid):
            ended.add(nodeid)  # by its name: a test tried again ends more than once
            count.say(len(ended))

        @optional
        def pytest_unconfigure(self):
            count.write(b"\n")  # no count any more: the command can go on with something else

    config.pluginmanager.register(Plugin(), "daodan-progress-count")


def counting(runner):
    """`runner`, a class that runs the tests as unittest's `TextTestRunner`, as one that also counts them."""
    path = os.environ.pop("DAODAN_PROGRESS", None)
    if not path:
        return runner
    count = Count(path)

    class Counting(runner):
        def run(self, test):
            count.total = test.countTestCases()
            try:
                return super().run(test)
            finally:
                count.write(b"\n")

        def _makeResult(self):
            result, done = super()._makeResult(), 0
            stop = result.stopTest

            def stopTest(test):
                nonlocal done
                stop(test)
                done += 1
                count.say(done)

            result.stopTest = stopTest
            count.say(done)
            return result

    return Counting


def __getattr__(name):
    """`Runner`, which Django makes from its name when it knows the project's settings."""
    if name != "Runner":
        raise AttributeError(name)
    from django.conf import settings
    from django.test.utils import get_runner

    global Runner
    project = get_runner(settings)
    Runner = type(name, (project,), {"test_runner": counting(project.test_runner)})
    return Runner


if __name__ == "__main__":  # as `unittest/__main__.py`, with the runner it would choose
    import unittest

    sys.argv[0] = os.path.basename(sys.executable) + " -m unittest"
    unittest.main(module=None, testRunner=counting(unittest.TextTestRunner))
