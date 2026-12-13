#ifndef KNAPSACK_H
#define KNAPSACK_H

#include "Product.h"
#include <vector>

struct KnapsackResult {
    double maxProfit{};
    int totalWeight{};
    std::vector<Product> selected;
    std::vector<std::vector<double>> dp;
};

KnapsackResult solveKnapsack(const std::vector<Product>& products, int capacity);

#endif
