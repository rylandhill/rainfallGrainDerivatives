#pragma once

#include <string>

namespace rainfall_mc {

/// Optional: read aligned / weather / futures Parquet from disk (Arrow C++).
/// Stub — implement with Apache Arrow or convert Parquet → CSV from Python for early bring-up.
inline bool load_parquet_stub(const std::string& path) {
    (void)path;
    return false;
}

}  // namespace rainfall_mc
