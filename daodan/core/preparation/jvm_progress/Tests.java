package daodan.progress;

import java.util.HashSet;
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
 */
public final class Tests implements TestExecutionListener {
    private final Set<String> left = new HashSet<>();
    private TestPlan plan;
    private int total;

    @Override
    public synchronized void testPlanExecutionStarted(TestPlan started) {
        if (Count.last().startsWith("tests ")) {
            return;   // a launcher that one of the tests started
        }
        plan = started;
        left.clear();
        for (TestIdentifier root : started.getRoots()) {
            for (TestIdentifier one : started.getDescendants(root)) {
                if (started.getChildren(one).isEmpty()) {
                    left.add(one.getUniqueId());
                }
            }
        }
        total = left.size();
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
            Count.say("tests " + (total - left.size()) + " " + total);
        }
    }
}
