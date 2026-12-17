#include "Algorithms.h"
#include <algorithm>
#include <iostream>
#include <random>
#include <stdexcept>
#include <iomanip>
#include <ctime>

namespace
{
    double valueOf(const Product &p, const std::string &key)
    {
        if (key == "price")
            return p.price;
        if (key == "profit")
            return p.expectedProfit;
        if (key == "weight")
            return p.weight;
        if (key == "priority")
            return p.priority;
        throw std::invalid_argument("Unknown sort key: " + key);
    }

    void merge(std::vector<Product> &products, int left, int mid, int right, const std::string &key)
    {
        int leftSize = mid - left + 1;
        int rightSize = right - mid;

        std::vector<Product> leftArray(leftSize);
        std::vector<Product> rightArray(rightSize);

        for (int i = 0; i < leftSize; i++)
        {
            leftArray[i] = products[left + i];
        }

        for (int j = 0; j < rightSize; j++)
        {
            rightArray[j] = products[mid + 1 + j];
        }

        int i = 0;
        int j = 0;
        int k = left;

        while (i < leftSize && j < rightSize)
        {
            double leftValue = valueOf(leftArray[i], key);
            double rightValue = valueOf(rightArray[j], key);

            if (leftValue <= rightValue)
            {
                products[k] = leftArray[i];
                i++;
            }
            else
            {
                products[k] = rightArray[j];
                j++;
            }
            k++;
        }

        while (i < leftSize)
        {
            products[k] = leftArray[i];
            i++;
            k++;
        }

        while (j < rightSize)
        {
            products[k] = rightArray[j];
            j++;
            k++;
        }
    }

    void mergeSortRec(std::vector<Product> &products, int left, int right, const std::string &key)
    {
        if (left >= right)
        {
            return;
        }

        int mid = (left + right) / 2;

        mergeSortRec(products, left, mid, key);
        mergeSortRec(products, mid + 1, right, key);
        merge(products, left, mid, right, key);
    }

    int partitionRandom(std::vector<Product> &products, int low, int high,
                        const std::string &key, std::mt19937 &rng)
    {
        int rangeSize = high - low + 1;
        int pivotIndex = low + (rng() % rangeSize);

        Product temp = products[pivotIndex];
        products[pivotIndex] = products[high];
        products[high] = temp;

        double pivot = valueOf(products[high], key);
        int i = low - 1;

        for (int j = low; j < high; j++)
        {
            double currentValue = valueOf(products[j], key);
            if (currentValue <= pivot)
            {
                i++;
                temp = products[i];
                products[i] = products[j];
                products[j] = temp;
            }
        }

        temp = products[i + 1];
        products[i + 1] = products[high];
        products[high] = temp;

        return i + 1;
    }

    void quickSortRec(std::vector<Product> &a, int low, int high,
                      const std::string &key, std::mt19937 &rng)
    {
        if (low >= high)
            return;
        int p = partitionRandom(a, low, high, key, rng);
        quickSortRec(a, low, p - 1, key, rng);
        quickSortRec(a, p + 1, high, key, rng);
    }

    int partitionForSelect(std::vector<Product> &products, int low, int high,
                           const std::string &key, std::mt19937 &rng)
    {
        int rangeSize = high - low + 1;
        int pivotIndex = low + (rng() % rangeSize);

        Product temp = products[pivotIndex];
        products[pivotIndex] = products[high];
        products[high] = temp;

        double pivot = valueOf(products[high], key);
        int i = low;

        for (int j = low; j < high; j++)
        {
            double currentValue = valueOf(products[j], key);
            if (currentValue < pivot)
            {
                temp = products[i];
                products[i] = products[j];
                products[j] = temp;
                i++;
            }
        }

        temp = products[i];
        products[i] = products[high];
        products[high] = temp;

        return i;
    }

    // Helper 1: Sorts a small slice products[start..end] using Insertion Sort
    void sortSmallGroup(std::vector<Product> &products, int start, int end, const std::string &key)
    {
        for (int i = start + 1; i <= end; i++)
        {
            Product currentProduct = products[i];
            double currentValue = valueOf(currentProduct, key);
            int j = i - 1;

            while (j >= start && valueOf(products[j], key) > currentValue)
            {
                products[j + 1] = products[j];
                j--;
            }

            products[j + 1] = currentProduct;
        }
    }

    // Helper 2: Splits products[low..high] into groups of 5 and returns each group's median
    std::vector<Product> collectGroupMedians(std::vector<Product> &products, int low, int high, const std::string &key)
    {
        std::vector<Product> medians;

        for (int groupStart = low; groupStart <= high; groupStart += 5)
        {
            int groupEnd = groupStart + 4;
            if (groupEnd > high)
            {
                groupEnd = high;
            }

            sortSmallGroup(products, groupStart, groupEnd, key);

            int groupSize = groupEnd - groupStart + 1;
            int medianIndex = groupStart + (groupSize / 2);
            medians.push_back(products[medianIndex]);
        }

        return medians;
    }

