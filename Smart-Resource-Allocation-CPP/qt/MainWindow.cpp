#include "MainWindow.h"
#include "Algorithms.h"
#include "Knapsack.h"

#include <QAbstractItemView>
#include <QComboBox>
#include <QFileDialog>
#include <QFileInfo>
#include <QFrame>
#include <QHeaderView>
#include <QHBoxLayout>
#include <QLabel>
#include <QLineEdit>
#include <QMessageBox>
#include <QPushButton>
#include <QScrollArea>
#include <QSpinBox>
#include <QStackedWidget>
#include <QTableWidget>
#include <QTableWidgetItem>
#include <QVBoxLayout>
#include <QDateTime>
#include <QDir>
#include <QFile>
#include <QTextStream>
#include <QElapsedTimer>
#include <QRandomGenerator>
#include <QDoubleValidator>
#include <algorithm>
#include <iomanip>
#include <sstream>
#include <random>

namespace {
QString money(double v) { return QString("$%1").arg(v, 0, 'f', 2); }
QLabel *metricCard(const QString &caption, QLabel **valueOut, const QString &accent) {
    auto *card = new QFrame;
    card->setObjectName("metricCard");
    auto *layout = new QVBoxLayout(card);
    auto *name = new QLabel(caption);
    name->setObjectName("muted");
    auto *value = new QLabel("—");
    value->setObjectName("metricValue");
    value->setStyleSheet("color:" + accent + ";");
    layout->addWidget(name);
    layout->addWidget(value);
    layout->addStretch();
    *valueOut = value;
    return card;
}
QPushButton *actionButton(const QString &text, const QString &object = "primaryButton") {
    auto *b = new QPushButton(text);
    b->setObjectName(object);
    b->setCursor(Qt::PointingHandCursor);
    return b;
}
QTableWidget *newTable(int columns, const QStringList &headers) {
    auto *t = new QTableWidget(0, columns);
    t->setHorizontalHeaderLabels(headers);
    t->horizontalHeader()->setSectionResizeMode(QHeaderView::Stretch);
    t->verticalHeader()->setVisible(false);
    t->setAlternatingRowColors(true);
    t->setEditTriggers(QAbstractItemView::NoEditTriggers);
    t->setSelectionBehavior(QAbstractItemView::SelectRows);
    t->setShowGrid(false);
    t->setSortingEnabled(false);
    return t;
}
}

