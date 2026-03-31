#pragma once

#include <cstdint>
#include <random>

namespace rainfall_mc {

/// Minimal RNG surface; give each worker a distinct stream (e.g. seed + worker_id).
class IRng {
public:
    virtual ~IRng() = default;
    virtual double uniform01() = 0;
    virtual std::uint64_t poisson(double mean) = 0;
    virtual double gamma(double shape, double scale) = 0;
};

class Mt19937Rng final : public IRng {
public:
    explicit Mt19937Rng(std::uint64_t seed)
        : gen_(static_cast<std::mt19937_64::result_type>(seed)) {}

    double uniform01() override {
        std::uniform_real_distribution<double> u(0.0, 1.0);
        return u(gen_);
    }

    std::uint64_t poisson(double mean) override {
        std::poisson_distribution<std::uint64_t> p(mean);
        return p(gen_);
    }

    double gamma(double shape, double scale) override {
        std::gamma_distribution<double> g(shape, scale);
        return g(gen_);
    }

private:
    std::mt19937_64 gen_;
};

}  // namespace rainfall_mc
