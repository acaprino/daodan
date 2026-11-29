#include "calc.h"

int add(int a, int b) {
    return a + b;
}

int twice(int x) {
    return add(x, x);
}

int total(const int *values, int count) {
    int sum = 0;
    for (int i = 0; i < count; i++) {
        sum = add(sum, twice(values[i]));
    }
    return sum;
}
