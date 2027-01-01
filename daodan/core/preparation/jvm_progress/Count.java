package daodan.progress;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import java.util.List;

/**
 * How far a build of the JVM is, for whoever started it (`tool_progress`): a line `modules 3 9` or `tests 12 40` in the
 * file DAODAN_PROGRESS names, `-` while who counts has no number, an empty line once nobody counts. So a Maven that a
 * build starts, or a launcher that a test starts, finds a count under way and adds none of its own.
 *
 * CPU and memory: it counts none and sizes nothing. One short write to a file as each module or test ends.
 */
final class Count {
    private Count() {
    }

    static void say(String count) {
        try {
            Files.write(file(), (count + "\n").getBytes(StandardCharsets.US_ASCII), StandardOpenOption.APPEND);
        } catch (IOException | RuntimeException nobodyWatches) {
            // how far the build is is never a reason to stop it
        }
    }

    static String last() {
        try {
            List<String> said = Files.readAllLines(file(), StandardCharsets.US_ASCII);
            return said.isEmpty() ? "" : said.get(said.size() - 1);
        } catch (IOException | RuntimeException nobodyWatches) {
            return "";
        }
    }

    private static Path file() {
        return Paths.get(System.getenv("DAODAN_PROGRESS"));
    }
}
