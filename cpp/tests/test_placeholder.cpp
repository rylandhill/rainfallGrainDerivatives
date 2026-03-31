#include <catch2/catch_approx.hpp>
#include <catch2/catch_test_macros.hpp>

#include "rainfall_mc/derivative.hpp"
#include "rainfall_mc/path.hpp"
#include "rainfall_mc/rng.hpp"
#include "rainfall_mc/types.hpp"

TEST_CASE("RainfallFloor payoff", "[derivative]") {
    rainfall_mc::RainfallFloor f(100.0, 1.0);
    REQUIRE(f.payoff(30.0) == Catch::Approx(70.0));
    REQUIRE(f.payoff(120.0) == Catch::Approx(0.0));
}

TEST_CASE("RainfallPath deterministic edge", "[path]") {
    rainfall_mc::SimulationParams p{};
    p.t_days = 10;
    p.lambda_day = 0.0;
    p.gamma_shape = 1.0;
    p.gamma_scale = 1.0;
    rainfall_mc::Mt19937Rng rng(42);
    const double x = rainfall_mc::RainfallPath::simulate_total_mm(rng, p);
    REQUIRE(x == Catch::Approx(0.0));
}
