#ifndef ALGORITHMS_H
#define ALGORITHMS_H

#include "Product.h"
#include <vector>
#include <string>

namespace Algorithms {
    void mergeSort(std::vector<Product>& products, const std::string& key);
    void randomizedQuickSort(std::vector<Product>& products, const std::string& key);
    Product quickSelect(std::vector<Product> products, int k, const std::string& key);
    Product deterministicSelect(std::vector<Product> products, int k, const std::string& key);
    double medianPrice(const std::vector<Product>& products);
    void printProducts(const std::vector<Product>& products);
}

#endif