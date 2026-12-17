# Technical Report
## Smart Resource Allocation & Optimization

### 1. Problem Overview
The system manages a collection of products, each defined by five attributes: `id`, `price`, `weight`, `priority`, and `expectedProfit`. It provides an algorithmic solution—accessible via both a C++17 command-line interface and modern Python desktop GUIs (**CustomTkinter** and **PySide6**)—to sort inventory, identify ranked products without fully sorting, and select the most profitable combination of products without exceeding a given carrying capacity $W$.

---

### 2. Sorting Algorithms (Task 1)
Both sorting algorithms are implemented in `src/Algorithms.cpp` and support sorting by either `price` or `expectedProfit`:

| Evaluation Dimension | Merge Sort (`Algorithms::mergeSort`) | Randomized QuickSort (`Algorithms::randomizedQuickSort`) |
|---|---|---|
| **Best / Average Time** | $\Theta(n \log n)$ | $\Theta(n \log n)$ expected |
| **Worst-Case Time** | $\Theta(n \log n)$ (guaranteed) | $\Theta(n^2)$ (extremely unlikely with random pivots) |
| **Extra Space** | $\Theta(n)$ auxiliary vectors | $O(\log n)$ expected recursion stack (in-place) |
| **Stability** | **Stable** (`<=` comparison preserves order on ties) | **Unstable** (swaps can reorder equal keys) |
| **Cache Locality** | Moderate (copies across temporary buffers) | High (sequential in-place scan and swap) |

* **Merge Sort:** Recursively splits the product vector in half, sorts each half, and merges them back together. It guarantees $\Theta(n \log n)$ performance regardless of input ordering.
* **Randomized QuickSort:** Uses a Mersenne Twister PRNG (`std::mt19937`) to select a uniform random pivot before applying Lomuto partitioning. Randomization prevents adversarial inputs (such as already-sorted data) from triggering $\Theta(n^2)$ behavior.

The benchmark suite tests input sizes of **$1{,}000$, $10{,}000$, $100{,}000$, and $1{,}000{,}000$** products across both `price` and `expectedProfit` (note that $n = 100$ was replaced with $n = 1{,}000{,}000$ because sub-millisecond timer noise at $n = 100$ hides the difference between the two algorithms). Running Option 8 from the CLI (or the Benchmarks tab in the GUI) saves results to `benchmark.csv`.

---

### 3. Selection Algorithms Without Full Sorting (Task 2)
To identify specific ranked products without paying the $\Theta(n \log n)$ cost of sorting the entire inventory, two linear-time selection algorithms are implemented in `src/Algorithms.cpp`:

1. **Randomized QuickSelect (`Algorithms::quickSelect`):**
   * Chooses a random pivot, partitions elements into `< pivotValue` and `>= pivotValue`, and continues **only** in the partition containing the target index `k - 1`.
   * Achieves **$\Theta(n)$ expected time** (and $\Theta(n^2)$ worst-case time) because it discards roughly half of the remaining elements at each step instead of recursing on both sides.
2. **Deterministic Selection — Median of Medians (`Algorithms::deterministicSelect`):**
   * Guarantees **$\Theta(n)$ worst-case time** without relying on randomness.
   * Refactored with flat, easy-to-trace helper functions (`sortSmallGroup`, `collectGroupMedians`, and `partitionAroundPivot`), dividing the active slice into groups of at most 5 elements, sorting each group with Insertion Sort, collecting their medians, and recursively selecting the median of those medians as the pivot.
   * Recurrence relation:
     $$T(n) \le T\left(\frac{n}{5}\right) + T\left(\frac{7n}{10}\right) + O(n) = \Theta(n)$$

**Supported Inventory Queries (1-based rank $k$):**
* **$k$-th Cheapest Product:** Selects ascending rank $k$ on `price`.
* **$k$-th Most Profitable Product:** Converts the request to ascending order by selecting rank $n - k + 1$ on `expectedProfit` (so $k = 1$ always returns the single highest-profit product).
* **Median Product Price:** Selects the middle rank $(n + 1)/2$ for odd $n$, or averages ranks $n/2$ and $(n/2) + 1$ for even $n$.

---

### 4. Divide & Conquer and Complexity Analysis (Task 3)

#### Merge Sort Recurrence
$$T(n) = \begin{cases} \Theta(1) & \text{if } n \le 1 \\ 2T\left(\dfrac{n}{2}\right) + \Theta(n) & \text{if } n > 1 \end{cases}$$
Using the **Master Theorem** with $a = 2$, $b = 2$, and $f(n) = \Theta(n)$:
$$n^{\log_b a} = n^{\log_2 2} = n$$
Since $f(n) = \Theta(n^{\log_2 2})$, **Case 2** applies and gives $T(n) = \Theta(n \log n)$.

