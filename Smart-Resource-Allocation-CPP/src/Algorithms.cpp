#include "Algorithms.h"
#include <algorithm>
#include <iostream>
#include <random>
#include <stdexcept>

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

    void merge(std::vector<Product> &a, int left, int mid, int right,
               const std::string &key)
    {
        std::vector<Product> L(a.begin() + left, a.begin() + mid + 1);
        std::vector<Product> R(a.begin() + mid + 1, a.begin() + right + 1);
        int i = 0, j = 0, k = left;
        while (i < static_cast<int>(L.size()) && j < static_cast<int>(R.size()))
        {
            if (valueOf(L[i], key) <= valueOf(R[j], key))
                a[k++] = L[i++];
            else
                a[k++] = R[j++];
        }
        while (i < static_cast<int>(L.size()))
            a[k++] = L[i++];
        while (j < static_cast<int>(R.size()))
            a[k++] = R[j++];
    }

    void mergeSortRec(std::vector<Product> &a, int l, int r, const std::string &key)
    {
        if (l >= r)
            return;
        int mid = l + (r - l) / 2;
        mergeSortRec(a, l, mid, key);
        mergeSortRec(a, mid + 1, r, key);
        merge(a, l, mid, r, key);
    }

    int partitionRandom(std::vector<Product> &a, int low, int high,
                        const std::string &key, std::mt19937 &rng)
    {
        std::uniform_int_distribution<int> dist(low, high);
        int pivotIndex = dist(rng);
        std::swap(a[pivotIndex], a[high]);
        double pivot = valueOf(a[high], key);
        int i = low - 1;
        for (int j = low; j < high; ++j)
        {
            if (valueOf(a[j], key) <= pivot)
            {
                ++i;
                std::swap(a[i], a[j]);
            }
        }
        std::swap(a[i + 1], a[high]);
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

    int partitionForSelect(std::vector<Product> &a, int low, int high,
                           const std::string &key, std::mt19937 &rng)
    {
        std::uniform_int_distribution<int> dist(low, high);
        int pi = dist(rng);
        std::swap(a[pi], a[high]);
        double pivot = valueOf(a[high], key);
        int i = low;
        for (int j = low; j < high; ++j)
        {
            if (valueOf(a[j], key) < pivot)
                std::swap(a[i++], a[j]);
        }
        std::swap(a[i], a[high]);
        return i;
    }
}

namespace Algorithms
{
    void mergeSort(std::vector<Product> &a, const std::string &key)
    {
        if (!a.empty())
            mergeSortRec(a, 0, static_cast<int>(a.size()) - 1, key);
    }

    void randomizedQuickSort(std::vector<Product> &a, const std::string &key)
    {
        if (a.empty())
            return;
        std::random_device rd;
        std::mt19937 rng(rd());
        quickSortRec(a, 0, static_cast<int>(a.size()) - 1, key, rng);
    }

    Product quickSelect(std::vector<Product> a, int k, const std::string &key)
    {
        if (k < 1 || k > static_cast<int>(a.size()))
            throw std::out_of_range("k must be between 1 and number of products.");
        std::random_device rd;
        std::mt19937 rng(rd());
        int target = k - 1, low = 0, high = static_cast<int>(a.size()) - 1;
        while (low <= high)
        {
            int p = partitionForSelect(a, low, high, key, rng);
            if (p == target)
                return a[p];
            if (p < target)
                low = p + 1;
            else
                high = p - 1;
        }
        throw std::runtime_error("QuickSelect failed.");
    }

    double medianPrice(const std::vector<Product> &products)
    {
        if (products.empty())
            throw std::invalid_argument("Dataset is empty.");
        int n = static_cast<int>(products.size());
        if (n % 2 == 1)
            return quickSelect(products, n / 2 + 1, "price").price;
        double left = quickSelect(products, n / 2, "price").price;
        double right = quickSelect(products, n / 2 + 1, "price").price;
        return (left + right) / 2.0;
    }

    void printProducts(const std::vector<Product> &products)
    {
        std::cout << "ID\tPrice\tWeight\tPriority\tExpected Profit\n";
        for (const auto &p : products)
            std::cout << p.id << '\t' << p.price << '\t' << p.weight << '\t'
                      << p.priority << '\t' << p.expectedProfit << '\n';
    }
}
