// skill: include-what-you-use · danaco-id-0731 · program: include-what-you-use · plik: assets/licznik.cpp
// Zbędny <vector> i brakujący <utility> (std::pair dostępny tylko przechodnio przez <map>).
#include <vector>
#include <map>
std::map<int, int> licznik;
int main() {
    std::pair<int, int> p = {1, 2};
    licznik[p.first] = p.second;
    return static_cast<int>(licznik.size());
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
