import java.io.File;
import java.io.InputStream;
import java.io.PrintStream;
import java.util.Collections;
import java.util.Map;
import java.util.TreeMap;
import javax.xml.stream.XMLOutputFactory;
import javax.xml.stream.XMLStreamWriter;
import org.apache.tools.ant.Location;
import org.apache.tools.ant.MagicNames;
import org.apache.tools.ant.Project;
import org.apache.tools.ant.ProjectHelper;
import org.apache.tools.ant.Target;
import org.apache.tools.ant.Task;

/** Call Ant's own project loader, with the same build file properties as its CLI. */
public class AntModel {
    public static void main(String[] args) throws Exception {
        File buildFile = new File(args[0]).getAbsoluteFile();
        PrintStream model = System.out;
        // Ant evaluates top-level tasks, including imports. Keep their output off the model stream.
        System.setOut(System.err);
        System.setIn(InputStream.nullInputStream());

        Project project = new Project();
        project.init();
        project.setUserProperty(MagicNames.ANT_FILE, buildFile.getAbsolutePath());
        project.setUserProperty(MagicNames.ANT_FILE_TYPE, MagicNames.ANT_FILE_TYPE_FILE);
        ProjectHelper.configureProject(project, buildFile);

        XMLStreamWriter output = XMLOutputFactory.newFactory().createXMLStreamWriter(model, "UTF-8");
        output.writeStartDocument("UTF-8", "1.0");
        output.writeStartElement("targets");
        text(output, "project", project.getName());
        for (Map.Entry<String, Target> entry : new TreeMap<>(project.getTargets()).entrySet()) {
            String name = entry.getKey();
            // The empty implicit target and dash-prefixed targets are not callable on Ant's CLI.
            if (name.isEmpty() || name.startsWith("-")) {
                continue;
            }
            Target target = entry.getValue();
            Location location = target.getLocation();
            output.writeStartElement("target");
            output.writeAttribute("line", Integer.toString(location.getLineNumber()));
            text(output, "name", name);
            text(output, "file", location.getFileName());
            for (String dependency : Collections.list(target.getDependencies())) {
                text(output, "needs", dependency);
            }
            // The tasks the target runs itself, as Ant names them, not run: `junit` and `junitlauncher` run tests.
            for (Task task : target.getTasks()) {
                text(output, "task", task.getTaskName());
            }
            output.writeEndElement();
        }
        output.writeEndElement();
        output.writeEndDocument();
        output.close();
    }

    private static void text(XMLStreamWriter output, String name, String value) throws Exception {
        if (value != null) {
            output.writeStartElement(name);
            output.writeCharacters(value);
            output.writeEndElement();
        }
    }
}