MainWindow::MainWindow(QWidget *parent) : QMainWindow(parent) {
    setWindowTitle("Smart Resource Allocation & Optimization");
    resize(1320, 820);
    products = {
        {1, 120.50, 10, 3, 80.00}, {2, 85.00, 6, 5, 115.00},
        {3, 240.00, 18, 2, 190.00}, {4, 55.75, 4, 4, 65.00},
        {5, 310.00, 25, 1, 260.00}, {6, 145.00, 12, 5, 175.00},
        {7, 92.50, 8, 3, 105.00}, {8, 420.00, 30, 2, 330.00},
        {9, 68.00, 5, 4, 78.00}, {10, 185.00, 15, 5, 220.00},
        {11, 127.75, 9, 3, 140.00}, {12, 275.00, 20, 2, 240.00}
    };
    QFile defaultCsv("data/products.csv");
    if (defaultCsv.open(QIODevice::ReadOnly | QIODevice::Text)) {
        QTextStream input(&defaultCsv);
        if (!input.atEnd()) input.readLine();
        std::vector<Product> loaded;
        while (!input.atEnd()) {
            const QString line = input.readLine().trimmed();
            if (line.isEmpty()) continue;
            const auto cells = line.split(',');
            if (cells.size() != 5) continue;
            bool ok[5]; Product p;
            p.id = cells[0].toInt(&ok[0]); p.price = cells[1].toDouble(&ok[1]);
            p.weight = cells[2].toInt(&ok[2]); p.priority = cells[3].toInt(&ok[3]);
            p.expectedProfit = cells[4].toDouble(&ok[4]);
            if (ok[0] && ok[1] && ok[2] && ok[3] && ok[4] && p.weight >= 0) loaded.push_back(p);
        }
        if (!loaded.empty()) products = std::move(loaded);
    }
    setupStyle();
    auto *central = new QWidget;
    auto *root = new QHBoxLayout(central);
    root->setContentsMargins(0, 0, 0, 0);
    root->setSpacing(0);
    auto *sidebar = new QFrame;
    sidebar->setObjectName("sidebar");
    sidebar->setFixedWidth(245);
    auto *side = new QVBoxLayout(sidebar);
    side->setContentsMargins(20, 26, 20, 22);
    side->setSpacing(10);
    auto *brand = new QLabel("◆  RESOURCE\n     OPTIMIZER");
    brand->setObjectName("brand");
    side->addWidget(brand);
    auto *tag = new QLabel("ALGORITHM DESIGN PROJECT");
    tag->setObjectName("sideCaption");
    side->addWidget(tag);
    side->addSpacing(28);
    const QStringList nav = {"Overview", "Algorithms", "Knapsack Solver", "Benchmarks", "About Project"};
    for (int i = 0; i < nav.size(); ++i) {
        auto *b = actionButton(nav[i], "navButton");
        b->setProperty("page", i);
        connect(b, &QPushButton::clicked, this, [this, i] { setPage(i); });
        side->addWidget(b);
    }
    side->addStretch();
    auto *load = actionButton("＋  Import CSV", "importButton");
    connect(load, &QPushButton::clicked, this, &MainWindow::loadCsv);
    side->addWidget(load);
    auto *version = new QLabel("C++17  •  Qt Widgets\nSmart Resource Allocation");
    version->setObjectName("sideCaption");
    side->addWidget(version);

    pages = new QStackedWidget;
    pages->addWidget(buildDashboard());
    pages->addWidget(buildAlgorithmsPage());
    pages->addWidget(buildKnapsackPage());
    pages->addWidget(buildBenchmarkPage());
    pages->addWidget(buildAboutPage());
    root->addWidget(sidebar);
    root->addWidget(pages, 1);
    setCentralWidget(central);
    refreshProductsTable();
    refreshStats();
}

