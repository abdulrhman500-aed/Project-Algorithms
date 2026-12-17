#include "Algorithms.h"
#include "Knapsack.h"
#include <chrono>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

std::vector<Product> loadCSV(const std::string &filename)
{
    std::ifstream in(filename);
    if (!in)
    {
        throw std::runtime_error("Cannot open " + filename);
    }

    std::vector<Product> products;
    std::string line;
    std::getline(in, line); // Skip CSV header

    while (std::getline(in, line))
    {
        if (line.empty() || line == "\r")
        {
            continue;
        }

        std::stringstream ss(line);
        std::string idStr, priceStr, weightStr, priorityStr, profitStr;

        if (!std::getline(ss, idStr, ',') ||
            !std::getline(ss, priceStr, ',') ||
            !std::getline(ss, weightStr, ',') ||
            !std::getline(ss, priorityStr, ',') ||
            !std::getline(ss, profitStr, ','))
        {
            throw std::runtime_error("Incomplete CSV row: " + line);
        }

        try
        {
            Product p;
            p.id = std::stoi(idStr);
            p.price = std::stod(priceStr);
            p.weight = std::stoi(weightStr);
            p.priority = std::stoi(priorityStr);
            p.expectedProfit = std::stod(profitStr);
            products.push_back(p);
        }
        catch (...)
        {
            throw std::runtime_error("Invalid CSV row: " + line);
        }
    }

    return products;
}

std::vector<Product> generateProducts(int n, unsigned int seed = 42)
{
    std::mt19937 rng(seed);
    std::uniform_real_distribution<double> priceDist(5.0, 500.0);
    std::uniform_int_distribution<int> weightDist(1, 50);
    std::uniform_int_distribution<int> priorityDist(1, 5);
    std::uniform_real_distribution<double> profitDist(1.0, 300.0);

    std::vector<Product> products;
    for (int i = 1; i <= n; i++)
    {
        Product p;
        p.id = i;
        p.price = priceDist(rng);
        p.weight = weightDist(rng);
        p.priority = priorityDist(rng);
        p.expectedProfit = profitDist(rng);
        products.push_back(p);
    }

    return products;
}

void benchmark()
{
    std::ofstream out("benchmark.csv");
    if (!out)
    {
        std::cout << "Warning: Could not open benchmark.csv for writing.\n";
    }
    else
    {
        out << "n,key,merge_sort_ms,randomized_quicksort_ms\n";
    }

    std::cout << "\n";
    std::cout << std::left
              << std::setw(16) << "Input Size (n)"
              << std::setw(12) << "Sort Key"
              << std::setw(18) << "Merge Sort (ms)"
              << std::setw(18) << "QuickSort (ms)"
              << std::setw(16) << "Faster" << "\n";

    std::cout << "--------------------------------------------------------------------------------\n";
    std::cout << std::fixed << std::setprecision(4);

    int sizes[4] = {1000, 10000, 100000, 1000000};
    std::string keys[2] = {"price", "profit"};

    for (int s = 0; s < 4; s++)
    {
        int n = sizes[s];
        std::vector<Product> original = generateProducts(n, n);

        for (int k = 0; k < 2; k++)
        {
            std::string key = keys[k];
            std::vector<Product> copyForMerge = original;
            std::vector<Product> copyForQuick = original;

            std::chrono::high_resolution_clock::time_point startMerge = std::chrono::high_resolution_clock::now();
            Algorithms::mergeSort(copyForMerge, key);
            std::chrono::high_resolution_clock::time_point endMerge = std::chrono::high_resolution_clock::now();
            double mergeMs = std::chrono::duration<double, std::milli>(endMerge - startMerge).count();

            std::chrono::high_resolution_clock::time_point startQuick = std::chrono::high_resolution_clock::now();
            Algorithms::randomizedQuickSort(copyForQuick, key);
            std::chrono::high_resolution_clock::time_point endQuick = std::chrono::high_resolution_clock::now();
            double quickMs = std::chrono::duration<double, std::milli>(endQuick - startQuick).count();

            std::string faster = "Tie";
            if (quickMs < mergeMs)
            {
                faster = "QuickSort";
            }
            else if (mergeMs < quickMs)
            {
                faster = "Merge Sort";
            }

            if (out)
            {
                out << n << "," << key << ","
                    << std::fixed << std::setprecision(4)
                    << mergeMs << "," << quickMs << "\n";
            }

            std::cout << std::left
                      << std::setw(16) << n
                      << std::setw(12) << key
                      << std::setw(18) << mergeMs
                      << std::setw(18) << quickMs
                      << std::setw(16) << faster << "\n";
        }
    }

    std::cout << "--------------------------------------------------------------------------------\n";

    if (out)
    {
        std::cout << "Benchmark saved to benchmark.csv\n";
    }
}

