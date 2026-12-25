package daodan.record;

import java.io.BufferedOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.Set;

/**
 * What the instrumented classes call, on the bootstrap class path so every class loader sees it. JDK only.
 *
 * A thread's `pending` is the call site whose instruction is running. A method that starts takes it when the
 * site calls that name and descriptor (or the interface method a lambda or method reference implements; any
 * method for a reflective site) and, the first time for that pair, when the frame under it is the site's method
 * at the site's line: so a method reached through a library frame is not the site's callee. Reflection and lambda
 * frames are passed over, so a method called by reflection or through a lambda object is the site's. From JDK 10
 * the frame is the stack walker's (`Walker`), with its descriptor; on JDK 8 and 9 it is the stack trace's, by class,
 * name and line. The class files are Java 8's.
 * A site that returns still pending ran outside the instrumented classes. Each new fact is one line, written
 * and flushed at once: a killed JVM loses nothing.
 */
public final class Recorder {
    /** Whether the frame under the method that starts is the given method at the given line. */
    public interface Frames {
        boolean at(String className, String methodName, String descriptor, int line);
    }

    private static final class State {
        int pending;
        boolean busy;
    }

    private static final ThreadLocal<State> STATE = new ThreadLocal<State>() {
        @Override
        protected State initialValue() {
            return new State();
        }
    };
    private static final Frames WALKER = walker();
    private static final Object LOCK = new Object();
    /** The signature of a reflective call site (`Method.invoke`): any method but a class initializer. */
    public static final int ANY = 0;
    public static final int CLASS_INIT = 1;

    // Indexed by method id, from 1.
    private static volatile int[] methodSig = new int[1024];
    private static volatile int[][] methodAlias = new int[1024][];
    private static volatile String[] methodClass = new String[1024];
    private static volatile String[] methodName = new String[1024];
    private static volatile String[] methodDesc = new String[1024];
    // Indexed by site id, from 1.
    private static volatile int[] siteSig = new int[1024];
    private static volatile int[] siteMethod = new int[1024];
    private static volatile int[] siteLine = new int[1024];
    private static volatile boolean[] outside = new boolean[1024];
    // The pairs (site, method) already written: open addressing, 0 is empty.
    private static volatile long[] pairs = new long[1 << 12];
    private static int pairCount;
    private static final Set<String> projectClasses = Collections.synchronizedSet(new HashSet<String>());
    private static final Set<String> sqlSeen = new HashSet<String>();
    private static final int MAX_SQL = 4096;
    private static final Set<String> VALUE_WORDS = new HashSet<String>(
        Arrays.asList("LIKE", "ILIKE", "GLOB", "REGEXP", "IS"));
    private static final Set<String> LIST_WORDS = new HashSet<String>(Arrays.asList("VALUES", "IN"));
    private static final Set<String> TABLE_WORDS = new HashSet<String>(
        Arrays.asList("FROM", "JOIN", "INTO", "UPDATE", "TABLE", "VIEW", "WITH", "SELECT", "AS", "ON", "SET"));
    private static final Set<String> SKIP_SQL_WORDS = new HashSet<String>(
        Arrays.asList("BEGIN", "COMMIT", "END", "ROLLBACK", "SAVEPOINT", "RELEASE", "PRAGMA",
            "SET", "SHOW", "DEALLOCATE", "DISCARD", "LISTEN", "UNLISTEN", "NOTIFY", "CHECKPOINT"));

    private static String folder;
    private static String header;
    private static OutputStream out;

    private Recorder() {
    }

    public static void open(String outFolder, String headerLine) {
        folder = outFolder;
        header = headerLine;
    }

    public static void method(int id, String className, String name, String desc, int sig) {
        synchronized (LOCK) {
            if (id >= methodSig.length) {
                int size = Math.max(id + 1, methodSig.length * 2);
                methodAlias = Arrays.copyOf(methodAlias, size);
                methodClass = Arrays.copyOf(methodClass, size);
                methodName = Arrays.copyOf(methodName, size);
                methodDesc = Arrays.copyOf(methodDesc, size);
                methodSig = Arrays.copyOf(methodSig, size);
            }
            methodClass[id] = className;
            methodName[id] = name;
            methodDesc[id] = desc;
            methodSig[id] = sig;
            methodSig = methodSig;  // publishes the entries
            projectClasses.add(className);
        }
    }

