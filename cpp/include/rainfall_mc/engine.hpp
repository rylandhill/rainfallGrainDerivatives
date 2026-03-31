#pragma once

#include "rainfall_mc/derivative.hpp"
#include "rainfall_mc/path.hpp"
#include "rainfall_mc/rng.hpp"
#include "rainfall_mc/types.hpp"

#include <cmath>
#include <cstdint>

namespace rainfall_mc {

/// Single-threaded batch reducer: (sum_payoffs, count). Wire your ThreadPool to call this per batch.
struct BatchResult {
    double sum_payoffs{0.0};
    std::uint64_t count{0};
};

inline BatchResult run_batch(
    const SimulationParams& sim,
    const MarketParams& mkt,
    IRng& rng,
    std::uint64_t n_paths
) {
    RainfallFloor floor(mkt.strike_mm, mkt.notional_per_mm);
    BatchResult out{};
    for (std::uint64_t i = 0; i < n_paths; ++i) {
        const double x = RainfallPath::simulate_total_mm(rng, sim);
        out.sum_payoffs += floor.payoff(x) * mkt.discount_factor;
        ++out.count;
    }
    return out;
}

inline double mean_with_stderr(const BatchResult& r, double& stderr_out) {
    if (r.count == 0) {
        stderr_out = 0.0;
        return 0.0;
    }
    const double mean = r.sum_payoffs / static_cast<double>(r.count);
    // Caller can compute proper stderr across batches; placeholder for single batch:
    stderr_out = 0.0;
    return mean;
}

}  // namespace rainfall_mc