int runCommandMode(int argc, char *argv[])
{
    if (argc < 3)
    {
        std::cerr << "Missing command.\n";
        return 1;
    }

    std::string command = argv[2];
    std::cout << std::fixed << std::setprecision(4);

    if (command == "generate" && argc >= 5)
    {
        int n = std::stoi(argv[3]);
        unsigned int seed = std::stoi(argv[4]);
        std::vector<Product> products = generateProducts(n, seed);

        for (int i = 0; i < (int)products.size(); i++)
        {
            Product p = products[i];
            std::cout << p.id << "," << p.price << "," << p.weight << ","
                      << p.priority << "," << p.expectedProfit << "\n";
        }
        return 0;
    }
    else if (command == "sort" && argc >= 6)
    {
        std::string csvPath = argv[3];
        std::string algo = argv[4]; // "merge" or "quick"
        std::string key = argv[5];  // "price" or "profit"

        std::vector<Product> products = loadCSV(csvPath);

        std::chrono::high_resolution_clock::time_point start = std::chrono::high_resolution_clock::now();
        if (algo == "merge")
        {
            Algorithms::mergeSort(products, key);
        }
        else
        {
            Algorithms::randomizedQuickSort(products, key);
        }
        std::chrono::high_resolution_clock::time_point end = std::chrono::high_resolution_clock::now();
        double elapsedMs = std::chrono::duration<double, std::milli>(end - start).count();

        std::cout << "TIME_MS," << elapsedMs << "\n";
        for (int i = 0; i < (int)products.size(); i++)
        {
            Product p = products[i];
            std::cout << p.id << "," << p.price << "," << p.weight << ","
                      << p.priority << "," << p.expectedProfit << "\n";
        }
        return 0;
    }
    else if (command == "select" && argc >= 7)
    {
        std::string csvPath = argv[3];
        std::string method = argv[4];   // "random" or "mom"
        std::string taskType = argv[5]; // "cheapest", "profitable", or "median"
        int k = std::stoi(argv[6]);

        std::vector<Product> products = loadCSV(csvPath);
        int n = products.size();

        if (taskType == "median")
        {
            double med = Algorithms::medianPrice(products);
            std::cout << "MEDIAN," << med << "\n";
            return 0;
        }

        std::string key = (taskType == "cheapest") ? "price" : "profit";
        int rank = k;
        if (taskType == "profitable" && k >= 1 && k <= n)
        {
            rank = n - k + 1;
        }

        Product p;
        if (method == "mom")
        {
            p = Algorithms::deterministicSelect(products, rank, key);
        }
        else
        {
            p = Algorithms::quickSelect(products, rank, key);
        }

        std::cout << "PRODUCT," << p.id << "," << p.price << ","
                  << p.weight << "," << p.priority << "," << p.expectedProfit << "\n";
        return 0;
    }
    else if (command == "knapsack" && argc >= 5)
    {
        std::string csvPath = argv[3];
        int capacity = std::stoi(argv[4]);

        std::vector<Product> products = loadCSV(csvPath);
        KnapsackResult result = solveKnapsack(products, capacity);

        std::cout << "SUMMARY," << result.maxProfit << "," << result.totalWeight << "\n";
        for (int i = 0; i < (int)result.selected.size(); i++)
        {
            Product p = result.selected[i];
            std::cout << "SELECTED," << p.id << "," << p.price << ","
                      << p.weight << "," << p.priority << "," << p.expectedProfit << "\n";
        }

        int rows = result.dp.size();
        int cols = (rows > 0) ? result.dp[0].size() : 0;
        std::cout << "DP_DIM," << rows << "," << cols << "\n";

        for (int i = 0; i < rows; i++)
        {
            std::cout << "DP_ROW";
            for (int w = 0; w < cols; w++)
            {
                std::cout << "," << result.dp[i][w];
            }
            std::cout << "\n";
        }
        return 0;
    }
    else if (command == "benchmark")
    {
        int sizes[4] = {1000, 10000, 100000, 1000000};
        std::string keys[2] = {"price", "profit"};

        for (int s = 0; s < 4; s++)
        {
            int n = sizes[s];
            std::vector<Product> original = generateProducts(n, n);

            for (int k = 0; k < 2; k++)
            {
                std::string key = keys[k];
                std::vector<Product> copyMerge = original;
                std::vector<Product> copyQuick = original;

                std::chrono::high_resolution_clock::time_point t1 = std::chrono::high_resolution_clock::now();
                Algorithms::mergeSort(copyMerge, key);
                std::chrono::high_resolution_clock::time_point t2 = std::chrono::high_resolution_clock::now();
                double mergeMs = std::chrono::duration<double, std::milli>(t2 - t1).count();

                std::chrono::high_resolution_clock::time_point t3 = std::chrono::high_resolution_clock::now();
                Algorithms::randomizedQuickSort(copyQuick, key);
                std::chrono::high_resolution_clock::time_point t4 = std::chrono::high_resolution_clock::now();
                double quickMs = std::chrono::duration<double, std::milli>(t4 - t3).count();

                std::cout << "BENCH," << n << "," << key << "," << mergeMs << "," << quickMs << "\n";
            }
        }
        return 0;
    }

    std::cerr << "Unknown command.\n";
    return 1;
}

