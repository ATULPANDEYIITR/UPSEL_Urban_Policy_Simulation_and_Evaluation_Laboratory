cmake_minimum_required(VERSION 3.20)

project(UPSEL_Urban_Policy_Simulation_and_Evaluation_Laboratory
    VERSION 0.1.0
    DESCRIPTION "Native weighted-score verification utility for UPSEL"
    LANGUAGES CXX
)

include(CTest)

add_executable(upsel-score main.cpp)
target_compile_features(upsel-score PRIVATE cxx_std_17)

if(MSVC)
    target_compile_options(upsel-score PRIVATE /W4 /permissive-)
else()
    target_compile_options(upsel-score PRIVATE -Wall -Wextra -Wpedantic -Wconversion -Wshadow)
endif()

if(BUILD_TESTING)
    add_test(NAME weighted_score_valid
        COMMAND upsel-score 40 0.25 60 0.75)
    set_tests_properties(weighted_score_valid PROPERTIES
        PASS_REGULAR_EXPRESSION "composite_score=55.00")

    add_test(NAME weighted_score_rejects_invalid_weights
        COMMAND upsel-score 40 0.20 60 0.60)
    set_tests_properties(weighted_score_rejects_invalid_weights PROPERTIES
        WILL_FAIL TRUE)
endif()