    // Helper 3: Partitions products[low..high] around the provided pivotProduct
    int partitionAroundPivot(std::vector<Product> &products, int low, int high, const Product &pivotProduct, const std::string &key)
    {
        double pivotValue = valueOf(pivotProduct, key);

        // Locate the chosen pivot product in products[low..high]
        int pivotIndex = low;
        for (int idx = low; idx <= high; idx++)
        {
            if (products[idx].id == pivotProduct.id)
            {
                pivotIndex = idx;
                break;
            }
        }

        // Move pivot to the end so we can scan low..high - 1
        Product temp = products[pivotIndex];
        products[pivotIndex] = products[high];
        products[high] = temp;

        int storeIndex = low;
        for (int j = low; j < high; j++)
        {
            double currentValue = valueOf(products[j], key);
            if (currentValue < pivotValue)
            {
                temp = products[storeIndex];
                products[storeIndex] = products[j];
                products[j] = temp;
                storeIndex++;
            }
        }

        // Place pivot in its final sorted position
        temp = products[storeIndex];
        products[storeIndex] = products[high];
        products[high] = temp;

        return storeIndex;
    }

}

namespace Algorithms
{
    void mergeSort(std::vector<Product> &a, const std::string &key)
    {
        if (!a.empty())
            mergeSortRec(a, 0, static_cast<int>(a.size()) - 1, key);
    }

    void randomizedQuickSort(std::vector<Product> &products, const std::string &key)
    {
        int n = products.size();
        if (n <= 1)
        {
            return;
        }

        std::mt19937 rng(time(0)); // Requires #include <ctime>
        quickSortRec(products, 0, n - 1, key, rng);
    }

    Product quickSelect(std::vector<Product> products, int k, const std::string &key)
    {
        int n = products.size();
        if (k < 1 || k > n)
        {
            throw std::out_of_range("k must be between 1 and number of products.");
        }

        std::mt19937 rng(time(0)); // Requires #include <ctime>

        int targetIndex = k - 1;
        int low = 0;
        int high = n - 1;

        while (low <= high)
        {
            int pivotIndex = partitionForSelect(products, low, high, key, rng);

            if (pivotIndex == targetIndex)
            {
                return products[pivotIndex];
            }
            else if (pivotIndex < targetIndex)
            {
                low = pivotIndex + 1;
            }
            else
            {
                high = pivotIndex - 1;
            }
        }

        throw std::runtime_error("QuickSelect failed.");
    }

    Product deterministicSelect(std::vector<Product> products, int k, const std::string &key)
    {
        int n = products.size();
        if (k < 1 || k > n)
        {
            throw std::out_of_range("k must be between 1 and number of products.");
        }

        int targetIndex = k - 1;
        int low = 0;
        int high = n - 1;

        while (low <= high)
        {
            int totalElements = high - low + 1;
            Product pivotProduct;

            if (totalElements <= 5)
            {
                sortSmallGroup(products, low, high, key);
                int middleIndex = low + (totalElements / 2);
                pivotProduct = products[middleIndex];
            }
            else
            {
                std::vector<Product> medians = collectGroupMedians(products, low, high, key);
                int numMedians = medians.size();
                int middleRank = (numMedians + 1) / 2;
                pivotProduct = deterministicSelect(medians, middleRank, key);
            }

            int pivotIndex = partitionAroundPivot(products, low, high, pivotProduct, key);

            if (pivotIndex == targetIndex)
            {
                return products[pivotIndex];
            }
            else if (pivotIndex < targetIndex)
            {
                low = pivotIndex + 1;
            }
            else
            {
                high = pivotIndex - 1;
            }
        }

        throw std::runtime_error("Deterministic Select failed.");
    }

    double medianPrice(const std::vector<Product> &products)
    {
        int n = products.size();
        if (n == 0)
        {
            throw std::invalid_argument("Dataset is empty.");
        }

        if (n % 2 == 1)
        {
            int middlePosition = (n / 2) + 1;
            Product middleProduct = quickSelect(products, middlePosition, "price");
            return middleProduct.price;
        }
        else
        {
            int leftPosition = n / 2;
            int rightPosition = (n / 2) + 1;

            Product leftProduct = quickSelect(products, leftPosition, "price");
            Product rightProduct = quickSelect(products, rightPosition, "price");

            double median = (leftProduct.price + rightProduct.price) / 2.0;
            return median;
        }
    }

    void printProducts(const std::vector<Product> &products)
    {
        std::cout << std::left
                  << std::setw(8) << "ID"
                  << std::setw(12) << "Price"
                  << std::setw(10) << "Weight"
                  << std::setw(10) << "Priority"
                  << std::setw(16) << "Expected Profit" << "\n";

        std::cout << "--------------------------------------------------------\n";

        std::cout << std::fixed << std::setprecision(2);

        int n = products.size();
        for (int i = 0; i < n; i++)
        {
            Product p = products[i];
            std::cout << std::left
                      << std::setw(8) << p.id
                      << std::setw(12) << p.price
                      << std::setw(10) << p.weight
                      << std::setw(10) << p.priority
                      << std::setw(16) << p.expectedProfit << "\n";
        }
        std::cout << "--------------------------------------------------------\n";
    }
}
