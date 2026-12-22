#include <cmath>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

namespace {

bool parse_number(const char* text, double& value) {
    char* end = nullptr;
    value = std::strtod(text, &end);
    return end != text && *end == '\0' && std::isfinite(value);
}

void print_usage(const char* executable) {
    std::cerr << "Usage: " << executable
              << " VALUE WEIGHT [VALUE WEIGHT ...]\n"
              << "Values must be in [0, 100]; positive weights must sum to 1.\n";
}

}  // namespace

int main(int argc, char* argv[]) {
    if (argc < 3 || (argc - 1) % 2 != 0) {
        print_usage(argv[0]);
        return 2;
    }

    double weighted_total = 0.0;
    double weight_total = 0.0;
    for (int index = 1; index < argc; index += 2) {
        double value = 0.0;
        double weight = 0.0;
        if (!parse_number(argv[index], value) ||
            !parse_number(argv[index + 1], weight)) {
            std::cerr << "Error: all values and weights must be finite numbers.\n";
            return 2;
        }
        if (value < 0.0 || value > 100.0 || weight <= 0.0 || weight > 1.0) {
            std::cerr << "Error: values must be in [0, 100] and weights in (0, 1].\n";
            return 2;
        }
        weighted_total += value * weight;
        weight_total += weight;
    }

    if (std::abs(weight_total - 1.0) > 1e-9) {
        std::cerr << "Error: weights must sum to 1.0.\n";
        return 2;
    }

    std::cout << std::fixed << std::setprecision(2)
              << "composite_score=" << weighted_total << '\n';
    return 0;
}
