package daodan.progress;

import java.io.File;
import java.util.Properties;

import org.apache.maven.eventspy.AbstractEventSpy;
import org.apache.maven.execution.ExecutionEvent;
import org.apache.maven.plugin.MojoExecution;
import org.apache.maven.plugin.PluginParameterExpressionEvaluator;
import org.codehaus.plexus.component.configurator.expression.ExpressionEvaluationException;
import org.codehaus.plexus.util.xml.Xpp3Dom;

/**
 * Runs inside Maven: how many of the modules it builds have ended and, where it builds one, how many of its tests
 * (`Tests`). An extension in the `lib/ext` of the Maven that Daodan brought ("Guide to using Extensions"), which Maven
 * tells what it does (`AbstractEventSpy`, one of its "Lifecycle Extension Points"): the project's own extensions and
 * options stay as they are. Maven's output says the module too (`Building cart 1.0 [2/4]`), as it starts and only to
 * who reads that output, which in most steps is the phase's own. Tried on 3.0.5, 3.1.1, 3.2.5, 3.3.9, 3.5.4, 3.6.3,
 * 3.8.8, 3.9.11, 3.10.0 and 4.0.0-rc-7.
 */
public final class Modules extends AbstractEventSpy {
    // Surefire's and Failsafe's user property for more entries of the tests' class path: a project that gives it, or
    // whose POM lists the entries, keeps its own.
    private static final String ENTRIES = "maven.test.additionalClasspath";
    // Where one JVM runs all the tests: each of more JVMs would count its own.
    private static final String[][] ONE_JVM = {{"forkCount", "1"}, {"reuseForks", "true"}, {"forkMode", "once"}};

    private int done;
    private int total;   // 0: a build that counts started this Maven

    @Override
    public synchronized void onEvent(Object event) throws ExpressionEvaluationException {
        if (!(event instanceof ExecutionEvent)) {
            return;
        }
        ExecutionEvent told = (ExecutionEvent) event;
        switch (told.getType()) {
            case SessionStarted:
                total = Count.last().isEmpty() ? told.getSession().getProjects().size() : 0;
                break;
            case ProjectSucceeded:
            case ProjectFailed:
            case ProjectSkipped:
                done++;
                break;
            case MojoStarted:
                if (total == 1) {
                    countTests(told);
                }
                return;
            case SessionEnded:
                if (total > 0) {
                    Count.say("");
                }
                return;
            default:
                return;
        }
        if (total > 0) {
            Count.say(total > 1 ? "modules " + done + " " + total : "-");
        }
    }

    /** Before a goal that takes them, one more entry of the tests' class path: the folder of `Tests`. */
    private static void countTests(ExecutionEvent told) throws ExpressionEvaluationException {
        MojoExecution goal = told.getMojoExecution();
        Xpp3Dom given = goal.getConfiguration();
        File listener = new File(System.getProperty("user.home"), ".daodan-progress/Tests");
        if (given == null || given.getChild("additionalClasspathElements") == null || !listener.isDirectory()) {
            return;
        }
        PluginParameterExpressionEvaluator values = new PluginParameterExpressionEvaluator(told.getSession(), goal);
        for (String[] one : ONE_JVM) {
            Xpp3Dom set = given.getChild(one[0]);
            Object value = set == null || set.getValue() == null ? null : values.evaluate(set.getValue(), String.class);
            if (value != null && !one[1].equals(value.toString())) {
                return;
            }
        }
        Properties properties = told.getProject().getProperties();
        properties.setProperty(ENTRIES, properties.getProperty(ENTRIES, listener.getPath()));
        Count.say("-");   // the count that a killed JVM of the goal before left
    }
}
