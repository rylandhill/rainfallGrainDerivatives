#pragma once

#include <cstdint>

namespace rainfall_mc {

/// Single-thread / batch task inputs matching Python reference_mc.RainfallMcParams.
struct SimulationParams {
    int t_days{};
    double lambda_day{};
    double gamma_shape{};
    double gamma_scale{};
    std::uint64_t base_seed{};
    int paths_per_task{};
};

struct MarketParams {
    double strike_mm{};
    double notional_per_mm{1.0};
    double discount_factor{1.0};
};

}  // namespace rainfall_mc
