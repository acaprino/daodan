#include <QApplication>
#include <QFile>
#include <QPushButton>

int main(int argc, char **argv) {
    QApplication app(argc, argv);
    QPushButton window("Print receipt");
    QFile title(SHOP_DATA "/title.txt");
    if (!title.open(QIODevice::ReadOnly)) qFatal("the shop is not installed");
    window.setWindowTitle(QString::fromUtf8(title.readAll()).trimmed());
    window.resize(300, 200);
    window.show();
    return app.exec();
}