void MainWindow::setupStyle() {
    setStyleSheet(R"(
        QMainWindow, QWidget { background:#0b1220; color:#e7edf7; font-family:'Segoe UI'; font-size:13px; }
        #sidebar { background:#101a2b; border-right:1px solid #223149; }
        #brand { color:#f4f8ff; font-size:20px; font-weight:800; letter-spacing:1px; }
        #sideCaption, #muted { color:#8190a8; font-size:11px; }
        #navButton { text-align:left; padding:13px 14px; border:0; border-radius:9px; color:#aab8cc; background:transparent; font-weight:600; }
        #navButton:hover, #navButton:focus { background:#1c2a40; color:#ffffff; }
        #primaryButton, #importButton { background:#16b8a6; color:#041b1a; border:0; border-radius:8px; padding:11px 17px; font-weight:800; }
        #primaryButton:hover, #importButton:hover { background:#35d5c1; }
        #secondaryButton { background:#1a2940; color:#dbe7f7; border:1px solid #30435f; border-radius:8px; padding:10px 15px; }
        #pageTitle { font-size:27px; font-weight:800; color:#f4f7fc; }
        #subtitle { color:#8998af; font-size:13px; }
        #metricCard, #panel { background:#121e30; border:1px solid #22344d; border-radius:13px; }
        #metricValue { font-size:27px; font-weight:800; }
        QLineEdit, QComboBox, QSpinBox { background:#0c1727; color:#e7edf7; border:1px solid #2a3c56; border-radius:7px; padding:9px; min-height:20px; }
        QComboBox QAbstractItemView { background:#142238; selection-background-color:#16a99b; }
        QTableWidget { background:#101b2c; alternate-background-color:#142238; border:1px solid #263852; border-radius:10px; padding:5px; color:#dce6f5; }
        QHeaderView::section { background:#1a2a40; color:#9fb1c9; border:0; padding:11px; font-weight:700; }
        QTableWidget::item { padding:8px; border-bottom:1px solid #1c2b40; }
        QTableWidget::item:selected { background:#155b5b; }
        QScrollBar:vertical { background:#0b1220; width:9px; } QScrollBar::handle:vertical { background:#30435f; border-radius:4px; }
    )");
}

QWidget *MainWindow::makePageTitle(const QString &title, const QString &subtitle) {
    auto *w = new QWidget;
    auto *l = new QVBoxLayout(w);
    l->setContentsMargins(0, 0, 0, 10);
    auto *t = new QLabel(title); t->setObjectName("pageTitle");
    auto *s = new QLabel(subtitle); s->setObjectName("subtitle");
    l->addWidget(t); l->addWidget(s);
    return w;
}

QWidget *MainWindow::buildDashboard() {
    auto *page = new QWidget; auto *l = new QVBoxLayout(page); l->setContentsMargins(30, 27, 30, 25); l->setSpacing(18);
    l->addWidget(makePageTitle("Overview", "Monitor your inventory and launch optimization workflows."));
    auto *cards = new QHBoxLayout; cards->setSpacing(14);
    cards->addWidget(metricCard("TOTAL PRODUCTS", &countValue, "#f4f7fc"));
    cards->addWidget(metricCard("MEDIAN PRICE", &medianValue, "#35d5c1"));
    cards->addWidget(metricCard("TOTAL EXPECTED PROFIT", &profitValue, "#8db7ff"));
    l->addLayout(cards);
    auto *toolbar = new QHBoxLayout;
    searchEdit = new QLineEdit; searchEdit->setPlaceholderText("Search by product ID..."); searchEdit->setMaximumWidth(270);
    connect(searchEdit, &QLineEdit::textChanged, this, &MainWindow::refreshProductsTable);
    toolbar->addWidget(new QLabel("Product inventory")); toolbar->addStretch(); toolbar->addWidget(searchEdit);
    auto *import = actionButton("Import CSV", "secondaryButton"); connect(import, &QPushButton::clicked, this, &MainWindow::loadCsv); toolbar->addWidget(import);
    l->addLayout(toolbar);
    productsTable = newTable(5, {"PRODUCT ID", "PRICE", "WEIGHT", "PRIORITY", "EXPECTED PROFIT"});
    l->addWidget(productsTable, 1);
    statusLabel = new QLabel("Ready • Sample dataset loaded"); statusLabel->setObjectName("muted"); l->addWidget(statusLabel);
    return page;
}

QWidget *MainWindow::buildAlgorithmsPage() {
    auto *page = new QWidget; auto *l = new QVBoxLayout(page); l->setContentsMargins(30,27,30,25); l->setSpacing(17);
    l->addWidget(makePageTitle("Algorithm Workbench", "Sort inventory or use randomized QuickSelect to retrieve ranked products."));
    auto *panel = new QFrame; panel->setObjectName("panel"); auto *p = new QHBoxLayout(panel);
    sortAlgorithm = new QComboBox; sortAlgorithm->addItems({"Merge Sort", "Randomized QuickSort"});
    sortKey = new QComboBox; sortKey->addItem("Price", "price"); sortKey->addItem("Expected Profit", "profit");
    auto *sort = actionButton("Run Sorting", "primaryButton"); connect(sort, &QPushButton::clicked, this, &MainWindow::runSort);
    p->addWidget(new QLabel("Algorithm")); p->addWidget(sortAlgorithm); p->addSpacing(10); p->addWidget(new QLabel("Sort by")); p->addWidget(sortKey); p->addWidget(sort); p->addStretch();
    l->addWidget(panel);
    auto *selectPanel = new QFrame; selectPanel->setObjectName("panel"); auto *sp = new QHBoxLayout(selectPanel);
    kSpin = new QSpinBox; kSpin->setMinimum(1); kSpin->setMaximum(1000000); kSpin->setValue(3);
    auto *kthCheap = actionButton("Kth Cheapest", "secondaryButton"); auto *kthProfit = actionButton("Kth Most Profitable", "secondaryButton"); auto *median = actionButton("Calculate Median", "secondaryButton");
    connect(kthCheap, &QPushButton::clicked, this, [this]{ runSelection(false); });
    connect(kthProfit, &QPushButton::clicked, this, [this]{ runSelection(true); });
    connect(median, &QPushButton::clicked, this, [this]{ if(products.empty()) return; QMessageBox::information(this,"Median Price", "Median product price: " + money(Algorithms::medianPrice(products))); });
    sp->addWidget(new QLabel("Rank (k)")); sp->addWidget(kSpin); sp->addWidget(kthCheap); sp->addWidget(kthProfit); sp->addWidget(median); sp->addStretch();
    l->addWidget(selectPanel);
    algorithmResultTable = newTable(5, {"PRODUCT ID", "PRICE", "WEIGHT", "PRIORITY", "EXPECTED PROFIT"}); l->addWidget(algorithmResultTable, 1);
    return page;
}

QWidget *MainWindow::buildKnapsackPage() {
    auto *page = new QWidget; auto *l = new QVBoxLayout(page); l->setContentsMargins(30,27,30,25); l->setSpacing(18);
    l->addWidget(makePageTitle("Knapsack Optimizer", "Find the most profitable product combination under a weight capacity using 0/1 Dynamic Programming."));
    auto *panel = new QFrame; panel->setObjectName("panel"); auto *p = new QHBoxLayout(panel);
    capacitySpin = new QSpinBox; capacitySpin->setRange(0, 100000); capacitySpin->setValue(35); capacitySpin->setSuffix(" kg"); capacitySpin->setMinimumWidth(140);
    auto *solve = actionButton("Optimize Selection", "primaryButton"); connect(solve, &QPushButton::clicked, this, &MainWindow::runKnapsack);
    p->addWidget(new QLabel("Maximum capacity")); p->addWidget(capacitySpin); p->addWidget(solve); p->addStretch(); l->addWidget(panel);
    selectionSummary = new QLabel("Set a capacity and run the optimizer to see the best combination."); selectionSummary->setObjectName("subtitle"); l->addWidget(selectionSummary);
    knapsackTable = newTable(5, {"SELECTED ID", "PRICE", "WEIGHT", "PRIORITY", "EXPECTED PROFIT"});
    l->addWidget(knapsackTable, 1);
    return page;
}

QWidget *MainWindow::buildBenchmarkPage() {
    auto *page = new QWidget; auto *l = new QVBoxLayout(page); l->setContentsMargins(30,27,30,25); l->setSpacing(18);
    l->addWidget(makePageTitle("Performance Benchmarks", "Compare Merge Sort and Randomized QuickSort on identical generated datasets."));
    auto *bar = new QHBoxLayout; auto *run = actionButton("Run Benchmark Suite", "primaryButton");
    connect(run, &QPushButton::clicked, this, &MainWindow::runBenchmark);
    bar->addWidget(run); bar->addWidget(new QLabel("Dataset sizes: 100 • 1,000 • 10,000 • 100,000")); bar->addStretch(); l->addLayout(bar);
    benchmarkTable = newTable(4, {"DATA SIZE", "SORT KEY", "MERGE SORT (MS)", "RANDOMIZED QUICKSORT (MS)"}); l->addWidget(benchmarkTable,1);
    auto *note = new QLabel("Results are measured on this computer at runtime and exported to results/benchmark.csv."); note->setObjectName("muted"); l->addWidget(note);
    return page;
}

QWidget *MainWindow::buildAboutPage() {
    auto *page = new QWidget; auto *l = new QVBoxLayout(page); l->setContentsMargins(30,27,30,25); l->setSpacing(16);
    l->addWidget(makePageTitle("About the Project", "Smart Resource Allocation & Optimization — Algorithm Design & Analysis."));
    auto addInfo = [&](const QString &heading, const QString &body) {
        auto *f = new QFrame; f->setObjectName("panel"); auto *v = new QVBoxLayout(f); auto *h = new QLabel(heading); h->setStyleSheet("font-size:16px;font-weight:800;color:#35d5c1"); auto *b = new QLabel(body); b->setWordWrap(true); b->setObjectName("subtitle"); v->addWidget(h); v->addWidget(b); l->addWidget(f);
    };
    addInfo("Sorting", "Merge Sort: O(n log n) time and O(n) auxiliary space. Randomized QuickSort: expected O(n log n), worst O(n²). Sort by product price or expected profit.");
    addInfo("Selection", "Randomized QuickSelect finds the kth cheapest or kth most profitable product in expected O(n) time. Median price is calculated from the middle ranked value(s).");
    addInfo("Optimization", "0/1 Knapsack uses a two-dimensional Dynamic Programming table, then backtracks through the table to reconstruct the selected products. Complexity: O(nW).");
    addInfo("Technology", "C++17 algorithm engine + Qt Widgets desktop interface. Import a CSV with columns: id, price, weight, priority, expected_profit.");
    l->addStretch(); return page;
}

void MainWindow::setPage(int index) { pages->setCurrentIndex(index); }

void MainWindow::showProducts(const std::vector<Product>& data, QTableWidget *table) {
    if (!table) return;
    table->setRowCount(static_cast<int>(data.size()));
    for (int r=0; r<static_cast<int>(data.size()); ++r) {
        const auto &p=data[r];
        QStringList cells={QString::number(p.id),money(p.price),QString::number(p.weight),QString::number(p.priority),money(p.expectedProfit)};
        for(int c=0;c<cells.size();++c) { auto *item=new QTableWidgetItem(cells[c]); if(c==0||c==2||c==3)item->setTextAlignment(Qt::AlignCenter); table->setItem(r,c,item); }
    }
}
void MainWindow::refreshProductsTable() {
    visibleProducts.clear();
    const QString query = searchEdit ? searchEdit->text().trimmed() : QString();
    for(const auto &p:products) if(query.isEmpty() || QString::number(p.id).contains(query)) visibleProducts.push_back(p);
    showProducts(visibleProducts, productsTable);
}
void MainWindow::refreshStats() {
    if(countValue) countValue->setText(QString::number(products.size()));
    if(medianValue) medianValue->setText(products.empty()?"—":money(Algorithms::medianPrice(products)));
    double total=0; for(const auto&p:products) total+=p.expectedProfit;
    if(profitValue) profitValue->setText(money(total));
    if(statusLabel) statusLabel->setText(QString("Ready • %1 products loaded").arg(products.size()));
    if(kSpin) kSpin->setMaximum(std::max(1,static_cast<int>(products.size())));
}
void MainWindow::loadCsv() {
    const QString path=QFileDialog::getOpenFileName(this,"Import products CSV",QDir::currentPath(),"CSV files (*.csv)");
    if(path.isEmpty()) return;
    QFile file(path); if(!file.open(QIODevice::ReadOnly|QIODevice::Text)){QMessageBox::warning(this,"Import failed","Could not open the selected file.");return;}
    QTextStream in(&file); if(!in.atEnd()) in.readLine(); std::vector<Product> loaded; int lineNo=1;
    while(!in.atEnd()) { ++lineNo; const QString line=in.readLine().trimmed(); if(line.isEmpty()) continue; const auto cells=line.split(',');
        if(cells.size()!=5){QMessageBox::warning(this,"Invalid CSV",QString("Expected 5 columns at line %1.").arg(lineNo));return;}
        bool ok[5]; Product p; p.id=cells[0].toInt(&ok[0]); p.price=cells[1].toDouble(&ok[1]); p.weight=cells[2].toInt(&ok[2]); p.priority=cells[3].toInt(&ok[3]); p.expectedProfit=cells[4].toDouble(&ok[4]);
        if(!ok[0]||!ok[1]||!ok[2]||!ok[3]||!ok[4]||p.weight<0){QMessageBox::warning(this,"Invalid CSV",QString("Invalid values at line %1.").arg(lineNo));return;} loaded.push_back(p);
    }
    products=std::move(loaded); refreshProductsTable(); refreshStats();
    QMessageBox::information(this,"Import complete",QString("Loaded %1 products from %2.").arg(products.size()).arg(QFileInfo(path).fileName()));
}
void MainWindow::runSort() {
    if(products.empty()) return;
    auto sorted=products; const QString key=sortKey->currentData().toString();
    if(sortAlgorithm->currentIndex()==0) Algorithms::mergeSort(sorted,key.toStdString()); else Algorithms::randomizedQuickSort(sorted,key.toStdString());
    showProducts(sorted,algorithmResultTable);
}
void MainWindow::runSelection(bool byProfit) {
    if(products.empty()) return;
    try { const Product p=Algorithms::quickSelect(products,kSpin->value(),byProfit?"profit":"price");
        std::vector<Product> one{p}; showProducts(one,algorithmResultTable);
        QMessageBox::information(this,"QuickSelect Result",QString("Product #%1\nPrice: %2\nExpected profit: %3\nRank k: %4").arg(p.id).arg(money(p.price)).arg(money(p.expectedProfit)).arg(kSpin->value()));
    } catch(const std::exception &e){QMessageBox::warning(this,"Selection error",e.what());}
}
void MainWindow::runKnapsack() {
    try { const auto result=solveKnapsack(products,capacitySpin->value()); showProducts(result.selected,knapsackTable);
        selectionSummary->setText(QString("Maximum expected profit: %1     |     Total weight: %2 / %3 kg     |     Products selected: %4").arg(money(result.maxProfit)).arg(result.totalWeight).arg(capacitySpin->value()).arg(result.selected.size()));
    } catch(const std::exception &e){QMessageBox::warning(this,"Knapsack error",e.what());}
}
void MainWindow::runBenchmark() {
    benchmarkTable->setRowCount(0); QDir().mkpath("results"); QFile csv("results/benchmark.csv");
    if(!csv.open(QIODevice::WriteOnly|QIODevice::Text)){QMessageBox::warning(this,"Benchmark error","Could not create results/benchmark.csv");return;}
    QTextStream out(&csv); out<<"n,key,merge_sort_ms,randomized_quicksort_ms\n";
    for(int n:{100,1000,10000,100000}) {
        std::mt19937 rng(100+n); std::uniform_real_distribution<double> price(5,500),profit(1,300); std::uniform_int_distribution<int> weight(1,50),priority(1,5);
        std::vector<Product> original; original.reserve(n);
        for(int i=1;i<=n;++i) original.push_back({i,price(rng),weight(rng),priority(rng),profit(rng)});
        for(const std::string key:{"price","profit"}) {
            auto a=original,b=original; QElapsedTimer timer; timer.start(); Algorithms::mergeSort(a,key); const double mergeMs=timer.nsecsElapsed()/1e6;
            timer.restart(); Algorithms::randomizedQuickSort(b,key); const double quickMs=timer.nsecsElapsed()/1e6;
            const int row=benchmarkTable->rowCount(); benchmarkTable->insertRow(row);
            QStringList cells={QString::number(n),QString::fromStdString(key),QString::number(mergeMs,'f',4),QString::number(quickMs,'f',4)};
            for(int c=0;c<4;++c) benchmarkTable->setItem(row,c,new QTableWidgetItem(cells[c]));
            out<<n<<","<<QString::fromStdString(key)<<","<<QString::number(mergeMs,'f',4)<<","<<QString::number(quickMs,'f',4)<<"\n";
            qApp->processEvents();
        }
    }
    csv.close(); QMessageBox::information(this,"Benchmark complete","Benchmark results saved to results/benchmark.csv.");
}
