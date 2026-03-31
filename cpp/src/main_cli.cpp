#include "rainfall_mc/engine.hpp"
#include "rainfall_mc/rng.hpp"
#include "rainfall_mc/types.hpp"

#include <cstdlib>
#include <iostream>

int main() {
    rainfall_mc::SimulationParams sim{};
    sim.t_days = 120;
    sim.lambda_day = 0.25;
    sim.gamma_shape = 1.2;
    sim.gamma_scale = 4.0;

    rainfall_mc::MarketParams mkt{};
    mkt.strike_mm = 80.0;
    mkt.notional_per_mm = 1.0;
    mkt.discount_factor = 1.0;

    rainfall_mc::Mt19937Rng rng(12345);
    const auto batch = rainfall_mc::run_batch(sim, mkt, rng, 10'000);
    double stderr = 0.0;
    const double mean = rainfall_mc::mean_with_stderr(batch, stderr);
    std::cout << "{\"mean_payoff\":" << mean << ",\"paths\":" << batch.count << "}\n";
    return EXIT_SUCCESS;
}