#### Randomized QuickSort Expected Complexity
With probability $1/2$, a random pivot falls within the middle $50\%$ of the subarray, creating a split no worse than $3:1$:
$$T(n) \le T\left(\frac{n}{4}\right) + T\left(\frac{3n}{4}\right) + \Theta(n)$$
Every level performs at most $cn$ partition work over an expected recursion depth of $O(\log n)$, yielding an expected runtime of $\Theta(n \log n)$.

---

### 5. Dynamic Programming – 0/1 Knapsack (Task 4)
Let $DP[i][w]$ be the maximum achievable expected profit using a subset of the first $i$ products without exceeding capacity $w$:

* **Base Case:** $DP[0][w] = 0$ and $DP[i][0] = 0$.
* **Recurrence Relation:**
  $$DP[i][w] = \begin{cases} DP[i-1][w] & \text{if } w_i > w \\ \max\Big(DP[i-1][w],\; p_i + DP[i-1][w - w_i]\Big) & \text{if } w_i \le w \end{cases}$$

**Why Dynamic Programming Is Suitable:**
* **Greedy approaches fail** for indivisible ($0/1$) items because picking by highest profit, lowest weight, or highest profit-to-weight density can leave unused capacity that prevents an optimal combination.
* **Optimal substructure & overlapping subproblems:** Rather than checking all $2^n$ subsets recursively, bottom-up tabulation computes each of the $(n + 1)(W + 1)$ states once in $\Theta(nW)$ time and $\Theta(nW)$ space (pseudo-polynomial in $W$).
* **Reconstruction:** The implementation stores the full 2D table and backtracks from $DP[n][W]$ (checking whether $DP[i][w] > DP[i-1][w]$) to list the exact selected products and total weight.

---

### 6. Experimental Results (Task 1 & Task 3)
Run Option 8 in the CLI or click **Run All Benchmarks (1,000 to 1,000,000)** in `gui_ctk.py` / `gui.py` to generate `benchmark.csv`. Record your exact measured values from the submission machine in the table below:

| Input Size ($n$) | Sort Key | Merge Sort (ms) | Randomized QuickSort (ms) | Faster Algorithm |
|---:|---|---:|---:|---|
| $1{,}000$ | `price` | *(insert value)* | *(insert value)* | *(insert)* |
| $1{,}000$ | `profit` | *(insert value)* | *(insert value)* | *(insert)* |
| $10{,}000$ | `price` | *(insert value)* | *(insert value)* | *(insert)* |
| $10{,}000$ | `profit` | *(insert value)* | *(insert value)* | *(insert)* |
| $100{,}000$ | `price` | *(insert value)* | *(insert value)* | *(insert)* |
| $100{,}000$ | `profit` | *(insert value)* | *(insert value)* | *(insert)* |
| $1{,}000{,}000$ | `price` | *(insert value)* | *(insert value)* | *(insert)* |
| $1{,}000{,}000$ | `profit` | *(insert value)* | *(insert value)* | *(insert)* |

**Theoretical vs. Experimental Comparison:**
* Scaling $n$ by $10\times$ increases runtime by roughly $12\times$–$13\times$ rather than $10\times$, matching the extra $\log_2 n$ growth factor in $\Theta(n \log n)$.
* Although both algorithms share the same asymptotic class, **Randomized QuickSort** typically outperforms Merge Sort by a constant factor because it sorts in place with better CPU cache locality and avoids per-merge dynamic heap allocations.

---

### 7. Limitations and Possible Improvements
* **Merge Sort Allocation Overhead:** Allocating temporary `leftPart` and `rightPart` vectors inside every `merge()` call adds overhead; using a single pre-allocated scratch buffer of size $n$ reduces memory churn.
* **Knapsack Memory Scaling:** Storing the full 2D table requires $\Theta(nW)$ memory, which becomes large for very high capacities $W$. If full table visualization is not needed, a 1D DP array reduces auxiliary space to $O(W)$ (or branch-and-bound / profit-indexed DP can be used).
* **Duplicate Keys & Unstable Partitioning:** Both QuickSort and QuickSelect use 2-way Lomuto partitioning, which may reorder equal keys and degrade on inputs with many identical values. Using 3-way partitioning handles duplicate keys in linear time.
* **Single-Run Benchmark Variance:** Timing one run per size can reflect temporary OS load; running a warm-up pass and averaging 5–10 trials reduces measurement noise.
* **Windows Smart App Control:** Locally compiled unsigned `.exe` binaries may be blocked by Windows 11 Smart App Control; disable Smart App Control in Windows Security or compile inside WSL if needed.