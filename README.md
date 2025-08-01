# Compile error test runner

# Run tests

```
$ ./compile-error-test.py example.cpp
OK      MIN_ERROR       example.cpp
OK      MAX_ERROR       example.cpp
OK      MIN_MAX_ERROR1  example.cpp
OK      MIN_MAX_ERROR2  example.cpp
Failed  FAILED_DEMO     example.cpp
Results: 4 passed, 1 failed
```

# Test code

```cpp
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
```
