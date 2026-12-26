package daodan.progress;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import org.junit.platform.engine.TestExecutionResult;
import org.junit.platform.launcher.TestExecutionListener;
import org.junit.platform.launcher.TestIdentifier;
import org.junit.platform.launcher.TestPlan;

/**
 * Runs inside the JVM of the tests: how many of those that the JUnit Platform planned have ended. The Platform finds a
 * listener on the class path by itself (docs.junit.org, "Registering a TestExecutionListener"), so JUnit 5 and later,
 * JUnit 4 through Vintage and every other engine of the Platform count alike. The plan is what is known before the
 * first test: a parameterized method, or another container whose tests are known only as it runs, counts once. What a
 * container that ended early held has ended with it. Tried on JUnit 5.4.0, 5.8.2, 5.11.4, 5.14.5 and 6.1.3.
 *
 * A total is of one plan. Where a JVM runs more than one, as Surefire does with the tests it tries again and, since 3.6.1,
 * with each class of a project that has only JUnit 3 and 4 (`JUnitPlatformProvider.runsOneClassAtATime`), no plan is the
 * whole: the count goes on from one to the next, without a total. So a plan of one such class never has a total.
 */
public final class Tests implements TestExecutionListener {
    private static int before;   // in the plans of this JVM that have ended, also those of another launcher

    private final Set<String> left = new HashSet<>();
    private TestPlan plan;
    private int total;
    private boolean whole;

    @Override
    public synchronized void testPlanExecutionStarted(TestPlan started) {
        if (Count.last().startsWith("tests ")) {
            return;   // a launcher that one of the tests started
        }
        plan = started;
        left.clear();
        List<TestIdentifier> classes = new ArrayList<>();
        for (TestIdentifier root : started.getRoots()) {
            classes.addAll(started.getChildren(root));
            for (TestIdentifier one : started.getDescendants(root)) {
                if (started.getChildren(one).isEmpty()) {
                    left.add(one.getUniqueId());
                }
            }
        }
        total = left.size();
        whole = before == 0 && !(classes.size() == 1 && classes.get(0).getUniqueId().startsWith("[engine:junit-vintage]"));
        count();
    }

    @Override
    public void executionSkipped(TestIdentifier one, String reason) {
        end(one);
    }

    @Override
    public void executionFinished(TestIdentifier one, TestExecutionResult result) {
        end(one);
    }

    @Override
    public synchronized void testPlanExecutionFinished(TestPlan finished) {
        if (finished == plan) {
            before += total;
            Count.say("-");
        }
    }

    private synchronized void end(TestIdentifier one) {
        boolean fewer = left.remove(one.getUniqueId());
        if (!left.isEmpty()) {
            for (TestIdentifier under : plan.getDescendants(one)) {
                fewer |= left.remove(under.getUniqueId());
            }
        }
        if (fewer) {
            count();
        }
    }

    private void count() {
        if (total > 0) {
            Count.say("tests " + (before + total - left.size()) + " " + (whole ? total : "-"));
        }
    }
}
