cmake_minimum_required(VERSION 3.20)
project(rainfall_mc LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(rainfall_mc STATIC
    src/stubs.cpp
)
target_include_directories(rainfall_mc PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

add_executable(rainfall_mc_cli
    src/main_cli.cpp
)
target_link_libraries(rainfall_mc_cli PRIVATE rainfall_mc)

option(RAINFALL_MC_BUILD_TESTS "Build Catch2 tests" ON)
if(RAINFALL_MC_BUILD_TESTS)
    include(FetchContent)
    FetchContent_Declare(
        Catch2
        GIT_REPOSITORY https://github.com/catchorg/Catch2.git
        GIT_TAG v3.5.2
    )
    FetchContent_MakeAvailable(Catch2)
    add_executable(rainfall_mc_tests
        tests/test_placeholder.cpp
    )
    target_link_libraries(rainfall_mc_tests PRIVATE Catch2::Catch2WithMain rainfall_mc)
    include(CTest)
    add_test(NAME rainfall_mc_tests COMMAND rainfall_mc_tests)
endif()