    /** `sig`, the interface method a lambda or method reference to method `id` implements, also names it. */
    public static void alias(int id, int sig) {
        synchronized (LOCK) {
            int[] old = methodAlias[id];
            int[] grown = old == null ? new int[1] : Arrays.copyOf(old, old.length + 1);
            grown[grown.length - 1] = sig;
            methodAlias[id] = grown;
            methodAlias = methodAlias;
        }
    }

    public static void site(int id, int method, int line, int sig) {
        synchronized (LOCK) {
            if (id >= siteSig.length) {
                int size = Math.max(id + 1, siteSig.length * 2);
                siteMethod = Arrays.copyOf(siteMethod, size);
                siteLine = Arrays.copyOf(siteLine, size);
                outside = Arrays.copyOf(outside, size);
                siteSig = Arrays.copyOf(siteSig, size);
            }
            siteMethod[id] = method;
            siteLine[id] = line;
            siteSig[id] = sig;
            siteSig = siteSig;
        }
    }

    /** Before a call instruction: the site is pending; the caller keeps what was. */
    public static int call(int site) {
        State state = STATE.get();
        int before = state.pending;
        state.pending = site;
        return before;
    }

    /** After a call instruction returned. */
    public static void after(int before, int site) {
        State state = STATE.get();
        if (state.pending == site && !outside[site]) {
            synchronized (LOCK) {
                if (!outside[site]) {
                    outside[site] = true;
                    write("{\"outside\":" + site + "}");
                }
            }
        }
        state.pending = before;
    }

    /** A method starts. */
    public static void enter(int method) {
        State state = STATE.get();
        int site = state.pending;
        if (site == 0 || state.busy) {
            return;
        }
        long pair = ((long) site << 32) | method;
        if (known(pair)) {
            state.pending = 0;
            return;
        }
        int sig = siteSig[site];
        if (sig == ANY ? methodSig[method] == CLASS_INIT : sig != methodSig[method] && !aliased(method, sig)) {
            return;
        }
        state.busy = true;
        try {
            if (!called(site)) {
                return;
            }
            state.pending = 0;
            synchronized (LOCK) {
                if (add(pair)) {
                    write("{\"call\":[" + site + "," + method + "]}");
                }
            }
        } finally {
            state.busy = false;
        }
    }

    private static boolean aliased(int method, int sig) {
        int[] aliases = methodAlias[method];
        if (aliases != null) {
            for (int alias : aliases) {
                if (alias == sig) {
                    return true;
                }
            }
        }
        return false;
    }

    /** The stack walker's frames (`Walker`, JDK 10 and later), else null. */
    private static Frames walker() {
        try {
            return (Frames) Class.forName("daodan.record.Walker").getDeclaredConstructor().newInstance();
        } catch (Throwable older) {
            return null;
        }
    }

    /** Whether the frame under the method that starts is the site's method, at the site's line. */
    private static boolean called(int site) {
        int method = siteMethod[site];
        if (WALKER != null) {
            return WALKER.at(methodClass[method], methodName[method], methodDesc[method], siteLine[site]);
        }
        // Frames of the trace: called(), enter(), the method that starts, then its caller, past the frames the
        // stack walker hides: reflection's, and a lambda's class (JDK 8 shows them).
        StackTraceElement[] frames = new Throwable().getStackTrace();
        for (int at = 3; at < frames.length; at++) {
            String name = frames[at].getClassName();
            if (name.equals("java.lang.reflect.Method") || name.equals("java.lang.reflect.Constructor")
                    || name.startsWith("jdk.internal.reflect.") || name.startsWith("sun.reflect.")
                    || name.startsWith("java.lang.invoke.LambdaForm") || name.contains("$$Lambda")) {
                continue;
            }
            return frames[at].getLineNumber() == siteLine[site] && frames[at].getMethodName().equals(methodName[method])
                && name.equals(methodClass[method]);
        }
        return false;
    }

