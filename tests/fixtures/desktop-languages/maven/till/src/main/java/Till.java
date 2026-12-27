import javafx.application.Application;
import javafx.scene.Scene;
import javafx.scene.control.Button;
import javafx.stage.Stage;

public class Till extends Application {
    @Override
    public void start(Stage stage) {
        stage.setTitle("Till");
        stage.setScene(new Scene(new Button("Pay"), 300, 200));
        stage.show();
    }

    public static void main(String[] args) { launch(args); }
}
