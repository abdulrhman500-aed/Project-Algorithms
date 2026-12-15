#include "Algorithms.h"
#include "Knapsack.h"
#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <sstream>
#include <stdexcept>

using Clock = std::chrono::high_resolution_clock;

std::vector<Product> loadCSV(const std::string &filename)
{
    std::ifstream in(filename);
    if (!in)
        throw std::runtime_error("Cannot open " + filename);
    std::vector<Product> products;
    std::string line;
    std::getline(in, line); // header
    while (std::getline(in, line))
    {
        if (line.empty())
            continue;
        std::stringstream ss(line);
        std::string cell;
        Product p;
        try
        {
            std::getline(ss, cell, ',');
            p.id = std::stoi(cell);
            std::getline(ss, cell, ',');
            p.price = std::stod(cell);
            std::getline(ss, cell, ',');
            p.weight = std::stoi(cell);
            std::getline(ss, cell, ',');
            p.priority = std::stoi(cell);
            std::getline(ss, cell, ',');
            p.expectedProfit = std::stod(cell);
            products.push_back(p);
        }
        catch (...)
        {
            throw std::runtime_error("Invalid CSV row: " + line);
        }
    }
    return products;
}

std::vector<Product> generateProducts(int n, unsigned seed = 42)
{
    std::mt19937 rng(seed);
    std::uniform_real_distribution<double> priceDist(5.0, 500.0);
    std::uniform_int_distribution<int> weightDist(1, 50), priorityDist(1, 5);
    std::uniform_real_distribution<double> profitDist(1.0, 300.0);
    std::vector<Product> v;
    v.reserve(n);
    for (int i = 1; i <= n; ++i)
        v.push_back({i, priceDist(rng), weightDist(rng), priorityDist(rng), profitDist(rng)});
    return v;
}

template <class Function>
double measureMs(Function fn)
{
    auto start = Clock::now();
    fn();
    auto end = Clock::now();
    return std::chrono::duration<double, std::milli>(end - start).count();
}

void benchmark()
{
    std::ofstream out("results/benchmark.csv");
    out << "n,key,merge_sort_ms,randomized_quicksort_ms\n";
    for (int n : {100, 1000, 10000, 100000})
    {
        auto original = generateProducts(n, 100 + n);
        for (const std::string key : {"price", "profit"})
        {
            auto a = original, b = original;
            double mergeMs = measureMs([&]
                                       { Algorithms::mergeSort(a, key); });
            double quickMs = measureMs([&]
                                       { Algorithms::randomizedQuickSort(b, key); });
            out << n << ',' << key << ',' << std::fixed << std::setprecision(4)
                << mergeMs << ',' << quickMs << '\n';
            std::cout << "n=" << n << ", key=" << key
                      << " | Merge Sort: " << mergeMs
                      << " ms | Randomized QuickSort: " << quickMs << " ms\n";
        }
    }
    std::cout << "\nBenchmark saved to results/benchmark.csv\n";
}

int main()
{
    try
    {
        std::vector<Product> products;
        try
        {
            products = loadCSV("data/products.csv");
            std::cout << "Loaded " << products.size() << " products from CSV.\n";
        }
        catch (...)
        {
            products = generateProducts(20);
            std::cout << "CSV not loaded; using 20 generated sample products.\n";
        }

        int choice = -1;
        while (choice != 0)
        {
            std::cout << "\n=== Smart Resource Allocation & Optimization ===\n"
                      << "1. Display products\n"
                      << "2. Merge Sort by price\n"
                      << "3. Randomized QuickSort by expected profit\n"
                      << "4. Find kth cheapest product\n"
                      << "5. Find median product price\n"
                      << "6. Find kth most profitable product\n"
                      << "7. Solve 0/1 Knapsack\n"
                      << "8. Run sorting benchmarks (100 to 100,000)\n"
                      << "0. Exit\nChoice: ";
            if (!(std::cin >> choice))
                break;

            if (choice == 1)
            {
                Algorithms::printProducts(products);
            }
            else if (choice == 2)
            {
                auto copy = products;
                Algorithms::mergeSort(copy, "price");
                Algorithms::printProducts(copy);
            }
            else if (choice == 3)
            {
                auto copy = products;
                Algorithms::randomizedQuickSort(copy, "profit");
                Algorithms::printProducts(copy);
            }
            else if (choice == 4 || choice == 6)
            {
                int k;
                std::cout << "Enter k (1 = smallest/most profitable rank): ";
                std::cin >> k;
                Product p = Algorithms::quickSelect(products, k, choice == 4 ? "price" : "profit");
                std::cout << "Product ID: " << p.id << " | Price: " << p.price
                          << " | Profit: " << p.expectedProfit << '\n';
            }
            else if (choice == 5)
            {
                std::cout << "Median price = " << Algorithms::medianPrice(products) << '\n';
            }
            else if (choice == 7)
            {
                int capacity;
                std::cout << "Enter maximum carrying capacity: ";
                std::cin >> capacity;
                auto result = solveKnapsack(products, capacity);
                std::cout << "Maximum profit: " << result.maxProfit
                          << "\nTotal weight: " << result.totalWeight << '\n';
                std::cout << "Selected products:\n";
                Algorithms::printProducts(result.selected);
                std::cout << "DP table (rows=items considered, columns=capacity 0..W):\n";
                for (const auto &row : result.dp)
                {
                    for (double x : row)
                        std::cout << std::setw(8) << x << ' ';
                    std::cout << '\n';
                }
            }
            else if (choice == 8)
            {
                benchmark();
            }
            else if (choice != 0)
            {
                std::cout << "Invalid choice.\n";
            }
        }
    }
    catch (const std::exception &e)
    {
        std::cerr << "Error: " << e.what() << '\n';
        return 1;
    }
    return 0;
}
