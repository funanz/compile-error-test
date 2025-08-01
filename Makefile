# Copyright 2025 funanz
# https://opensource.org/license/mit
.PHONY: all clean run test test-verbose test-sequential

TARGET=example
SRCS=example.cpp

OBJS=$(SRCS:.cpp=.o)
DEPS=$(SRCS:.cpp=.d)

#CXX=clang++
CXXFLAGS=-std=c++20 -O2 -Wall -MD
#CPPFLAGS=-I ./include
#TARGET_ARCH=-march=native

PYTHON=python3
COMPILE_ERROR_TEST=$(PYTHON) compile-error-test.py -c '$(TEST_CXX)'
TEST_CXX=$(COMPILE.cc) -fsyntax-only -fdiagnostics-color=always -MF /dev/null

all: test

$(TARGET): $(OBJS)
	$(LINK.cc) -o $@ $(OBJS)

clean:
	$(RM) $(TARGET) $(OBJS) $(DEPS)

run: $(TARGET)
	./$(TARGET)

test: run
	$(COMPILE_ERROR_TEST) $(SRCS)

test-verbose: run
	$(COMPILE_ERROR_TEST) -v $(SRCS)

test-sequential: run
	$(COMPILE_ERROR_TEST) -j 1 $(SRCS)

-include $(DEPS)
