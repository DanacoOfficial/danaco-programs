# skill: cmake · danaco-id-0670 · program: cmake · plik: assets/kalkulator/CMakeLists.txt
cmake_minimum_required(VERSION 3.20)
project(kalkulator VERSION 1.2.0 LANGUAGES C)
enable_testing()
add_library(licz STATIC src/licz.c)
target_include_directories(licz PUBLIC src)
add_executable(kalk src/main.c)
target_link_libraries(kalk PRIVATE licz)
add_test(NAME dodawanie COMMAND kalk)
set_tests_properties(dodawanie PROPERTIES PASS_REGULAR_EXPRESSION "2\\+3=5")
install(TARGETS kalk DESTINATION bin)
set(CPACK_GENERATOR TGZ)
include(CPack)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
