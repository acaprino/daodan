import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Properties;

class PropertiesReader {
    public static void main(String[] args) throws Exception {
        var properties = new Properties();
        properties.load(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        properties.storeToXML(System.out, null);
    }
}
