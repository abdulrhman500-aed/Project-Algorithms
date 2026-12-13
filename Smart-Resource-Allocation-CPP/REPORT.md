# Technical Report
## Smart Resource Allocation & Optimization

### 1. Problem overview
The system manages products with an ID, price, weight, priority, and expected profit. It sorts inventory, selects ranked products without fully sorting, and maximizes expected profit under a carrying-capacity constraint.

### 2. Sorting algorithms
Both algorithms are implemented directly in C++:
- **Merge Sort:** divides the array into halves, recursively sorts each half, then merges the sorted halves. It guarantees `Θ(n log n)` time and uses `Θ(n)` auxiliary memory.
- **Randomized QuickSort:** chooses a random pivot, partitions the array, and recursively sorts the partitions. Its expected time is `Θ(n log n)` and worst-case time is `Θ(n²)`.

The benchmark tests 100, 1,000, 10,000, and 100,000 products, sorting by price and expected profit. Run menu option 8 to generate `results/benchmark.csv`. Insert the measured values and discuss them here after running on the target machine; timing depends on hardware, compiler, optimization flags, and system load.

### 3. Selection algorithms
Randomized QuickSelect partitions around a random pivot and continues only in the partition containing the requested rank. It finds:
- kth cheapest product (ascending price rank),
- median price (middle rank, or average of the two middle prices for an even-sized dataset),
- kth most profitable product (ascending profit rank; choose `k=1` for lowest profit and `k=n` for highest profit).

Expected time is `Θ(n)` and worst-case time is `Θ(n²)`. It is preferable to fully sorting when only one rank is required because it does not order both partitions.

### 4. Divide and Conquer analysis
Merge Sort recurrence:
`T(n) = 2T(n/2) + Θ(n)`, `T(1)=Θ(1)`.
Using the Master Theorem: `a=2`, `b=2`, and `f(n)=Θ(n)`. Since `n^(log_b a)=n`, the result is `T(n)=Θ(n log n)`.

Randomized QuickSort has expected `Θ(n log n)` performance because randomized pivots make highly unbalanced partitions unlikely over the full execution. Its theoretical worst case remains `Θ(n²)`.

### 5. Dynamic Programming – 0/1 Knapsack
Let `DP[i][c]` be the maximum expected profit using the first `i` products and capacity `c`.

Base case: `DP[0][c]=0` and `DP[i][0]=0`.

Transition:
- If `w_i > c`, `DP[i][c]=DP[i-1][c]`.
- Otherwise, `DP[i][c]=max(DP[i-1][c], p_i + DP[i-1][c-w_i])`.

The implementation stores the full table and backtracks through it to reconstruct selected products. It therefore reports maximum profit, selected products, and total selected weight. Time and space complexity are both `O(nW)`.

Dynamic Programming is suitable because the problem has overlapping subproblems and optimal substructure: the best solution for a given prefix of products and capacity can be built from smaller capacity/prefix states.

### 6. Experimental results
Run the benchmark from menu option 8. The CSV contains the measured runtime for both sorting algorithms, for both keys and all four required input sizes. Do not invent timing values: record the actual output from the machine used for submission.

### 7. Limitations and possible improvements
- Repeat benchmarks and report mean/median times to reduce noise.
- Add correctness tests against `std::sort` and brute-force Knapsack on small cases.
- Use a one-dimensional DP array to reduce Knapsack memory to `O(W)` if the full table is not required; retain a reconstruction strategy if selected products must still be printed.
- Use 64-bit integers or scaled integer profits if the input domain requires exact decimal arithmetic.
- Add command-line arguments and richer CSV validation for larger workflows.
