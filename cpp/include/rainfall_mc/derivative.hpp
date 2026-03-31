#pragma once

#include <algorithm>

namespace rainfall_mc {

class RainfallFloor {
public:
    explicit RainfallFloor(double strike_mm, double notional_per_mm = 1.0)
        : strike_mm_(strike_mm)
        , notional_per_mm_(notional_per_mm) {}

    [[nodiscard]] double payoff(double total_rainfall_mm) const {
        const double intrinsic = strike_mm_ - total_rainfall_mm;
        return notional_per_mm_ * std::max(0.0, intrinsic);
    }

private:
    double strike_mm_;
    double notional_per_mm_;
};

}  // namespace rainfall_mc
