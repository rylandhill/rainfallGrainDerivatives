#pragma once

#include "rainfall_mc/rng.hpp"
#include "rainfall_mc/types.hpp"

namespace rainfall_mc {

/// One Monte Carlo draw of total seasonal rainfall (mm): N ~ Poisson(lambda*T), wet depths ~ Gamma.
class RainfallPath {
public:
    static double simulate_total_mm(IRng& rng, const SimulationParams& p) {
        const double lambda_total = p.lambda_day * static_cast<double>(p.t_days);
        const auto n = rng.poisson(lambda_total);
        if (n == 0) {
            return 0.0;
        }
        double sum = 0.0;
        for (std::uint64_t i = 0; i < n; ++i) {
            sum += rng.gamma(p.gamma_shape, p.gamma_scale);
        }
        return sum;
    }
};

}  // namespace rainfall_mc
