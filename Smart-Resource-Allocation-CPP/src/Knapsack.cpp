#include "Knapsack.h"
#include <algorithm>
#include <stdexcept>

KnapsackResult solveKnapsack(const std::vector<Product>& products, int capacity) {
    if (capacity < 0) throw std::invalid_argument("Capacity cannot be negative.");
    const int n = static_cast<int>(products.size());
    std::vector<std::vector<double>> dp(n + 1, std::vector<double>(capacity + 1, 0.0));

    for (int i = 1; i <= n; ++i) {
        const int w = products[i - 1].weight;
        const double profit = products[i - 1].expectedProfit;
        if (w < 0) throw std::invalid_argument("Product weight cannot be negative.");
        for (int c = 0; c <= capacity; ++c) {
            dp[i][c] = dp[i - 1][c];
            if (w <= c)
                dp[i][c] = std::max(dp[i][c], profit + dp[i - 1][c - w]);
        }
    }

    KnapsackResult result;
    result.dp = dp;
    result.maxProfit = dp[n][capacity];
    int c = capacity;
    for (int i = n; i > 0; --i) {
        if (dp[i][c] > dp[i - 1][c]) {
            result.selected.push_back(products[i - 1]);
            result.totalWeight += products[i - 1].weight;
            c -= products[i - 1].weight;
        }
    }
    std::reverse(result.selected.begin(), result.selected.end());
    return result;
}
