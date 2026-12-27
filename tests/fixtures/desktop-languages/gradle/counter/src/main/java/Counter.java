import javafx.application.Application;
import javafx.scene.Scene;
import javafx.scene.control.Button;
import javafx.stage.Stage;

public class Counter extends Application {
    @Override
    public void start(Stage stage) {
        stage.setTitle("Counter");
        stage.setScene(new Scene(new Button("Pay"), 300, 200));
        stage.show();
    }

    public static void main(String[] args) { launch(args); }
}
