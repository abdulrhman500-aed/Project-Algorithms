# Smart Resource Allocation & Optimization (C++)

A C++17 implementation of the practical exam requirements for Algorithm Design & Analysis.

## Features
- Merge Sort by product price or expected profit.
- Randomized QuickSort by product price or expected profit.
- QuickSelect for the kth cheapest and kth most profitable products.
- Median product price using QuickSelect (middle value or average of two middle values).
- 0/1 Knapsack using a two-dimensional Dynamic Programming table, including reconstruction of selected products.
- Benchmarking for 100, 1,000, 10,000 and 100,000 products, sorting by both price and profit.
- CSV input and a sample dataset.

## Product fields
`id, price, weight, priority, expected_profit`

## Build

### Linux / macOS
```bash
g++ -std=c++17 -O2 -Wall -Wextra -Iinclude src/main.cpp src/Algorithms.cpp src/Knapsack.cpp -o smart_resource
./smart_resource
```

### Windows (MinGW)
```bash
g++ -std=c++17 -O2 -Wall -Wextra -Iinclude src/main.cpp src/Algorithms.cpp src/Knapsack.cpp -o smart_resource.exe
smart_resource.exe
```

Run the program from the project root so it can find `data/products.csv` and write `results/benchmark.csv`.

## Menu
1. Display products
2. Merge Sort by price
3. Randomized QuickSort by expected profit
4. Find kth cheapest product
5. Find median product price
6. Find kth most profitable product
7. Solve 0/1 Knapsack
8. Run benchmarks

For rank `k`, `k=1` means the cheapest product or the most profitable product. QuickSelect uses 1-based `k`.

## CSV format
The first row must be the header. Each following row must contain five comma-separated values:
```csv
id,price,weight,priority,expected_profit
1,120.5,10,3,80
```

If the CSV cannot be loaded, the program falls back to 20 generated sample products.

## Complexity analysis

| Algorithm | Best / Expected | Worst | Extra space |
|---|---:|---:|---:|
| Merge Sort | O(n log n) | O(n log n) | O(n) |
| Randomized QuickSort | Expected O(n log n) | O(n²) | Expected O(log n) recursion |
| Randomized QuickSelect | Expected O(n) | O(n²) | O(n) for copied input + expected O(1) partition state |
| 0/1 Knapsack DP | O(nW) | O(nW) | O(nW) |

### Merge Sort recurrence
`T(n) = 2T(n/2) + Θ(n)`, with `T(1)=Θ(1)`. By the Master Theorem, `T(n)=Θ(n log n)`.

### Randomized QuickSort
Random pivot selection gives expected `Θ(n log n)` time, while an unlucky sequence of pivots can still lead to `Θ(n²)`.

### Selection vs sorting
Sorting the full list costs `Θ(n log n)`; randomized QuickSelect has expected `Θ(n)` time when only one ranked element is needed.

### 0/1 Knapsack
Let `DP[i][c]` be the maximum profit using the first `i` products with capacity `c`:
- If `weight[i] > c`: `DP[i][c] = DP[i-1][c]`
- Otherwise: `DP[i][c] = max(DP[i-1][c], profit[i] + DP[i-1][c-weight[i]])`

The algorithm uses `O(nW)` time and `O(nW)` memory. This is pseudo-polynomial because it depends on the numeric capacity `W`.

## Notes and limitations
- The benchmark measures one run per case. For a stronger experiment, repeat each case several times, report the average, and use identical copies of the same input (already done here).
- Knapsack uses integer weights and a DP table, so very large capacities can require substantial memory.
- Products with equal keys may appear in either order in QuickSelect / QuickSort.
- The program focuses on the required algorithms; it does not include a graphical user interface.

## Qt Desktop GUI

A professional desktop interface is included in `qt/` and uses the same C++ algorithm implementation in `src/`.

### Requirements
- Qt 5.15+ or Qt 6 (Widgets)
- CMake 3.16+
- C++17 compiler

### Build with CMake

```bash
cmake -S . -B build
cmake --build build --config Release
```

Run the generated `smart_resource_gui` executable. On Windows, the executable is typically in `build/Release/` for multi-configuration generators or directly in `build/` for MinGW/Makefiles.

### GUI features
- Overview dashboard with product count, median price and total expected profit.
- CSV import with basic input validation.
- Product inventory table and product-ID search.
- Merge Sort and Randomized QuickSort by price or expected profit.
- QuickSelect for kth cheapest / kth most profitable and median calculation.
- 0/1 Knapsack optimization with selected-product reconstruction.
- Runtime benchmark suite for 100, 1,000, 10,000 and 100,000 products; exports `results/benchmark.csv`.

The GUI starts with a built-in sample dataset. Use **Import CSV** to load your own file. Expected columns: `id,price,weight,priority,expected_profit`.
