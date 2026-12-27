#include <QApplication>
#include <QPushButton>

int main(int argc, char **argv) {
    QApplication app(argc, argv);
    QPushButton window("Print receipt");
    window.setWindowTitle("Till");
    window.resize(300, 200);
    window.show();
    return app.exec();
}
