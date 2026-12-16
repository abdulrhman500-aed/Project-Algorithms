import csv
import os
import subprocess
import sys
from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QThread, Signal
from PySide6.QtGui import QColor, QCursor, QFont, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QAbstractSpinBox,
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSpinBox,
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
    background-color: #f1f5f9;
}
QWidget {
    font-family: "Segoe UI", "Inter", Arial, sans-serif;
    font-size: 10pt;
    color: #0f172a;
}

/* Header Banner */
QFrame#HeaderBanner {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1e3a8a, stop:1 #2563eb);
    border-radius: 10px;
}
QLabel#HeaderTitle {
    color: #ffffff;
    font-size: 15pt;
    font-weight: 700;
}
QLabel#HeaderSubtitle {
    color: #dbeafe;
    font-size: 9.5pt;
}

/* Cards & Panels */
QFrame#Card, QFrame#StatCard {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
}
QLabel#SectionTitle {
    font-size: 11pt;
    font-weight: 700;
    color: #0f172a;
}
QLabel#FieldLabel {
    font-weight: 600;
    color: #475569;
}
QLabel#StatTitle {
    font-size: 8.5pt;
    font-weight: 700;
    color: #64748b;
    text-transform: uppercase;
}
QLabel#StatValue {
    font-size: 13pt;
    font-weight: 700;
    color: #0f172a;
}

/* Primary & Secondary Buttons */
QPushButton {
    background-color: #2563eb;
    color: #ffffff;
    border: 1px solid #2563eb;
    border-radius: 7px;
    padding: 7px 16px;
    min-height: 22px;
    font-weight: 600;
    font-size: 9.5pt;
}
QPushButton:hover {
    background-color: #1d4ed8;
    border-color: #1d4ed8;
}
QPushButton:pressed {
    background-color: #1e40af;
}
QPushButton:disabled {
    background-color: #cbd5e1;
    border-color: #cbd5e1;
    color: #64748b;
}

QPushButton#SecondaryBtn {
    background-color: #ffffff;
    color: #1e293b;
    border: 1px solid #cbd5e1;
}
QPushButton#SecondaryBtn:hover {
    background-color: #f8fafc;
    border-color: #94a3b8;
}
QPushButton#SecondaryBtn:pressed {
    background-color: #e2e8f0;
}

QPushButton#SuccessBtn {
    background-color: #059669;
    border-color: #059669;
    color: #ffffff;
}
QPushButton#SuccessBtn:hover {
    background-color: #047857;
    border-color: #047857;
}

/* Explicit Stepper (- / +) Buttons */
QPushButton#StepperBtn {
    background-color: #f8fafc;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    padding: 0px;
    min-width: 34px;
    max-width: 34px;
    min-height: 34px;
    max-height: 34px;
    font-size: 13pt;
    font-weight: 700;
}
QPushButton#StepperBtn:hover {
    background-color: #eff6ff;
    border-color: #2563eb;
    color: #2563eb;
}
QPushButton#StepperBtn:pressed {
    background-color: #dbeafe;
}
QPushButton#StepperBtn:disabled {
    background-color: #f1f5f9;
    border-color: #e2e8f0;
    color: #94a3b8;
}

/* Inputs */
QComboBox {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    padding: 6px 12px;
    min-height: 22px;
    font-weight: 500;
}
QComboBox:hover {
    border-color: #94a3b8;
}
QComboBox:focus {
    border: 1.5px solid #2563eb;
}
QComboBox::drop-down {
    border: none;
    width: 24px;
}

QSpinBox#StepperValue {
    background-color: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    padding: 4px 8px;
    min-height: 24px;
    font-weight: 700;
    font-size: 10pt;
    color: #0f172a;
}
QSpinBox#StepperValue:focus {
    border: 1.5px solid #2563eb;
}
QSpinBox#StepperValue:disabled {
    background-color: #f1f5f9;
    color: #94a3b8;
}

/* Tabs & ScrollArea */
QTabWidget::pane {
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    background-color: #ffffff;
    top: -1px;
}
QScrollArea {
    background-color: transparent;
    border: none;
}
QWidget#ScrollContent {
    background-color: #ffffff;
}
QTabBar::tab {
    background-color: #e2e8f0;
    color: #475569;
    padding: 10px 20px;
    margin-right: 6px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-weight: 600;
}
QTabBar::tab:hover {
    background-color: #cbd5e1;
    color: #1e293b;
}
QTabBar::tab:selected {
    background-color: #ffffff;
    color: #2563eb;
    border: 1px solid #e2e8f0;
    border-bottom-color: #ffffff;
}

/* Tables */
QTableWidget {
    background-color: #ffffff;
    alternate-background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    gridline-color: #f1f5f9;
    selection-background-color: #dbeafe;
    selection-color: #1e3a8a;
}
QTableWidget::item {
    padding: 4px 8px;
    border-bottom: 1px solid #f1f5f9;
}
QHeaderView::section {
    background-color: #f8fafc;
    color: #334155;
    font-weight: 700;
    font-size: 9pt;
    padding: 9px 8px;
    border: none;
    border-bottom: 2px solid #e2e8f0;
}

