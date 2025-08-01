// Copyright 2025 funanz
// https://opensource.org/license/mit
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

template <typename T, T Min, T Max, T Value>
requires (Value >= Min && Value <= Max)
struct RestrictedValue 
{
    static constexpr int get() { return Value ; }
};

static void test()
{
#if COMPILE_ERROR_TEST_MIN_ERROR
    RestrictedValue<int, 0, 100, -1>(); // Value is less than Min
#elif COMPILE_ERROR_TEST_MAX_ERROR
    RestrictedValue<int, 0, 100, 101>(); // Value exceeds Max
#elif COMPILE_ERROR_TEST_MIN_MAX_ERROR1
    RestrictedValue<int, 100, 0, 0>(); // Min is greater than Max
#elif COMPILE_ERROR_TEST_MIN_MAX_ERROR2
    RestrictedValue<int, 100, 0, 100>(); // Min is greater than Max
#elif COMPILE_ERROR_TEST_FAILED_DEMO
    RestrictedValue<int, 0, 100, 50>(); // [Demo] Not a compilation error
#else
    // Noramal case testing
    static_assert(RestrictedValue<int, 0, 100, 0>::get() == 0);
    static_assert(RestrictedValue<int, 0, 100, 50>::get() == 50);
    static_assert(RestrictedValue<int, 0, 100, 100>::get() == 100);
#endif
}

int main()
{
    test();
}
