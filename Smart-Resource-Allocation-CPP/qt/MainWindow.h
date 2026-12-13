#ifndef MAINWINDOW_H
#define MAINWINDOW_H

#include <QMainWindow>
#include <QVector>
#include <vector>
#include "Product.h"

class QStackedWidget;
class QTableWidget;
class QLabel;
class QLineEdit;
class QComboBox;
class QSpinBox;
class QPushButton;

class MainWindow : public QMainWindow {
    Q_OBJECT
public:
    explicit MainWindow(QWidget *parent = nullptr);
private:
    std::vector<Product> products;
    std::vector<Product> visibleProducts;
    QStackedWidget *pages{};
    QTableWidget *productsTable{};
    QTableWidget *algorithmResultTable{};
    QTableWidget *knapsackTable{};
    QTableWidget *benchmarkTable{};
    QLabel *countValue{};
    QLabel *medianValue{};
    QLabel *profitValue{};
    QLabel *statusLabel{};
    QLineEdit *searchEdit{};
    QComboBox *sortKey{};
    QComboBox *sortAlgorithm{};
    QSpinBox *kSpin{};
    QSpinBox *capacitySpin{};
    QLabel *selectionSummary{};

    QWidget *buildDashboard();
    QWidget *buildAlgorithmsPage();
    QWidget *buildKnapsackPage();
    QWidget *buildBenchmarkPage();
    QWidget *buildAboutPage();
    QWidget *makePageTitle(const QString &title, const QString &subtitle);
    void setupStyle();
    void refreshProductsTable();
    void refreshStats();
    void showProducts(const std::vector<Product>& data, QTableWidget *table);
    void setPage(int index);
    void loadCsv();
    void runSort();
    void runSelection(bool byProfit);
    void runKnapsack();
    void runBenchmark();
};
#endif
