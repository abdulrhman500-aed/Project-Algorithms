import csv
import os
import subprocess
import sys
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QStyle,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXE_PATH = os.path.join(BASE_DIR, "smart_resource.exe")
ACTIVE_CSV = os.path.join(BASE_DIR, "data", "_gui_active.csv")

STYLESHEET = """
QMainWindow {
    background-color: #f4f6f9;
}
QWidget {
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 10pt;
    color: #1e293b;
}
QFrame#TopBar, QGroupBox {
    background-color: #ffffff;
    border: 1px solid #dce3ec;
    border-radius: 8px;
}
QGroupBox {
    margin-top: 12px;
    padding-top: 14px;
    font-weight: bold;
    color: #0f172a;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}
QPushButton {
    background-color: #2563eb;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 7px 14px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #1d4ed8;
}
QPushButton:disabled {
    background-color: #94a3b8;
}
QPushButton#SecondaryBtn {
    background-color: #e2e8f0;
    color: #1e293b;
}
QPushButton#SecondaryBtn:hover {
    background-color: #cbd5e1;
}
QComboBox, QSpinBox {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 5px 10px;
    min-height: 22px;
}
QComboBox:focus, QSpinBox:focus {
    border: 1px solid #2563eb;
}
QTabWidget::pane {
    border: 1px solid #dce3ec;
    border-radius: 8px;
    background-color: #ffffff;
    top: -1px;
}
QTabBar::tab {
    background-color: #e2e8f0;
    color: #475569;
    padding: 9px 18px;
    margin-right: 4px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background-color: #ffffff;
    color: #2563eb;
    border: 1px solid #dce3ec;
    border-bottom-color: #ffffff;
}
QTableWidget {
    background-color: #ffffff;
    alternate-background-color: #f8fafc;
    border: 1px solid #dce3ec;
    border-radius: 6px;
    gridline-color: #e2e8f0;
}
QHeaderView::section {
    background-color: #f1f5f9;
    color: #0f172a;
    font-weight: bold;
    padding: 7px;
    border: none;
    border-bottom: 1px solid #cbd5e1;
    border-right: 1px solid #e2e8f0;
}
QLabel#BadgeLabel {
    background-color: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
    border-radius: 6px;
    padding: 6px 12px;
    font-weight: bold;
}
QLabel#ResultCard {
    background-color: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 16px;
    font-family: "Consolas", "Segoe UI", monospace;
    font-size: 11pt;
}
QProgressBar {
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    background-color: #f1f5f9;
    height: 14px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #2563eb;
    border-radius: 5px;
}
"""


def run_cpp_command(args):
    if not os.path.exists(EXE_PATH):
        raise FileNotFoundError(
            "smart_resource.exe not found.\nCompile your C++ code first:\n"
            "g++ -std=c++17 -O2 -Wall -Wextra -Iinclude src/main.cpp src/Algorithms.cpp src/Knapsack.cpp -o smart_resource.exe"
        )

    cmd = [EXE_PATH, "--cmd"] + [str(a) for a in args]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=BASE_DIR)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "C++ execution failed.")

    return result.stdout.strip().splitlines()


class BenchmarkWorker(QThread):
    finished_rows = Signal(list)
    failed = Signal(str)

    def run(self):
        try:
            lines = run_cpp_command(["benchmark"])
            parsed = []
            for line in lines:
                parts = line.split(",")
                if parts[0] == "BENCH":
                    n = int(parts[1])
                    key = parts[2]
                    merge_ms = float(parts[3])
                    quick_ms = float(parts[4])
                    faster = "QuickSort" if quick_ms < merge_ms else "Merge Sort"
                    parsed.append((n, key, merge_ms, quick_ms, faster))
            self.finished_rows.emit(parsed)
        except Exception as exc:
            self.failed.emit(str(exc))


class BenchmarkChartWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.setMinimumHeight(250)

    def set_data(self, rows):
        self.rows = [r for r in rows if r[1] == "price"]
        self.update()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()
        painter.fillRect(rect, QColor("#ffffff"))
        painter.setPen(QPen(QColor("#dce3ec"), 1))
        painter.drawRoundedRect(rect.adjusted(0, 0, -1, -1), 8, 8)

        if not self.rows:
            painter.setPen(QColor("#64748b"))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "Run benchmarks to render performance chart")
            return

        w = rect.width()
        h = rect.height()
        pad_left, pad_right, pad_top, pad_bottom = 70, 30, 42, 42
        plot_w = w - pad_left - pad_right
        plot_h = h - pad_top - pad_bottom
        max_val = max(max(r[2], r[3]) for r in self.rows) or 1.0

        # Title
        title_font = QFont("Segoe UI", 10, QFont.Weight.Bold)
        painter.setFont(title_font)
        painter.setPen(QColor("#0f172a"))
        painter.drawText(pad_left, 24, "Execution Time Comparison (Sort by Price, ms)")

        # Legend
        painter.setFont(QFont("Segoe UI", 9))
        painter.fillRect(w - 230, 12, 14, 14, QColor("#2563eb"))
        painter.drawText(w - 210, 24, "Merge Sort")
        painter.fillRect(w - 125, 12, 14, 14, QColor("#f59e0b"))
        painter.drawText(w - 105, 24, "QuickSort")

        # Horizontal grid lines & Y-axis labels
        painter.setFont(QFont("Segoe UI", 8))
        for step in range(5):
            ratio = step / 4.0
            y = int(pad_top + plot_h * (1.0 - ratio))
            painter.setPen(QPen(QColor("#e2e8f0"), 1))
            painter.drawLine(pad_left, y, w - pad_right, y)
            painter.setPen(QColor("#64748b"))
            painter.drawText(8, y + 4, f"{max_val * ratio:.1f}")

        # Grouped Bars
        group_w = plot_w / len(self.rows)
        bar_w = min(42, int(group_w * 0.28))

        for idx, (n, _key, m_ms, q_ms, _faster) in enumerate(self.rows):
            cx = int(pad_left + group_w * (idx + 0.5))
            base_y = pad_top + plot_h

            m_h = int((m_ms / max_val) * plot_h)
            q_h = int((q_ms / max_val) * plot_h)

            # Merge Sort bar
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#2563eb"))
            painter.drawRoundedRect(cx - bar_w - 4, base_y - m_h, bar_w, m_h, 4, 4)

            # QuickSort bar
            painter.setBrush(QColor("#f59e0b"))
            painter.drawRoundedRect(cx + 4, base_y - q_h, bar_w, q_h, 4, 4)

            # Value labels
            painter.setPen(QColor("#1e293b"))
            painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            painter.drawText(cx - bar_w - 10, base_y - m_h - 5, f"{m_ms:.2f}")
            painter.drawText(cx + 2, base_y - q_h - 5, f"{q_ms:.2f}")

            # X-axis label
            painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            painter.drawText(cx - 32, base_y + 22, f"n = {n:,}")


class ResourceAllocationWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Resource Allocation & Optimization")
        self.resize(1120, 740)
        self.setMinimumSize(940, 620)
        self.setWindowIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon))

        self.products = []
        self.worker = None

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(12)

        main_layout.addWidget(self.build_top_bar())
        main_layout.addWidget(self.build_tabs())

        self.load_initial_data()

    # ---------------- Top Dataset Bar ----------------
    def build_top_bar(self):
        bar = QFrame()
        bar.setObjectName("TopBar")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(12, 10, 12, 10)

        load_btn = QPushButton(" Load CSV...")
        load_btn.setObjectName("SecondaryBtn")
        load_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DirOpenIcon))
        load_btn.clicked.connect(self.on_load_csv)
        layout.addWidget(load_btn)

        layout.addSpacing(12)
        layout.addWidget(QLabel("Sample Size:"))

        self.sample_spin = QSpinBox()
        self.sample_spin.setRange(1, 100000)
        self.sample_spin.setValue(20)
        layout.addWidget(self.sample_spin)

        gen_btn = QPushButton(" Generate Sample")
        gen_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload))
        gen_btn.clicked.connect(self.on_generate_sample)
        layout.addWidget(gen_btn)

        layout.addStretch()

        self.status_badge = QLabel("No dataset loaded")
        self.status_badge.setObjectName("BadgeLabel")
        layout.addWidget(self.status_badge)

        return bar

    # ---------------- Tabs ----------------
    def build_tabs(self):
        self.tabs = QTabWidget()

        self.tabs.addTab(
            self.build_sorting_tab(),
            self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView),
            "1. Sorting (Task 1)",
        )
        self.tabs.addTab(
            self.build_selection_tab(),
            self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogContentsView),
            "2. Selection (Task 2)",
        )
        self.tabs.addTab(
            self.build_knapsack_tab(),
            self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton),
            "3. 0/1 Knapsack (Task 4)",
        )
        self.tabs.addTab(
            self.build_benchmark_tab(),
            self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon),
            "4. Benchmarks (Tasks 1 & 3)",
        )
        return self.tabs

    def create_product_table(self):
        table = QTableWidget(0, 5)
        table.setHorizontalHeaderLabels(
            ["Product ID", "Price ($)", "Weight", "Priority", "Expected Profit ($)"]
        )
        table.setAlternatingRowColors(True)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        return table

    def fill_product_table(self, table, rows):
        table.setRowCount(len(rows))
        for r, p in enumerate(rows):
            values = [
                str(p[0]),
                f"{p[1]:.2f}",
                str(p[2]),
                str(p[3]),
                f"{p[4]:.2f}",
            ]
            for c, text in enumerate(values):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                table.setItem(r, c, item)

    # ---------------- Tab 1: Sorting ----------------
    def build_sorting_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        controls = QHBoxLayout()
        controls.addWidget(QLabel("Algorithm:"))

        self.sort_algo_combo = QComboBox()
        self.sort_algo_combo.addItems(["Merge Sort", "Randomized QuickSort"])
        controls.addWidget(self.sort_algo_combo)

        controls.addSpacing(10)
        controls.addWidget(QLabel("Sort By:"))

        self.sort_key_combo = QComboBox()
        self.sort_key_combo.addItems(["price", "profit"])
        controls.addWidget(self.sort_key_combo)

        controls.addSpacing(10)
        sort_btn = QPushButton(" Run Sort")
        sort_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        sort_btn.clicked.connect(self.on_sort)
        controls.addWidget(sort_btn)

        controls.addStretch()

        self.sort_time_badge = QLabel("Execution Time: --")
        self.sort_time_badge.setObjectName("BadgeLabel")
        controls.addWidget(self.sort_time_badge)

        layout.addLayout(controls)

        self.sort_table = self.create_product_table()
        layout.addWidget(self.sort_table)
        return page

    # ---------------- Tab 2: Selection ----------------
    def build_selection_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        form_box = QGroupBox("Order Statistic Query (Without Full Sorting)")
        grid = QGridLayout(form_box)
        grid.setSpacing(12)

        grid.addWidget(QLabel("Target Query:"), 0, 0)
        self.select_query_combo = QComboBox()
        self.select_query_combo.addItems([
            "k-th Cheapest Product",
            "k-th Most Profitable Product",
            "Median Product Price",
        ])
        self.select_query_combo.currentTextChanged.connect(self.on_query_type_changed)
        grid.addWidget(self.select_query_combo, 0, 1)

        grid.addWidget(QLabel("Pivot Strategy:"), 1, 0)
        self.select_method_combo = QComboBox()
        self.select_method_combo.addItems([
            "Randomized QuickSelect",
            "Median of Medians (Deterministic)",
        ])
        grid.addWidget(self.select_method_combo, 1, 1)

        grid.addWidget(QLabel("Rank (k):"), 2, 0)
        self.k_spin = QSpinBox()
        self.k_spin.setRange(1, 100000)
        self.k_spin.setValue(1)
        grid.addWidget(self.k_spin, 2, 1)

        run_btn = QPushButton(" Find Target Product")
        run_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton))
        run_btn.clicked.connect(self.on_run_selection)
        grid.addWidget(run_btn, 3, 1, alignment=Qt.AlignmentFlag.AlignLeft)
        grid.setColumnStretch(2, 1)

        layout.addWidget(form_box)

        result_box = QGroupBox("Selection Result")
        res_layout = QVBoxLayout(result_box)
        self.select_result_label = QLabel("Select a query above and click 'Find Target Product'.")
        self.select_result_label.setObjectName("ResultCard")
        self.select_result_label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        res_layout.addWidget(self.select_result_label)

        layout.addWidget(result_box, stretch=1)
        return page

    # ---------------- Tab 3: 0/1 Knapsack ----------------
    def build_knapsack_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        controls = QHBoxLayout()
        controls.addWidget(QLabel("Max Carrying Capacity (W):"))

        self.capacity_spin = QSpinBox()
        self.capacity_spin.setRange(0, 5000)
        self.capacity_spin.setValue(50)
        controls.addWidget(self.capacity_spin)

        solve_btn = QPushButton(" Solve 0/1 Knapsack")
        solve_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        solve_btn.clicked.connect(self.on_solve_knapsack)
        controls.addWidget(solve_btn)

        controls.addStretch()

        self.knapsack_badge = QLabel("Max Profit: --  |  Total Weight: --  |  Selected: --")
        self.knapsack_badge.setObjectName("BadgeLabel")
        controls.addWidget(self.knapsack_badge)

        layout.addLayout(controls)

        sel_group = QGroupBox("Optimal Selected Products")
        sel_layout = QVBoxLayout(sel_group)
        self.knapsack_table = self.create_product_table()
        self.knapsack_table.setMaximumHeight(190)
        sel_layout.addWidget(self.knapsack_table)
        layout.addWidget(sel_group)

        dp_group = QGroupBox("Dynamic Programming Table DP[i][w]")
        dp_layout = QVBoxLayout(dp_group)
        self.dp_table = QTableWidget(0, 0)
        self.dp_table.setAlternatingRowColors(True)
        self.dp_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.dp_table.verticalHeader().setVisible(False)
        dp_layout.addWidget(self.dp_table)
        layout.addWidget(dp_group, stretch=1)

        return page

    # ---------------- Tab 4: Benchmarks ----------------
    def build_benchmark_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        top = QHBoxLayout()
        self.bench_btn = QPushButton(" Run Benchmarks (100 to 100,000)")
        self.bench_btn.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        self.bench_btn.clicked.connect(self.on_run_benchmark)
        top.addWidget(self.bench_btn)

        self.bench_progress = QProgressBar()
        self.bench_progress.setVisible(False)
        self.bench_progress.setMaximumWidth(220)
        top.addWidget(self.bench_progress)

        top.addStretch()

        self.bench_status_badge = QLabel("Ready to benchmark")
        self.bench_status_badge.setObjectName("BadgeLabel")
        top.addWidget(self.bench_status_badge)

        layout.addLayout(top)

        self.bench_table = QTableWidget(0, 5)
        self.bench_table.setHorizontalHeaderLabels([
            "Input Size (n)",
            "Sort Key",
            "Merge Sort (ms)",
            "Randomized QuickSort (ms)",
            "Faster Algorithm",
        ])
        self.bench_table.setAlternatingRowColors(True)
        self.bench_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.bench_table.verticalHeader().setVisible(False)
        self.bench_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.bench_table.setMaximumHeight(240)
        layout.addWidget(self.bench_table)

        self.chart_widget = BenchmarkChartWidget()
        layout.addWidget(self.chart_widget, stretch=1)

        return page

    # ---------------- Data & Event Handlers ----------------
    def save_active_csv(self):
        os.makedirs(os.path.dirname(ACTIVE_CSV), exist_ok=True)
        with open(ACTIVE_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "price", "weight", "priority", "expectedProfit"])
            writer.writerows(self.products)

    def load_initial_data(self):
        default_csv = os.path.join(BASE_DIR, "data", "products.csv")
        if os.path.exists(default_csv):
            self.load_csv_file(default_csv)
        else:
            self.on_generate_sample()

    def load_csv_file(self, path):
        try:
            loaded = []
            with open(path, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                next(reader, None)
                for row in reader:
                    if len(row) >= 5:
                        loaded.append([
                            int(row[0]),
                            float(row[1]),
                            int(row[2]),
                            int(row[3]),
                            float(row[4]),
                        ])
            self.products = loaded
            self.save_active_csv()
            self.fill_product_table(self.sort_table, self.products)
            self.k_spin.setMaximum(max(1, len(self.products)))
            self.status_badge.setText(f"Loaded {len(self.products)} products ({os.path.basename(path)})")
        except Exception as exc:
            QMessageBox.critical(self, "CSV Error", str(exc))

    def on_load_csv(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Products CSV",
            os.path.join(BASE_DIR, "data"),
            "CSV Files (*.csv);;All Files (*.*)",
        )
        if path:
            self.load_csv_file(path)

    def on_generate_sample(self):
        try:
            n = self.sample_spin.value()
            lines = run_cpp_command(["generate", n, 42])
            generated = []
            for line in lines:
                parts = line.split(",")
                generated.append([
                    int(parts[0]),
                    float(parts[1]),
                    int(parts[2]),
                    int(parts[3]),
                    float(parts[4]),
                ])
            self.products = generated
            self.save_active_csv()
            self.fill_product_table(self.sort_table, self.products)
            self.k_spin.setMaximum(max(1, len(self.products)))
            self.status_badge.setText(f"Generated {len(self.products)} sample products")
        except Exception as exc:
            QMessageBox.critical(self, "Generation Error", str(exc))

    def on_sort(self):
        try:
            self.save_active_csv()
            algo = "merge" if self.sort_algo_combo.currentText() == "Merge Sort" else "quick"
            key = self.sort_key_combo.currentText()

            lines = run_cpp_command(["sort", ACTIVE_CSV, algo, key])
            sorted_rows = []
            for line in lines:
                parts = line.split(",")
                if parts[0] == "TIME_MS":
                    self.sort_time_badge.setText(f"Execution Time: {float(parts[1]):.4f} ms")
                else:
                    sorted_rows.append([
                        int(parts[0]),
                        float(parts[1]),
                        int(parts[2]),
                        int(parts[3]),
                        float(parts[4]),
                    ])
            self.fill_product_table(self.sort_table, sorted_rows)
        except Exception as exc:
            QMessageBox.critical(self, "Sorting Error", str(exc))

    def on_query_type_changed(self, text):
        self.k_spin.setEnabled(text != "Median Product Price")

    def on_run_selection(self):
        try:
            self.save_active_csv()
            query = self.select_query_combo.currentText()
            method = "mom" if "Median of Medians" in self.select_method_combo.currentText() else "random"

            if query == "Median Product Price":
                lines = run_cpp_command(["select", ACTIVE_CSV, method, "median", 1])
                median_val = float(lines[0].split(",")[1])
                self.select_result_label.setText(
                    f"Strategy : {self.select_method_combo.currentText()}\n"
                    f"Result   : Median Product Price = ${median_val:.2f}"
                )
            else:
                k = self.k_spin.value()
                mode = "cheapest" if query == "k-th Cheapest Product" else "profitable"
                lines = run_cpp_command(["select", ACTIVE_CSV, method, mode, k])
                parts = lines[0].split(",")
                self.select_result_label.setText(
                    f"Query           : {query} (k = {k})\n"
                    f"Strategy        : {self.select_method_combo.currentText()}\n"
                    f"--------------------------------------------------\n"
                    f"Product ID      : {parts[1]}\n"
                    f"Price           : ${float(parts[2]):.2f}\n"
                    f"Weight          : {parts[3]}\n"
                    f"Priority        : {parts[4]}\n"
                    f"Expected Profit : ${float(parts[5]):.2f}"
                )
        except Exception as exc:
            QMessageBox.critical(self, "Selection Error", str(exc))

    def on_solve_knapsack(self):
        try:
            self.save_active_csv()
            capacity = self.capacity_spin.value()
            lines = run_cpp_command(["knapsack", ACTIVE_CSV, capacity])

            selected_rows = []
            dp_rows = []
            max_profit = 0.0
            total_weight = 0

            for line in lines:
                parts = line.split(",")
                if parts[0] == "SUMMARY":
                    max_profit = float(parts[1])
                    total_weight = int(parts[2])
                elif parts[0] == "SELECTED":
                    selected_rows.append([
                        int(parts[1]),
                        float(parts[2]),
                        int(parts[3]),
                        int(parts[4]),
                        float(parts[5]),
                    ])
                elif parts[0] == "DP_ROW":
                    dp_rows.append([f"{float(v):.1f}" for v in parts[1:]])

            self.knapsack_badge.setText(
                f"Max Profit: ${max_profit:.2f}  |  Total Weight: {total_weight}/{capacity}  |  Selected: {len(selected_rows)}"
            )
            self.fill_product_table(self.knapsack_table, selected_rows)

            if dp_rows:
                num_cols = len(dp_rows[0])
                self.dp_table.setRowCount(len(dp_rows))
                self.dp_table.setColumnCount(num_cols + 1)
                headers = ["Item (i)"] + [f"w={w}" for w in range(num_cols)]
                self.dp_table.setHorizontalHeaderLabels(headers)

                for i, row in enumerate(dp_rows):
                    row_label = QTableWidgetItem(f"Item {i}")
                    row_label.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    row_label.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                    self.dp_table.setItem(i, 0, row_label)

                    for w, val in enumerate(row):
                        cell = QTableWidgetItem(val)
                        cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.dp_table.setItem(i, w + 1, cell)

                self.dp_table.horizontalHeader().setSectionResizeMode(
                    QHeaderView.ResizeMode.ResizeToContents
                )
        except Exception as exc:
            QMessageBox.critical(self, "Knapsack Error", str(exc))

    def on_run_benchmark(self):
        self.bench_btn.setEnabled(False)
        self.bench_progress.setRange(0, 0)
        self.bench_progress.setVisible(True)
        self.bench_status_badge.setText("Benchmarking 100 to 100,000 items...")

        self.worker = BenchmarkWorker()
        self.worker.finished_rows.connect(self.on_benchmark_finished)
        self.worker.failed.connect(self.on_benchmark_failed)
        self.worker.start()

    def on_benchmark_finished(self, rows):
        self.bench_btn.setEnabled(True)
        self.bench_progress.setVisible(False)
        self.bench_status_badge.setText("Benchmark complete")

        self.bench_table.setRowCount(len(rows))
        for r, (n, key, m_ms, q_ms, faster) in enumerate(rows):
            values = [f"{n:,}", key, f"{m_ms:.4f}", f"{q_ms:.4f}", faster]
            for c, text in enumerate(values):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if c == 4:
                    item.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                    item.setForeground(QColor("#15803d"))
                self.bench_table.setItem(r, c, item)

        self.chart_widget.set_data(rows)

    def on_benchmark_failed(self, error_msg):
        self.bench_btn.setEnabled(True)
        self.bench_progress.setVisible(False)
        self.bench_status_badge.setText("Benchmark failed")
        QMessageBox.critical(self, "Benchmark Error", error_msg)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    window = ResourceAllocationWindow()
    window.show()
    sys.exit(app.exec())