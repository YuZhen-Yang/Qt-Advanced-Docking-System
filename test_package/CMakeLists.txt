cmake_minimum_required(VERSION 3.15)
project(test_package CXX)

find_package(qt${QT_VERSION_MAJOR}advanceddocking-custom REQUIRED CONFIG)
add_executable(example example.cpp)
target_link_libraries(example ads::qt${QT_VERSION_MAJOR}advanceddocking-custom)