/* Scrollbars */
QScrollBar:vertical {
    background: #f1f5f9;
    width: 11px;
    border-radius: 5px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background: #cbd5e1;
    border-radius: 5px;
    min-height: 28px;
}
QScrollBar::handle:vertical:hover {
    background: #94a3b8;
}
QScrollBar:horizontal {
    background: #f1f5f9;
    height: 11px;
    border-radius: 5px;
    margin: 2px;
}
QScrollBar::handle:horizontal {
    background: #cbd5e1;
    border-radius: 5px;
    min-width: 28px;
}
QScrollBar::handle:horizontal:hover {
    background: #94a3b8;
}
QScrollBar::add-line, QScrollBar::sub-line {
    width: 0px;
    height: 0px;
}

/* Status Pill & Result Card */
QLabel#DatasetPill {
    background-color: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
    border-radius: 14px;
    padding: 5px 14px;
    font-weight: 700;
    font-size: 9pt;
}
QFrame#ResultBox {
    background-color: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
}
QProgressBar {
    border: none;
    border-radius: 5px;
    background-color: #e2e8f0;
    height: 8px;
}
QProgressBar::chunk {
    background-color: #059669;
    border-radius: 5px;
}
"""


def make_vector_icon(icon_type: str, color_hex: str = "#ffffff") -> QIcon:
    """Renders crisp high-DPI vector icons using QPainter."""
    pixmap = QPixmap(36, 36)
    pixmap.setDevicePixelRatio(2.0)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    pen = QPen(
        QColor(color_hex),
        1.8,
        Qt.PenStyle.SolidLine,
        Qt.PenCapStyle.RoundCap,
        Qt.PenJoinStyle.RoundJoin,
    )
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)

    if icon_type == "folder":
        path = QPainterPath()
        path.moveTo(2.5, 5.5)
        path.lineTo(7.5, 5.5)
        path.lineTo(9.2, 7.5)
        path.lineTo(15.5, 7.5)
        path.lineTo(15.5, 14.0)
        path.lineTo(2.5, 14.0)
        path.closeSubpath()
        painter.drawPath(path)

    elif icon_type == "refresh":
        painter.drawArc(QRectF(3.5, 3.5, 11.0, 11.0), 35 * 16, 285 * 16)
        arrow = QPainterPath()
        arrow.moveTo(12.2, 3.2)
        arrow.lineTo(14.8, 5.2)
        arrow.lineTo(11.8, 6.6)
        painter.drawPath(arrow)

    elif icon_type == "play":
        painter.setBrush(QColor(color_hex))
        tri = QPainterPath()
        tri.moveTo(5.5, 3.8)
        tri.lineTo(14.2, 9.0)
        tri.lineTo(5.5, 14.2)
        tri.closeSubpath()
        painter.drawPath(tri)

    elif icon_type == "sort":
        painter.drawLine(QPointF(3.5, 5.0), QPointF(14.5, 5.0))
        painter.drawLine(QPointF(3.5, 9.0), QPointF(11.0, 9.0))
        painter.drawLine(QPointF(3.5, 13.0), QPointF(7.5, 13.0))

    elif icon_type == "target":
        painter.drawEllipse(QPointF(9.0, 9.0), 6.0, 6.0)
        painter.drawEllipse(QPointF(9.0, 9.0), 2.5, 2.5)
        painter.drawLine(QPointF(9.0, 1.8), QPointF(9.0, 4.0))
        painter.drawLine(QPointF(9.0, 14.0), QPointF(9.0, 16.2))
        painter.drawLine(QPointF(1.8, 9.0), QPointF(4.0, 9.0))
        painter.drawLine(QPointF(14.0, 9.0), QPointF(16.2, 9.0))

    elif icon_type == "bag":
        painter.drawRoundedRect(QRectF(3.5, 6.2, 11.0, 9.0), 2.0, 2.0)
        painter.drawArc(QRectF(6.2, 3.0, 5.6, 6.0), 0, 180 * 16)

    elif icon_type == "chart":
        painter.setBrush(QColor(color_hex))
        painter.drawRoundedRect(QRectF(3.2, 9.5, 2.6, 5.5), 1.0, 1.0)
        painter.drawRoundedRect(QRectF(7.7, 5.0, 2.6, 10.0), 1.0, 1.0)
        painter.drawRoundedRect(QRectF(12.2, 7.2, 2.6, 7.8), 1.0, 1.0)

    painter.end()
    return QIcon(pixmap)


def wrap_in_scroll_area(content_widget: QWidget) -> QScrollArea:
    """Wraps a tab page in an auto-scrolling viewport."""
    content_widget.setObjectName("ScrollContent")
    scroll = QScrollArea()
    scroll.setWidget(content_widget)
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    return scroll


class StepperSpinBox(QWidget):
    """Numeric input flanked by clear, labeled (-) Decrease and (+) Increase buttons."""

    def __init__(
        self,
        minimum: int = 0,
        maximum: int = 100,
        value: int = 1,
        step: int = 1,
        suffix: str = "",
        field_desc: str = "value",
        input_width: int = 95,
    ):
        super().__init__()
        self.field_desc = field_desc

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        self.dec_btn = QPushButton("−")
        self.dec_btn.setObjectName("StepperBtn")
        self.dec_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.dec_btn.setToolTip(f"Decrease {field_desc} (-{step})")
        self.dec_btn.setAutoRepeat(True)
        self.dec_btn.setAutoRepeatDelay(350)
        self.dec_btn.setAutoRepeatInterval(60)
        self.dec_btn.clicked.connect(self._step_down)

        self.spin = QSpinBox()
        self.spin.setObjectName("StepperValue")
        self.spin.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.spin.setRange(minimum, maximum)
        self.spin.setSingleStep(step)
        self.spin.setValue(value)
        if suffix:
            self.spin.setSuffix(suffix)
        self.spin.setFixedWidth(input_width)
        self.spin.setToolTip(f"Type or scroll to set {field_desc} ({minimum:,} to {maximum:,})")
        self.spin.valueChanged.connect(self._sync_buttons)

        self.inc_btn = QPushButton("+")
        self.inc_btn.setObjectName("StepperBtn")
        self.inc_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.inc_btn.setToolTip(f"Increase {field_desc} (+{step})")
        self.inc_btn.setAutoRepeat(True)
        self.inc_btn.setAutoRepeatDelay(350)
        self.inc_btn.setAutoRepeatInterval(60)
        self.inc_btn.clicked.connect(self._step_up)

        layout.addWidget(self.dec_btn)
        layout.addWidget(self.spin)
        layout.addWidget(self.inc_btn)

        self._sync_buttons(value)

    def _step_down(self):
        self.spin.stepBy(-1)

    def _step_up(self):
        self.spin.stepBy(1)

    def _sync_buttons(self, val: int):
        enabled = self.isEnabled()
        self.dec_btn.setEnabled(enabled and val > self.spin.minimum())
        self.inc_btn.setEnabled(enabled and val < self.spin.maximum())

    def value(self) -> int:
        return self.spin.value()

    def setValue(self, val: int):
        self.spin.setValue(val)

    def setMaximum(self, maximum: int):
        self.spin.setMaximum(maximum)
        self.spin.setToolTip(
            f"Type or scroll to set {self.field_desc} ({self.spin.minimum():,} to {maximum:,})"
        )
        self._sync_buttons(self.spin.value())

    def setEnabled(self, enabled: bool):
        super().setEnabled(enabled)
        self.spin.setEnabled(enabled)
        self._sync_buttons(self.spin.value())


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


class StatCard(QFrame):
    """Reusable KPI metric card with colored accent value."""

    def __init__(self, title: str, initial_value: str = "--", accent: str = "#2563eb"):
        super().__init__()
        self.setObjectName("StatCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(4)

        title_lbl = QLabel(title)
        title_lbl.setObjectName("StatTitle")

        self.value_lbl = QLabel(initial_value)
        self.value_lbl.setObjectName("StatValue")
        self.value_lbl.setStyleSheet(f"color: {accent}; font-size: 13pt; font-weight: 700;")

        layout.addWidget(title_lbl)
        layout.addWidget(self.value_lbl)

    def set_value(self, text: str):
        self.value_lbl.setText(text)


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
        self.all_rows = []
        self.filter_key = "price"
        self.setMinimumHeight(300)

    def set_data(self, rows, filter_key="price"):
        self.all_rows = rows
        self.filter_key = filter_key
        self.update()

    def set_filter_key(self, filter_key: str):
        self.filter_key = filter_key
        self.update()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()
        painter.fillRect(rect, QColor("#ffffff"))
        painter.setPen(QPen(QColor("#e2e8f0"), 1))
        painter.drawRoundedRect(rect.adjusted(0, 0, -1, -1), 10, 10)

        rows = [r for r in self.all_rows if r[1] == self.filter_key]
        if not rows:
            painter.setPen(QColor("#64748b"))
            painter.setFont(QFont("Segoe UI", 10))
            painter.drawText(
                rect,
                Qt.AlignmentFlag.AlignCenter,
                "Click 'Run All Benchmarks' to render performance comparison",
            )
            return

        w = rect.width()
        h = rect.height()
        pad_left, pad_right, pad_top, pad_bottom = 72, 32, 46, 44
        plot_w = w - pad_left - pad_right
        plot_h = h - pad_top - pad_bottom
        max_val = max(max(r[2], r[3]) for r in rows) or 1.0

        label_name = "Price" if self.filter_key == "price" else "Expected Profit"
        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        painter.setPen(QColor("#0f172a"))
        painter.drawText(pad_left, 26, f"Execution Time Comparison — Sort by {label_name} (ms)")

        # Legend
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.DemiBold))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#2563eb"))
        painter.drawRoundedRect(w - 245, 13, 14, 14, 3, 3)
        painter.setPen(QColor("#334155"))
        painter.drawText(w - 225, 25, "Merge Sort")

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#f59e0b"))
        painter.drawRoundedRect(w - 135, 13, 14, 14, 3, 3)
        painter.setPen(QColor("#334155"))
        painter.drawText(w - 115, 25, "QuickSort")

        # Gridlines
        painter.setFont(QFont("Segoe UI", 8))
        for step in range(5):
            ratio = step / 4.0
            y = int(pad_top + plot_h * (1.0 - ratio))
            grid_pen = QPen(
                QColor("#e2e8f0"),
                1,
                Qt.PenStyle.DashLine if step > 0 else Qt.PenStyle.SolidLine,
            )
            painter.setPen(grid_pen)
            painter.drawLine(pad_left, y, w - pad_right, y)
            painter.setPen(QColor("#64748b"))
            painter.drawText(10, y + 4, f"{max_val * ratio:.2f}")

        # Grouped Bars
        group_w = plot_w / len(rows)
        bar_w = min(44, int(group_w * 0.28))

        for idx, (n, _key, m_ms, q_ms, _faster) in enumerate(rows):
            cx = int(pad_left + group_w * (idx + 0.5))
            base_y = pad_top + plot_h

            m_h = max(2, int((m_ms / max_val) * plot_h))
            q_h = max(2, int((q_ms / max_val) * plot_h))

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#2563eb"))
            painter.drawRoundedRect(cx - bar_w - 4, base_y - m_h, bar_w, m_h, 4, 4)

            painter.setBrush(QColor("#f59e0b"))
            painter.drawRoundedRect(cx + 4, base_y - q_h, bar_w, q_h, 4, 4)

            painter.setPen(QColor("#1e293b"))
            painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
            painter.drawText(cx - bar_w - 10, base_y - m_h - 6, f"{m_ms:.2f}")
            painter.drawText(cx + 3, base_y - q_h - 6, f"{q_ms:.2f}")

            painter.setPen(QColor("#334155"))
            painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            painter.drawText(cx - 34, base_y + 24, f"n = {n:,}")


class ResourceAllocationWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Resource Allocation & Optimization")
        self.resize(1160, 780)
        self.setMinimumSize(820, 560)
        self.setWindowIcon(make_vector_icon("bag", "#2563eb"))

        self.products = []
        self.worker = None

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(16, 14, 16, 16)
        main_layout.setSpacing(12)

        main_layout.addWidget(self.build_header_banner())
        main_layout.addWidget(self.build_dataset_bar())
        main_layout.addWidget(self.build_tabs(), stretch=1)

        self.load_initial_data()

    def style_button(self, btn: QPushButton, icon_name: str, icon_color: str = "#ffffff", obj_name: str = ""):
        if obj_name:
            btn.setObjectName(obj_name)
        btn.setIcon(make_vector_icon(icon_name, icon_color))
        btn.setIconSize(QSize(16, 16))
        btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        return btn

    # ---------------- Header & Dataset Bar ----------------
    def build_header_banner(self):
        banner = QFrame()
        banner.setObjectName("HeaderBanner")
        layout = QHBoxLayout(banner)
        layout.setContentsMargins(18, 14, 18, 14)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)
        title = QLabel("Smart Resource Allocation & Optimization")
        title.setObjectName("HeaderTitle")
        subtitle = QLabel("Algorithm Design & Analysis  •  Divide & Conquer, Order Statistics & 0/1 Dynamic Programming")
        subtitle.setObjectName("HeaderSubtitle")
        text_col.addWidget(title)
        text_col.addWidget(subtitle)

        layout.addLayout(text_col)
        layout.addStretch()

        self.dataset_pill = QLabel("No dataset loaded")
        self.dataset_pill.setObjectName("DatasetPill")
        layout.addWidget(self.dataset_pill)
        return banner

    def build_dataset_bar(self):
        bar = QFrame()
        bar.setObjectName("Card")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(10)

        lbl_data = QLabel("Dataset Source:")
        lbl_data.setObjectName("FieldLabel")
        layout.addWidget(lbl_data)

        load_btn = QPushButton("Import CSV File")
        self.style_button(load_btn, "folder", "#1e293b", "SecondaryBtn")
        load_btn.clicked.connect(self.on_load_csv)
        layout.addWidget(load_btn)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("color: #e2e8f0;")
        layout.addWidget(sep)

        lbl_sample = QLabel("Sample Size:")
        lbl_sample.setObjectName("FieldLabel")
        layout.addWidget(lbl_sample)

        self.sample_spin = StepperSpinBox(
            minimum=1,
            maximum=100000,
            value=20,
            step=5,
            suffix=" items",
            field_desc="sample product count",
            input_width=105,
        )
        layout.addWidget(self.sample_spin)

        gen_btn = QPushButton("Generate Dataset")
        self.style_button(gen_btn, "refresh", "#ffffff")
        gen_btn.clicked.connect(self.on_generate_sample)
        layout.addWidget(gen_btn)

        layout.addStretch()
        return bar

    # ---------------- Tabs (All Auto-Scrollable) ----------------
    def build_tabs(self):
        self.tabs = QTabWidget()
        self.tabs.setIconSize(QSize(16, 16))
        self.tabs.tabBar().setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.tabs.addTab(
            wrap_in_scroll_area(self.build_sorting_tab()),
            make_vector_icon("sort", "#2563eb"),
            "1. Sorting (Task 1)",
        )
        self.tabs.addTab(
            wrap_in_scroll_area(self.build_selection_tab()),
            make_vector_icon("target", "#2563eb"),
            "2. Selection (Task 2)",
        )
        self.tabs.addTab(
            wrap_in_scroll_area(self.build_knapsack_tab()),
            make_vector_icon("bag", "#2563eb"),
            "3. 0/1 Knapsack (Task 4)",
        )
        self.tabs.addTab(
            wrap_in_scroll_area(self.build_benchmark_tab()),
            make_vector_icon("chart", "#2563eb"),
            "4. Benchmarks (Tasks 1 & 3)",
        )
        return self.tabs

    def create_product_table(self, min_height: int = 240):
        table = QTableWidget(0, 5)
        table.setHorizontalHeaderLabels(
            ["Product ID", "Price ($)", "Weight", "Priority", "Expected Profit ($)"]
        )
        table.setAlternatingRowColors(True)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setShowGrid(False)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(34)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setMinimumHeight(min_height)
        return table

    def fill_product_table(self, table, rows):
        table.setRowCount(len(rows))
        for r, p in enumerate(rows):
            values = [
                f"#{p[0]}",
                f"${p[1]:,.2f}",
                f"{p[2]} kg",
                f"P{p[3]}",
                f"${p[4]:,.2f}",
            ]
            for c, text in enumerate(values):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if c == 0:
                    item.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                table.setItem(r, c, item)

    # ---------------- Tab 1: Sorting ----------------
    def build_sorting_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        self.sort_kpi_algo = StatCard("Active Algorithm", "Merge Sort", "#2563eb")
        self.sort_kpi_key = StatCard("Sort Attribute", "Price ($)", "#0f172a")
        self.sort_kpi_time = StatCard("Execution Time", "-- ms", "#059669")
        self.sort_kpi_count = StatCard("Records Sorted", "0", "#7c3aed")
        kpi_row.addWidget(self.sort_kpi_algo)
        kpi_row.addWidget(self.sort_kpi_key)
        kpi_row.addWidget(self.sort_kpi_time)
        kpi_row.addWidget(self.sort_kpi_count)
        layout.addLayout(kpi_row)

        ctrl_card = QFrame()
        ctrl_card.setObjectName("Card")
        controls = QHBoxLayout(ctrl_card)
        controls.setContentsMargins(14, 10, 14, 10)
        controls.setSpacing(10)

        lbl1 = QLabel("Sorting Algorithm:")
        lbl1.setObjectName("FieldLabel")
        controls.addWidget(lbl1)

        self.sort_algo_combo = QComboBox()
        self.sort_algo_combo.addItems(["Merge Sort", "Randomized QuickSort"])
        self.sort_algo_combo.setMinimumWidth(190)
        self.sort_algo_combo.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        controls.addWidget(self.sort_algo_combo)

        lbl2 = QLabel("Sort Criterion:")
        lbl2.setObjectName("FieldLabel")
        controls.addWidget(lbl2)

        self.sort_key_combo = QComboBox()
        self.sort_key_combo.addItems(["price", "profit"])
        self.sort_key_combo.setMinimumWidth(130)
        self.sort_key_combo.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        controls.addWidget(self.sort_key_combo)

        sort_btn = QPushButton("Sort Inventory")
        self.style_button(sort_btn, "play", "#ffffff")
        sort_btn.clicked.connect(self.on_sort)
        controls.addWidget(sort_btn)

        reset_btn = QPushButton("Reset Order")
        self.style_button(reset_btn, "refresh", "#1e293b", "SecondaryBtn")
        reset_btn.clicked.connect(lambda: self.fill_product_table(self.sort_table, self.products))
        controls.addWidget(reset_btn)

        controls.addStretch()
        layout.addWidget(ctrl_card)

        self.sort_table = self.create_product_table(min_height=340)
        layout.addWidget(self.sort_table, stretch=1)
        return page

   # ---------------- Tab 2: Selection ----------------
    def build_selection_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        self.sel_kpi_mode = StatCard("Selection Mode", "k-th Cheapest", "#2563eb")
        self.sel_kpi_pivot = StatCard("Pivot Strategy", "Randomized QuickSelect", "#0f172a")
        self.sel_kpi_bound = StatCard("Time Complexity", "O(n) Expected", "#059669")
        kpi_row.addWidget(self.sel_kpi_mode)
        kpi_row.addWidget(self.sel_kpi_pivot)
        kpi_row.addWidget(self.sel_kpi_bound)
        layout.addLayout(kpi_row)

        form_card = QFrame()
        form_card.setObjectName("Card")
        grid = QGridLayout(form_card)
        grid.setContentsMargins(18, 16, 18, 16)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(12)

        sec_title = QLabel("Order Statistic Query (Without Sorting Full Inventory)")
        sec_title.setObjectName("SectionTitle")
        grid.addWidget(sec_title, 0, 0, 1, 3)

        l1 = QLabel("Target Query:")
        l1.setObjectName("FieldLabel")
        grid.addWidget(l1, 1, 0)
        self.select_query_combo = QComboBox()
        self.select_query_combo.addItems([
            "k-th Cheapest Product",
            "k-th Most Profitable Product",
            "Median Product Price",
        ])
        self.select_query_combo.setMinimumWidth(260)
        self.select_query_combo.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.select_query_combo.currentTextChanged.connect(self.on_query_type_changed)
        grid.addWidget(self.select_query_combo, 1, 1)

        l2 = QLabel("Pivot Selection:")
        l2.setObjectName("FieldLabel")
        grid.addWidget(l2, 2, 0)
        self.select_method_combo = QComboBox()
        self.select_method_combo.addItems([
            "Randomized QuickSelect",
            "Median of Medians (Deterministic)",
        ])
        self.select_method_combo.setMinimumWidth(260)
        self.select_method_combo.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        grid.addWidget(self.select_method_combo, 2, 1)

        l3 = QLabel("Target Rank (k):")
        l3.setObjectName("FieldLabel")
        grid.addWidget(l3, 3, 0)
        self.k_spin = StepperSpinBox(
            minimum=1,
            maximum=100000,
            value=1,
            step=1,
            field_desc="target rank k",
            input_width=90,
        )
        grid.addWidget(self.k_spin, 3, 1, alignment=Qt.AlignmentFlag.AlignLeft)

        run_btn = QPushButton("Find Target Product")
        self.style_button(run_btn, "target", "#ffffff")
        run_btn.clicked.connect(self.on_run_selection)
        grid.addWidget(run_btn, 4, 1, alignment=Qt.AlignmentFlag.AlignLeft)
        grid.setColumnStretch(2, 1)

        layout.addWidget(form_card)

        # Result Card with 5-Attribute Grid
        res_box = QFrame()
        res_box.setObjectName("ResultBox")
        res_box.setMinimumHeight(175)
        res_layout = QVBoxLayout(res_box)
        res_layout.setContentsMargins(18, 16, 18, 16)
        res_layout.setSpacing(12)

        self.sel_res_header = QLabel("Selection Output — Choose a query above and click 'Find Target Product'")
        self.sel_res_header.setObjectName("SectionTitle")
        res_layout.addWidget(self.sel_res_header)

        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)

        self.sel_card_id = StatCard("Product ID", "--", "#2563eb")
        self.sel_card_price = StatCard("Price", "--", "#0f172a")
        self.sel_card_weight = StatCard("Weight", "--", "#0f172a")
        self.sel_card_prio = StatCard("Priority", "--", "#7c3aed")
        self.sel_card_profit = StatCard("Expected Profit", "--", "#059669")

        cards_row.addWidget(self.sel_card_id)
        cards_row.addWidget(self.sel_card_price)
        cards_row.addWidget(self.sel_card_weight)
        cards_row.addWidget(self.sel_card_prio)
        cards_row.addWidget(self.sel_card_profit)

        res_layout.addLayout(cards_row)
        res_layout.addStretch()

        layout.addWidget(res_box, stretch=1)
        return page

    # ---------------- Tab 3: 0/1 Knapsack ----------------
    def build_knapsack_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        self.ks_kpi_profit = StatCard("Maximum Expected Profit", "$0.00", "#059669")
        self.ks_kpi_weight = StatCard("Capacity Used", "0 / 50 kg", "#2563eb")
        self.ks_kpi_items = StatCard("Products Selected", "0 items", "#7c3aed")
        kpi_row.addWidget(self.ks_kpi_profit)
        kpi_row.addWidget(self.ks_kpi_weight)
        kpi_row.addWidget(self.ks_kpi_items)
        layout.addLayout(kpi_row)

        ctrl_card = QFrame()
        ctrl_card.setObjectName("Card")
        controls = QHBoxLayout(ctrl_card)
        controls.setContentsMargins(14, 10, 14, 10)
        controls.setSpacing(10)

        lbl_cap = QLabel("Max Carrying Capacity (W):")
        lbl_cap.setObjectName("FieldLabel")
        controls.addWidget(lbl_cap)

        self.capacity_spin = StepperSpinBox(
            minimum=0,
            maximum=5000,
            value=50,
            step=5,
            suffix=" kg",
            field_desc="carrying capacity W",
            input_width=95,
        )
        controls.addWidget(self.capacity_spin)

        solve_btn = QPushButton("Solve 0/1 Knapsack")
        self.style_button(solve_btn, "play", "#ffffff", "SuccessBtn")
        solve_btn.clicked.connect(self.on_solve_knapsack)
        controls.addWidget(solve_btn)

        controls.addSpacing(16)
        controls.addWidget(QLabel("Capacity Fill:"))
        self.capacity_bar = QProgressBar()
        self.capacity_bar.setRange(0, 100)
        self.capacity_bar.setValue(0)
        self.capacity_bar.setFixedWidth(180)
        controls.addWidget(self.capacity_bar)

        controls.addStretch()
        layout.addWidget(ctrl_card)

        lbl_sel = QLabel("Optimal Selected Products")
        lbl_sel.setObjectName("SectionTitle")
        layout.addWidget(lbl_sel)

        self.knapsack_table = self.create_product_table(min_height=210)
        layout.addWidget(self.knapsack_table)

        lbl_dp = QLabel("Dynamic Programming Table DP[i][w]  (Green = Optimal Solution, Blue = Active State Transition)")
        lbl_dp.setObjectName("SectionTitle")
        layout.addWidget(lbl_dp)

        self.dp_table = QTableWidget(0, 0)
        self.dp_table.setAlternatingRowColors(True)
        self.dp_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.dp_table.verticalHeader().setVisible(False)
        self.dp_table.verticalHeader().setDefaultSectionSize(32)
        self.dp_table.setMinimumHeight(340)
        layout.addWidget(self.dp_table, stretch=1)

        return page

    # ---------------- Tab 4: Benchmarks ----------------
    def build_benchmark_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        ctrl_card = QFrame()
        ctrl_card.setObjectName("Card")
        top = QHBoxLayout(ctrl_card)
        top.setContentsMargins(14, 10, 14, 10)
        top.setSpacing(12)

        self.bench_btn = QPushButton("Run All Benchmarks (100 to 100,000)")
        self.style_button(self.bench_btn, "play", "#ffffff")
        self.bench_btn.clicked.connect(self.on_run_benchmark)
        top.addWidget(self.bench_btn)

        self.bench_progress = QProgressBar()
        self.bench_progress.setVisible(False)
        self.bench_progress.setFixedWidth(180)
        top.addWidget(self.bench_progress)

        top.addStretch()

        lbl_chart = QLabel("Chart Criterion:")
        lbl_chart.setObjectName("FieldLabel")
        top.addWidget(lbl_chart)

        self.chart_key_combo = QComboBox()
        self.chart_key_combo.addItems(["price", "profit"])
        self.chart_key_combo.setFixedWidth(120)
        self.chart_key_combo.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.chart_key_combo.currentTextChanged.connect(self.on_chart_key_changed)
        top.addWidget(self.chart_key_combo)

        self.bench_status = QLabel("Ready")
        self.bench_status.setObjectName("DatasetPill")
        top.addWidget(self.bench_status)

        layout.addWidget(ctrl_card)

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
        self.bench_table.setShowGrid(False)
        self.bench_table.verticalHeader().setVisible(False)
        self.bench_table.verticalHeader().setDefaultSectionSize(34)
        self.bench_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.bench_table.setMinimumHeight(310)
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
            self.sort_kpi_count.set_value(f"{len(self.products):,}")
            self.dataset_pill.setText(f"{len(self.products):,} Products  •  {os.path.basename(path)}")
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
            self.sort_kpi_count.set_value(f"{len(self.products):,}")
            self.dataset_pill.setText(f"{len(self.products):,} Products  •  Generated Sample")
        except Exception as exc:
            QMessageBox.critical(self, "Generation Error", str(exc))

    def on_sort(self):
        if not self.products:
            QMessageBox.warning(self, "No Data", "Please import a CSV or generate sample products first.")
            return
        try:
            self.save_active_csv()
            algo_label = self.sort_algo_combo.currentText()
            algo = "merge" if algo_label == "Merge Sort" else "quick"
            key = self.sort_key_combo.currentText()

            lines = run_cpp_command(["sort", ACTIVE_CSV, algo, key])
            sorted_rows = []
            for line in lines:
                parts = line.split(",")
                if parts[0] == "TIME_MS":
                    self.sort_kpi_time.set_value(f"{float(parts[1]):.4f} ms")
                else:
                    sorted_rows.append([
                        int(parts[0]),
                        float(parts[1]),
                        int(parts[2]),
                        int(parts[3]),
                        float(parts[4]),
                    ])

            self.sort_kpi_algo.set_value(algo_label)
            self.sort_kpi_key.set_value("Price ($)" if key == "price" else "Expected Profit ($)")
            self.sort_kpi_count.set_value(f"{len(sorted_rows):,}")
            self.fill_product_table(self.sort_table, sorted_rows)
        except Exception as exc:
            QMessageBox.critical(self, "Sorting Error", str(exc))

    def on_query_type_changed(self, text):
        self.k_spin.setEnabled(text != "Median Product Price")
        self.sel_kpi_mode.set_value(text.replace(" Product", ""))

    def on_run_selection(self):
        if not self.products:
            QMessageBox.warning(self, "No Data", "Please import a CSV or generate sample products first.")
            return
        try:
            self.save_active_csv()
            query = self.select_query_combo.currentText()
            method_label = self.select_method_combo.currentText()
            method = "mom" if "Median of Medians" in method_label else "random"

            self.sel_kpi_mode.set_value(query.replace(" Product", ""))
            self.sel_kpi_pivot.set_value("Median of Medians" if method == "mom" else "Randomized QuickSelect")
            self.sel_kpi_bound.set_value("O(n) Worst-Case" if method == "mom" else "O(n) Expected")

            if query == "Median Product Price":
                lines = run_cpp_command(["select", ACTIVE_CSV, method, "median", 1])
                median_val = float(lines[0].split(",")[1])

                self.sel_res_header.setText(
                    f"Selection Output  •  Median Product Price via {method_label} ({len(self.products):,} products)"
                )
                self.sel_card_id.set_value("N/A (Median)")
                self.sel_card_price.set_value(f"${median_val:,.2f}")
                self.sel_card_weight.set_value("--")
                self.sel_card_prio.set_value("--")
                self.sel_card_profit.set_value("--")
            else:
                k = self.k_spin.value()
                mode = "cheapest" if query == "k-th Cheapest Product" else "profitable"
                lines = run_cpp_command(["select", ACTIVE_CSV, method, mode, k])
                parts = lines[0].split(",")

                self.sel_res_header.setText(
                    f"Selection Output  •  {query} (Rank k = {k}) via {method_label}"
                )
                self.sel_card_id.set_value(f"#{parts[1]}")
                self.sel_card_price.set_value(f"${float(parts[2]):,.2f}")
                self.sel_card_weight.set_value(f"{parts[3]} kg")
                self.sel_card_prio.set_value(f"P{parts[4]}")
                self.sel_card_profit.set_value(f"${float(parts[5]):,.2f}")
        except Exception as exc:
            QMessageBox.critical(self, "Selection Error", str(exc))

    def on_solve_knapsack(self):
        if not self.products:
            QMessageBox.warning(self, "No Data", "Please import a CSV or generate sample products first.")
            return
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
                    dp_rows.append([float(v) for v in parts[1:]])

            self.ks_kpi_profit.set_value(f"${max_profit:,.2f}")
            self.ks_kpi_weight.set_value(f"{total_weight} / {capacity} kg")
            self.ks_kpi_items.set_value(f"{len(selected_rows)} of {len(self.products)} items")

            pct = int((total_weight / capacity) * 100) if capacity > 0 else 0
            self.capacity_bar.setValue(min(100, pct))

            self.fill_product_table(self.knapsack_table, selected_rows)

            if dp_rows:
                num_rows = len(dp_rows)
                num_cols = len(dp_rows[0])
                self.dp_table.setRowCount(num_rows)
                self.dp_table.setColumnCount(num_cols + 1)
                headers = ["Item (i)"] + [f"w={w}" for w in range(num_cols)]
                self.dp_table.setHorizontalHeaderLabels(headers)

                for i, row in enumerate(dp_rows):
                    row_label = QTableWidgetItem(f"Item {i}")
                    row_label.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    row_label.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                    self.dp_table.setItem(i, 0, row_label)

                    for w, val in enumerate(row):
                        cell = QTableWidgetItem(f"{val:.1f}")
                        cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                        if i == num_rows - 1 and w == num_cols - 1:
                            cell.setBackground(QColor("#dcfce7"))
                            cell.setForeground(QColor("#15803d"))
                            cell.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                        elif i > 0 and val > dp_rows[i - 1][w]:
                            cell.setBackground(QColor("#eff6ff"))
                            cell.setForeground(QColor("#1d4ed8"))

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
        self.bench_status.setText("Benchmarking 100 to 100,000 items...")

        self.worker = BenchmarkWorker()
        self.worker.finished_rows.connect(self.on_benchmark_finished)
        self.worker.failed.connect(self.on_benchmark_failed)
        self.worker.start()

    def on_chart_key_changed(self, key: str):
        self.chart_widget.set_filter_key(key)

    def on_benchmark_finished(self, rows):
        self.bench_btn.setEnabled(True)
        self.bench_progress.setVisible(False)
        self.bench_status.setText("Benchmark Complete")

        self.bench_table.setRowCount(len(rows))
        for r, (n, key, m_ms, q_ms, faster) in enumerate(rows):
            values = [f"{n:,}", key, f"{m_ms:.4f}", f"{q_ms:.4f}", faster]
            for c, text in enumerate(values):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if c == 4:
                    item.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                    item.setForeground(QColor("#059669" if faster == "QuickSort" else "#2563eb"))
                self.bench_table.setItem(r, c, item)

        self.chart_widget.set_data(rows, self.chart_key_combo.currentText())

    def on_benchmark_failed(self, error_msg):
        self.bench_btn.setEnabled(True)
        self.bench_progress.setVisible(False)
        self.bench_status.setText("Benchmark Failed")
        QMessageBox.critical(self, "Benchmark Error", error_msg)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    window = ResourceAllocationWindow()
    window.show()
    sys.exit(app.exec())