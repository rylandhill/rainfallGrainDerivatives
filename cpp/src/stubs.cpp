#include "rainfall_mc/derivative.hpp"
#include "rainfall_mc/engine.hpp"
#include "rainfall_mc/io_parquet.hpp"
#include "rainfall_mc/path.hpp"
#include "rainfall_mc/rng.hpp"
#include "rainfall_mc/types.hpp"

// Translation unit to verify headers compile when linked into tests / CLI.

namespace rainfall_mc {
void stubs_touch() {
    SimulationParams s{};
    MarketParams m{};
    Mt19937Rng rng(1);
    (void)run_batch(s, m, rng, 0);
    (void)load_parquet_stub("");
}
}  // namespace rainfall_mc
