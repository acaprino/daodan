cmake_minimum_required(VERSION 3.22)
project(shop LANGUAGES C)

find_package(PkgConfig REQUIRED)
pkg_check_modules(GTK REQUIRED gtk4)
pkg_check_modules(GIO REQUIRED gio-2.0)

add_library(desk STATIC desk.c)
target_include_directories(desk PUBLIC ${GTK_INCLUDE_DIRS})
target_link_libraries(desk PRIVATE ${GTK_LIBRARIES})

add_executable(shop-till till.c)
target_link_libraries(shop-till PRIVATE desk)

add_executable(stock-sync sync.c)
target_include_directories(stock-sync PRIVATE ${GIO_INCLUDE_DIRS})
target_link_libraries(stock-sync PRIVATE ${GIO_LIBRARIES})