    private static boolean known(long pair) {
        long[] table = pairs;
        int mask = table.length - 1;
        for (int at = slot(pair) & mask; table[at] != 0; at = (at + 1) & mask) {
            if (table[at] == pair) {
                return true;
            }
        }
        return false;
    }

    private static int slot(long pair) {
        long mixed = pair * 0x9E3779B97F4A7C15L;
        return (int) (mixed >>> 32);
    }

    // Under LOCK. A reader sees the old table or the new one, each complete.
    private static boolean add(long pair) {
        if (known(pair)) {
            return false;
        }
        long[] table = pairs;
        if (++pairCount * 2 > table.length) {
            long[] grown = new long[table.length * 2];
            for (long old : table) {
                if (old != 0) {
                    put(grown, old);
                }
            }
            table = grown;
        }
        put(table, pair);
        pairs = table;
        return true;
    }

    private static void put(long[] table, long pair) {
        int mask = table.length - 1;
        int at = slot(pair) & mask;
        while (table[at] != 0) {
            at = (at + 1) & mask;
        }
        table[at] = pair;
    }

    /** Record a masked JDBC SQL query attributed to the innermost loaded project frame on the stack. */
    public static void sql(String rawSql) {
        if (rawSql == null || rawSql.isEmpty()) {
            return;
        }
        State state = STATE.get();
        if (state.busy) {
            return;
        }
        state.busy = true;
        try {
            StackTraceElement[] frames = new Throwable().getStackTrace();
            String callerClass = null;
            String callerMethod = null;
            int callerLine = 0;
            for (int at = 1; at < frames.length; at++) {
                String cls = frames[at].getClassName();
                int line = frames[at].getLineNumber();
                if (line > 0 && projectClasses.contains(cls)) {
                    callerClass = cls.replace('.', '/');
                    callerMethod = frames[at].getMethodName();
                    callerLine = line;
                    break;
                }
            }
            if (callerClass == null) {
                return;
            }
            String masked = maskSql(rawSql);
            if (masked.isEmpty()) {
                return;
            }
            String key = callerClass + "\0" + callerMethod + "\0" + callerLine + "\0" + masked;
            synchronized (LOCK) {
                if (sqlSeen.size() < MAX_SQL && sqlSeen.add(key)) {
                    write("{\"sql\":[" + jsonQuote(callerClass) + "," + jsonQuote(callerMethod) + ","
                        + callerLine + "," + jsonQuote(masked) + "]}");
                }
            }
        } catch (Throwable ignored) {
        } finally {
            state.busy = false;
        }
    }

    private static String dollarTag(String text, int start) {
        if (text.charAt(start) != '$') {
            return null;
        }
        int size = text.length();
        int end = start + 1;
        if (end < size && text.charAt(end) == '$') {
            return "$$";
        }
        if (end >= size || !(Character.isLetter(text.charAt(end)) || text.charAt(end) == '_')) {
            return null;
        }
        while (end < size && (Character.isLetterOrDigit(text.charAt(end)) || text.charAt(end) == '_')) {
            end++;
        }
        return end < size && text.charAt(end) == '$' ? text.substring(start, end + 1) : null;
    }

