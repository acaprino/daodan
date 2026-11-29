#include "calc.h"

static int check(int got, int want) {
    return got == want ? 0 : 1;
}

int main(void) {
    int values[] = {1, 2};
    int failed = 0;
    failed += check(twice(2), 4);
    failed += check(total(values, 2), 6);
    return failed;
}
