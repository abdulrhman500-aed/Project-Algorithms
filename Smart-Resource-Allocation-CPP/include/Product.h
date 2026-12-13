#ifndef PRODUCT_H
#define PRODUCT_H

#include <string>

struct Product {
    int id{};
    double price{};
    int weight{};
    int priority{};
    double expectedProfit{};
};

#endif
