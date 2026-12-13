#ifndef ALGORITHMS_H
#define ALGORITHMS_H

#include "Product.h"
#include <vector>
#include <string>

namespace Algorithms {
    void mergeSort(std::vector<Product>& a, const std::string& key);
    void randomizedQuickSort(std::vector<Product>& a, const std::string& key);
    Product quickSelect(std::vector<Product> a, int k, const std::string& key);
    double medianPrice(const std::vector<Product>& products);
    void printProducts(const std::vector<Product>& products);
}

#endif