int main(int argc, char *argv[])
{
    srand(time(0));

    // If called with --cmd by Python GUI, run in bridge mode
    if (argc > 1 && std::string(argv[1]) == "--cmd")
    {
        try
        {
            return runCommandMode(argc, argv);
        }
        catch (const std::exception &e)
        {
            std::cerr << e.what() << "\n";
            return 1;
        }
    }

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
                      << "8. Run sorting benchmarks (1,000 to 1,000,000)\n"
                      << "0. Exit\nChoice: ";
            if (!(std::cin >> choice))
                break;

            system("cls");
            if (choice == 1)
            {
                std::cout << "Display Products Screen:\n";
                Algorithms::printProducts(products);
            }
            else if (choice == 2)
            {
                std::cout << "Merge Sort by price Screen:\n";
                auto copy = products;
                Algorithms::mergeSort(copy, "price");
                Algorithms::printProducts(copy);
            }
            else if (choice == 3)
            {
                std::cout << "Randomized QuickSort by expected profit Screen:\n";
                auto copy = products;
                Algorithms::randomizedQuickSort(copy, "profit");
                Algorithms::printProducts(copy);
            }
            else if (choice == 4 || choice == 6)
            {
                int n = products.size();
                std::string key = "";

                if (choice == 4)
                {
                    std::cout << "Find kth cheapest product Screen:\n";
                    std::cout << "Enter k (1 = cheapest, up to " << n << "): ";
                    key = "price";
                }
                else
                {
                    std::cout << "Find kth most profitable product Screen:\n";
                    std::cout << "Enter k (1 = most profitable, up to " << n << "): ";
                    key = "profit";
                }

                int k = 0;
                std::cin >> k;

                int method = 1;
                std::cout << "Pivot Method (1 = Randomized QuickSelect, 2 = Median of Medians): ";
                std::cin >> method;

                int rank = k;
                if (choice == 6 && k >= 1 && k <= n)
                {
                    rank = n - k + 1;
                }
                auto copy = products;
                Algorithms::randomizedQuickSort(copy, key);
                Algorithms::printProducts(copy);

                Product p;
                if (method == 2)
                {
                    p = Algorithms::deterministicSelect(products, rank, key);
                }
                else
                {
                    p = Algorithms::quickSelect(products, rank, key);
                }

                // Product p = Algorithms::quickSelect(products, rank, key);
                std::cout << "\nProduct ID: " << p.id << " | Price: " << p.price
                          << " | Profit: " << p.expectedProfit << '\n';
            }
            else if (choice == 5)
            {
                // auto copy = products;
                // Algorithms::randomizedQuickSort(copy, "profit");
                // Algorithms::printProducts(copy);
                std::cout << "Find median product price:\n";
                std::cout << "Median price = " << Algorithms::medianPrice(products) << '\n';
            }
            else if (choice == 7)
            {
                std::cout << "Solve 0/1 Knapsack Screen:\n";
                int capacity = 0;
                std::cout << "Enter maximum carrying capacity: ";

                if (!(std::cin >> capacity) || capacity < 0)
                {
                    std::cin.clear();
                    std::cin.ignore(10000, '\n');
                    std::cout << "Invalid capacity. Please enter a non-negative integer.\n";
                }
                else
                {
                    KnapsackResult result = solveKnapsack(products, capacity);

                    std::cout << std::fixed << std::setprecision(2);
                    std::cout << "\n========================================================\n";
                    std::cout << "0/1 Knapsack Optimization Results\n";
                    std::cout << "========================================================\n";
                    std::cout << std::left
                              << std::setw(18) << "Max Capacity" << ": " << capacity << "\n"
                              << std::setw(18) << "Total Weight" << ": " << result.totalWeight << "\n"
                              << std::setw(18) << "Maximum Profit" << ": " << result.maxProfit << "\n"
                              << std::setw(18) << "Items Selected" << ": " << result.selected.size() << "\n";
                    std::cout << "--------------------------------------------------------\n";

                    std::cout << "Selected Products:\n";
                    if (result.selected.empty())
                    {
                        std::cout << "No products fit within the given capacity.\n";
                    }
                    else
                    {
                        Algorithms::printProducts(result.selected);
                    }

                    std::cout << "\nDP Table (Rows = Items 0..n, Columns = Capacity 0..W):\n";

                    int numRows = result.dp.size();
                    int numCols = result.dp[0].size();
                    //
                    int colsPerBlock = 10;

                    for (int startCol = 0; startCol < numCols; startCol += colsPerBlock)
                    {
                        int endCol = startCol + colsPerBlock - 1;
                        if (endCol >= numCols)
                        {
                            endCol = numCols - 1;
                        }

                        int lineWidth = 10 + (endCol - startCol + 1) * 10;
                        std::cout << std::string(lineWidth, '-') << "\n";

                        // Print column header row (w=0, w=1, ...)
                        std::cout << std::right << std::setw(8) << "Item" << " |";
                        for (int w = startCol; w <= endCol; w++)
                        {
                            std::string colHeader = "w=" + std::to_string(w);
                            std::cout << std::setw(10) << colHeader;
                        }
                        std::cout << "\n"
                                  << std::string(lineWidth, '-') << "\n";

                        // Print DP values for each item row
                        for (int i = 0; i < numRows; i++)
                        {
                            std::string rowLabel = "Item " + std::to_string(i);
                            std::cout << std::right << std::setw(8) << rowLabel << " |";

                            for (int w = startCol; w <= endCol; w++)
                            {
                                std::cout << std::setw(10) << result.dp[i][w];
                            }
                            std::cout << "\n";
                        }

                        std::cout << std::string(lineWidth, '-') << "\n\n";
                    }

                    std::cout << std::left;
                }
            }
            else if (choice == 8)
            {
                std::cout << "Run sorting benchmarks (1,000 to 1,000,000) Screen:\n";
                benchmark();
            }
            else if (choice != 0)
            {
                std::cout << "Invalid choice.\n";
            }
            system("pause");
            system("cls");
        }
    }
    catch (const std::exception &e)
    {
        std::cerr << "Error: " << e.what() << '\n';
        return 1;
    }
    return 0;
}