    static String maskSql(String raw) {
        if (raw == null || raw.isEmpty()) {
            return "";
        }
        String text = raw.length() > 8192 ? raw.substring(0, 8192) : raw;
        int size = text.length();
        StringBuilder out = new StringBuilder();
        int idx = 0;
        String firstWord = "";
        String prevWord = "";
        boolean afterOp = false;
        int listDepth = 0;
        boolean hasAlpha = false;
        while (idx < size) {
            char ch = text.charAt(idx);
            char nxt = idx + 1 < size ? text.charAt(idx + 1) : '\0';
            if (Character.isWhitespace(ch)) {
                if (out.length() > 0 && out.charAt(out.length() - 1) != ' ') {
                    out.append(' ');
                }
                idx++;
                continue;
            }
            if (ch == '-' && nxt == '-') {
                int nl = text.indexOf('\n', idx + 2);
                idx = nl < 0 ? size : nl + 1;
                if (out.length() > 0 && out.charAt(out.length() - 1) != ' ') {
                    out.append(' ');
                }
                continue;
            }
            if (ch == '/' && nxt == '*') {
                int end = text.indexOf("*/", idx + 2);
                idx = end < 0 ? size : end + 2;
                if (out.length() > 0 && out.charAt(out.length() - 1) != ' ') {
                    out.append(' ');
                }
                continue;
            }
            if (ch == '\'') {
                boolean isEString = false;
                if (out.length() > 0) {
                    char last = out.charAt(out.length() - 1);
                    if ("EeNnXxBb".indexOf(last) >= 0
                            && (out.length() == 1 || !(Character.isLetterOrDigit(out.charAt(out.length() - 2))
                                || out.charAt(out.length() - 2) == '_'))) {
                        isEString = (last == 'E' || last == 'e');
                        out.setLength(out.length() - 1);
                    }
                }
                idx++;
                while (idx < size) {
                    char cur = text.charAt(idx);
                    if (cur == '\\') {
                        if (idx + 1 < size && text.charAt(idx + 1) == '\'') {
                            if (!isEString && "ESCAPE".equals(prevWord)
                                    && !(idx + 2 < size && text.charAt(idx + 2) == '\'')) {
                                idx++;
                                continue;
                            }
                        }
                        idx += 2;
                        continue;
                    }
                    if (cur == '\'') {
                        if (idx + 1 < size && text.charAt(idx + 1) == '\'') {
                            idx += 2;
                            continue;
                        }
                        idx++;
                        break;
                    }
                    idx++;
                }
                out.append("''");
                afterOp = false;
                prevWord = "";
                continue;
            }
            if (ch == '$') {
                String tag = dollarTag(text, idx);
                if (tag != null) {
                    int close = text.indexOf(tag, idx + tag.length());
                    idx = close < 0 ? size : close + tag.length();
                    out.append("''");
                    afterOp = false;
                    prevWord = "";
                    continue;
                }
            }
            if (ch == '"') {
                int end = idx + 1;
                while (end < size) {
                    char cur = text.charAt(end);
                    if (cur == '\\') {
                        end += 2;
                        continue;
                    }
                    if (cur == '"') {
                        if (end + 1 < size && text.charAt(end + 1) == '"') {
                            end += 2;
                            continue;
                        }
                        break;
                    }
                    end++;
                }
                int look = end + 1;
                while (look < size && Character.isWhitespace(text.charAt(look))) {
                    look++;
                }
                boolean followedByDot = look < size && text.charAt(look) == '.';
                int outLen = out.length();
                boolean precededByDot = (outLen > 0 && out.charAt(outLen - 1) == '.')
                    || (outLen >= 2 && out.charAt(outLen - 1) == ' ' && out.charAt(outLen - 2) == '.');
                boolean asValue = !precededByDot && !followedByDot
                    && (afterOp || (listDepth > 0 && !TABLE_WORDS.contains(prevWord)));
                int stop = Math.min(end + 1, size);
                if (asValue) {
                    out.append("''");
                } else {
                    out.append(text, idx, stop);
                    for (int k = idx + 1; k < Math.min(end, size); k++) {
                        if (Character.isLetter(text.charAt(k))) {
                            hasAlpha = true;
                            break;
                        }
                    }
                }
                idx = stop;
                afterOp = false;
                prevWord = "";
                continue;
            }
            if (ch == '`' || ch == '[') {
                char closing = ch == '`' ? '`' : ']';
                int end = text.indexOf(closing, idx + 1);
                end = end < 0 ? size - 1 : end;
                out.append(text, idx, end + 1);
                for (int k = idx + 1; k < end; k++) {
                    if (Character.isLetter(text.charAt(k))) {
                        hasAlpha = true;
                        break;
                    }
                }
                idx = end + 1;
                afterOp = false;
                prevWord = "";
                continue;
            }
            if (Character.isDigit(ch)) {
                int end = idx + 1;
                if (ch == '0' && end < size && (text.charAt(end) == 'x' || text.charAt(end) == 'X')) {
                    end++;
                    while (end < size && (Character.isDigit(text.charAt(end))
                            || "abcdefABCDEF".indexOf(text.charAt(end)) >= 0)) {
                        end++;
                    }
                } else {
                    while (end < size && (Character.isDigit(text.charAt(end)) || text.charAt(end) == '.')) {
                        end++;
                    }
                }
                out.append('0');
                idx = end;
                afterOp = false;
                prevWord = "";
                continue;
            }
            if (Character.isLetter(ch) || ch == '_') {
                int end = idx + 1;
                while (end < size && (Character.isLetterOrDigit(text.charAt(end))
                        || text.charAt(end) == '_' || text.charAt(end) == '$')) {
                    end++;
                }
                String word = text.substring(idx, end);
                String upper = word.toUpperCase();
                if (firstWord.isEmpty()) {
                    firstWord = upper;
                    if (SKIP_SQL_WORDS.contains(firstWord)) {
                        return "";
                    }
                }
                out.append(word);
                hasAlpha = true;
                prevWord = upper;
                afterOp = VALUE_WORDS.contains(upper);
                idx = end;
                continue;
            }
            if (ch == '(') {
                if (LIST_WORDS.contains(prevWord) || listDepth > 0) {
                    listDepth++;
                }
                out.append(ch);
                if (!LIST_WORDS.contains(prevWord)) {
                    afterOp = false;
                }
                idx++;
                continue;
            }
            if (ch == ')') {
                if (listDepth > 0) {
                    listDepth--;
                }
                out.append(ch);
                afterOp = false;
                prevWord = "";
                idx++;
                continue;
            }
            if (ch == '=' || ch == '<' || ch == '>' || ch == '!') {
                int end = idx + 1;
                while (end < size && "=<>" .indexOf(text.charAt(end)) >= 0) {
                    end++;
                }
                String op = text.substring(idx, end);
                out.append(op);
                afterOp = op.equals("=") || op.equals("==") || op.equals("!=") || op.equals("<>")
                    || op.equals("<") || op.equals(">") || op.equals("<=") || op.equals(">=");
                prevWord = "";
                idx = end;
                continue;
            }
            out.append(ch);
            if (ch != ',') {
                afterOp = false;
            }
            prevWord = "";
            idx++;
        }
        String masked = out.toString().trim();
        return hasAlpha && masked.length() <= 4096 ? masked : "";
    }

