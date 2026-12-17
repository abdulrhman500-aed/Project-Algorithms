#include "Knapsack.h"
#include <algorithm>
#include <stdexcept>

KnapsackResult solveKnapsack(const std::vector<Product> &products, int capacity)
{
    if (capacity < 0)
    {
        throw std::invalid_argument("Capacity cannot be negative.");
    }

    int numProducts = products.size();
    std::vector<std::vector<double>> dp(numProducts + 1, std::vector<double>(capacity + 1, 0.0));

    for (int i = 1; i <= numProducts; i++)
    {
        // indexing is different.
        Product currentProduct = products[i - 1];
        int itemWeight = currentProduct.weight;
        double itemProfit = currentProduct.expectedProfit;

        if (itemWeight < 0)
        {
            throw std::invalid_argument("Product weight cannot be negative.");
        }

        for (int currentCapacity = 0; currentCapacity <= capacity; currentCapacity++)
        {
            dp[i][currentCapacity] = dp[i - 1][currentCapacity];

            if (itemWeight <= currentCapacity)
            {
                double includeProfit = itemProfit + dp[i - 1][currentCapacity - itemWeight];
                dp[i][currentCapacity] = std::max(dp[i][currentCapacity], includeProfit);
            }
        }
    }

    KnapsackResult result;
    result.dp = dp;
    result.maxProfit = dp[numProducts][capacity];

    int remainingCapacity = capacity;
    for (int i = numProducts; i > 0; i--)
    {
        if (dp[i][remainingCapacity] > dp[i - 1][remainingCapacity])
        {
            Product chosenProduct = products[i - 1];
            result.selected.push_back(chosenProduct);
            result.totalWeight += chosenProduct.weight;
            remainingCapacity -= chosenProduct.weight;
        }
    }

    std::reverse(result.selected.begin(), result.selected.end());
    return result;
}