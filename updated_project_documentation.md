# Smart Resource Allocation & Optimization

A C++17 implementation of the **Algorithm Design & Analysis** practical exam requirements, paired with modern Python desktop interfaces (**CustomTkinter** and **PySide6**) powered directly by the compiled C++ backend.

---

## Project Structure

```text
Smart-Resource-Allocation-CPP/
├── src/
│   ├── main.cpp              # Interactive CLI menu & --cmd bridge for Python GUIs
│   ├── Algorithms.cpp        # Merge Sort, Randomized QuickSort, QuickSelect & Median of Medians
│   └── Knapsack.cpp          # 0/1 Knapsack Dynamic Programming & item reconstruction
├── include/
│   ├── Product.h             # Product data structure
│   ├── Algorithms.h          # Sorting, selection & formatted output declarations
│   └── Knapsack.h            # KnapsackResult struct & solver declaration
├── data/
│   └── products.csv          # Default input dataset
├── gui_ctk.py                # Modern desktop GUI built with CustomTkinter (Light/Dark themes)
├── gui.py                    # Native desktop GUI built with PySide6 (Qt for Python)
├── benchmark.csv             # Generated sorting benchmark results
├── REPORT.md                 # Technical complexity & experimental evaluation report
└── Smart_Resource_Allocation_Presentation.pptx
```

---

## Features

- **Sorting Algorithms (Task 1):**
  - **Merge Sort** and **Randomized QuickSort** supporting sorting by `price` or `expectedProfit`.
  - Automated execution-time benchmarking across $n \in \{100,\; 1{,}000,\; 10{,}000,\; 100{,}000\}$ products for both keys, exporting results to `benchmark.csv`.
- **Selection Algorithms without Full Sorting (Task 2):**
  - **Randomized QuickSelect** ($O(n)$ expected time) and **Median of Medians** deterministic selection ($O(n)$ guaranteed worst-case time).
  - Finds the **$k$-th cheapest product**, **$k$-th most profitable product**, and **median product price**.
- **0/1 Knapsack Optimization (Task 4):**
  - Bottom-up 2D Dynamic Programming solver maximizing total expected profit within carrying capacity $W$.
  - Reconstructs the optimal subset of products, calculates total weight, and renders formatted DP tables.
- **Desktop GUIs (Python + C++ Engine):**
  - Connects directly to the compiled C++ executable via `--cmd` mode so all core algorithms run at native C++ speed.

---

## Build & Run (C++ CLI)

Compile from the project root so the executable can read `data/products.csv` and write `benchmark.csv`:

### Windows (MinGW)
```bash
g++ -std=c++17 -O2 -Wall -Wextra -Iinclude src/main.cpp src/Algorithms.cpp src/Knapsack.cpp -o smart_resource.exe
smart_resource.exe
```

### Linux / macOS
```bash
g++ -std=c++17 -O2 -Wall -Wextra -Iinclude src/main.cpp src/Algorithms.cpp src/Knapsack.cpp -o smart_resource
./smart_resource
```

### Interactive Console Menu
1. Display products
2. Merge Sort by price
3. Randomized QuickSort by expected profit
4. Find $k$-th cheapest product *(supports Randomized QuickSelect & Median of Medians)*
5. Find median product price
6. Find $k$-th most profitable product *(supports Randomized QuickSelect & Median of Medians)*
7. Solve 0/1 Knapsack
8. Run sorting benchmarks (100 to 100,000)
0. Exit

> For rank `k` (1-based), `k = 1` returns the cheapest product in Option 4 or the most profitable product in Option 6.

---

## Desktop GUI (Python)

Make sure `smart_resource.exe` (or `smart_resource`) is compiled in the project root before launching either GUI.

### Option 1: CustomTkinter Interface (`gui_ctk.py`)
Includes Light/Dark mode switching, `[−]` / `[+]` stepper controls with presets, an interactive DP recurrence row inspector, Linear/Log10 benchmark charts, and CSV export.

```bash
pip install customtkinter
python gui_ctk.py
```

### Option 2: PySide6 Interface (`gui.py`)
Includes custom high-DPI vector icons, KPI summary cards, state-transition highlighting in the DP matrix, and real-time benchmark charts.

```bash
pip install PySide6
python gui.py
```

---

## CSV Format

The first row is treated as a header, followed by rows with five comma-separated numeric values (`id,price,weight,priority,expected_profit`):

```csv
id,price,weight,priority,expected_profit
1,120.50,10,3,80.00
```

If `data/products.csv` is missing or unreadable, the CLI automatically falls back to 20 generated sample products.

---

## Complexity Analysis

| Algorithm | Best / Expected Time | Worst-Case Time | Extra Space |
|---|---:|---:|---:|
| **Merge Sort** | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $O(n)$ |
| **Randomized QuickSort** | $\Theta(n \log n)$ expected | $\Theta(n^2)$ | $O(\log n)$ expected stack |
| **Randomized QuickSelect** | $\Theta(n)$ expected | $\Theta(n^2)$ | $O(n)$ input copy |
| **Median of Medians Select** | $\Theta(n)$ | $\Theta(n)$ | $O(n)$ medians & copy |
| **0/1 Knapsack (2D DP)** | $\Theta(nW)$ | $\Theta(nW)$ | $\Theta(nW)$ |

### Merge Sort Recurrence (Task 3)
$$T(n) = 2T\left(\frac{n}{2}\right) + \Theta(n), \quad T(1) = \Theta(1)$$
By Case 2 of the Master Theorem, $T(n) = \Theta(n \log n)$ regardless of input distribution.

### Selection vs. Full Sorting (Task 2)
Sorting the entire inventory requires $\Theta(n \log n)$ comparisons even when only a single ranked item is needed.
- **Randomized QuickSelect** discards one partition at each step, giving expected recurrence $T(n) = T(n/2) + \Theta(n) = \Theta(n)$.
- **Median of Medians** groups elements into chunks of 5 to guarantee at least $30\%$ of elements are eliminated per step:
  $$T(n) \le T\left(\frac{n}{5}\right) + T\left(\frac{7n}{10}\right) + O(n) = O(n)$$

### 0/1 Knapsack Recurrence (Task 4)
Let $DP[i][w]$ denote the maximum achievable profit using a subset of the first $i$ products within capacity $w$:
$$DP[i][w] = \begin{cases} DP[i-1][w] & \text{if } w_i > w \\ \max\big(DP[i-1][w],\; p_i + DP[i-1][w - w_i]\big) & \text{if } w_i \le w \end{cases}$$
Time and space complexity are both $\Theta(nW)$ (pseudo-polynomial in the numeric capacity $W$).

---

## Notes & Limitations

- **Knapsack Capacity Scaling:** Because the 2D DP table allocates $(n + 1) \times (W + 1)$ entries to support full item reconstruction and table inspection, extremely large capacities $W$ increase memory usage proportionally.
- **Unstable Partitioning:** Products with identical `price` or `expectedProfit` keys may appear in any relative order in QuickSort and QuickSelect, whereas Merge Sort preserves relative order (`<=` comparison).
- **Windows Smart App Control:** Locally compiled unsigned `.exe` binaries may be blocked by Windows 11 Smart App Control; disable Smart App Control in Windows Security or compile inside WSL if needed.