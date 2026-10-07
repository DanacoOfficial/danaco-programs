#include <vector>
#include <map>

std::map<int, int> licznik;

int main() {
    std::pair<int, int> p = {1, 2};
    licznik[p.first] = p.second;
    return static_cast<int>(licznik.size());
}
