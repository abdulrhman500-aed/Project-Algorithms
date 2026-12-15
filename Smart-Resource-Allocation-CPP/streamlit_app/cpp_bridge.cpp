#include "../include/Product.h"
#include "../include/Algorithms.h"
#include "../include/Knapsack.h"
#include <vector>
#include <algorithm>
#include <exception>

extern "C" {
int sra_sort(Product* data, int n, int key, int algorithm) {
    try {
        if (!data || n < 0) return 0;
        std::vector<Product> v(data, data + n);
        const std::string k = key == 0 ? "price" : "profit";
        if (algorithm == 0) Algorithms::mergeSort(v, k);
        else Algorithms::randomizedQuickSort(v, k);
        std::copy(v.begin(), v.end(), data);
        return 1;
    } catch (...) { return 0; }
}
int sra_select(Product* data, int n, int k, int key, Product* out) {
    try {
        if (!data || !out || n <= 0) return 0;
        std::vector<Product> v(data, data + n);
        *out = Algorithms::quickSelect(v, k, key == 0 ? "price" : "profit");
        return 1;
    } catch (...) { return 0; }
}
double sra_median(Product* data, int n) {
    try {
        if (!data || n <= 0) return 0.0;
        return Algorithms::medianPrice(std::vector<Product>(data, data + n));
    } catch (...) { return 0.0; }
}
int sra_knapsack(Product* data, int n, int capacity, int* indices, int max_indices, double* profit, int* weight) {
    try {
        if (!data || n < 0 || capacity < 0 || !profit || !weight) return 0;
        std::vector<Product> v(data, data + n);
        auto result = solveKnapsack(v, capacity);
        *profit = result.maxProfit; *weight = result.totalWeight;
        int count = 0;
        for (const auto& p : result.selected) {
            for (int i = 0; i < n; ++i) if (v[i].id == p.id) { if (count < max_indices && indices) indices[count] = i; ++count; break; }
        }
        return count;
    } catch (...) { return -1; }
}
}
