#include "MainWindow.h"
#include <QApplication>

int main(int argc, char *argv[]) {
    QApplication app(argc, argv);
    QApplication::setApplicationName("Smart Resource Allocation");
    QApplication::setOrganizationName("SRA Project");
    MainWindow window;
    window.show();
    return app.exec();
}