    private static String jsonQuote(String text) {
        StringBuilder out = new StringBuilder("\"");
        for (int at = 0; at < text.length(); at++) {
            char one = text.charAt(at);
            if (one == '"' || one == '\\') {
                out.append('\\').append(one);
            } else if (one < 0x20 || one > 0x7e) {
                out.append(String.format("\\u%04x", (int) one));
            } else {
                out.append(one);
            }
        }
        return out.append('"').toString();
    }

    /** One line of the JVM's file, opened at the first line with the header. */
    public static void write(String line) {
        synchronized (LOCK) {
            try {
                if (out == null) {
                    if (folder == null) {
                        return;
                    }
                    new File(folder).mkdirs();
                    String name = System.currentTimeMillis() + "-" + Long.toHexString(System.nanoTime()) + "-"
                        + Integer.toHexString(System.identityHashCode(LOCK)) + ".jsonl";  // one per JVM
                    out = new BufferedOutputStream(new FileOutputStream(new File(folder, name)), 1 << 16);
                    out.write((header + "\n").getBytes(StandardCharsets.UTF_8));
                }
                out.write((line + "\n").getBytes(StandardCharsets.UTF_8));
                out.flush();
            } catch (IOException error) {
                folder = null;  // nowhere to write: this JVM's file stops here, and the log says so
                System.err.println("DAODAN_RECORD_ERROR " + error);
            }
        }
    }
}
