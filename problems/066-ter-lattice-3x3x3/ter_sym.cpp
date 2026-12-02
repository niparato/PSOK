// Independent check of nim(TER(P3 x P3 x P3)): top-down from the start position over the positions that are
// actually reachable, each stored once per orbit of the 48 symmetries of the cube (canonical form = the smallest
// transformed mask). A mask is the set of REMAINING vertices; it is terminal (value 0) when one of the 6 faces has
// no remaining vertex. Different method from the two harness programs (which fill all 2^27 masks bottom-up).
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <unordered_map>
#include <vector>

static int idx(int x, int y, int z) { return x + 3 * y + 9 * z; }
static std::array<uint32_t, 6> faces;
static std::vector<std::array<std::array<uint32_t, 256>, 4>> tables;  // per symmetry: 4 byte lookups
static std::unordered_map<uint32_t, uint8_t> memo;

static uint32_t map_mask(const std::array<std::array<uint32_t, 256>, 4>& t, uint32_t m) {
    return t[0][m & 255] | t[1][(m >> 8) & 255] | t[2][(m >> 16) & 255] | t[3][(m >> 24) & 255];
}
static uint32_t canon(uint32_t m) {
    uint32_t best = m;
    for (auto& t : tables) best = std::min(best, map_mask(t, m));
    return best;
}
static bool terminal(uint32_t m) {
    for (uint32_t f : faces) if (!(m & f)) return true;
    return false;
}
static int grundy(uint32_t m) {  // m is canonical and not terminal
    auto it = memo.find(m);
    if (it != memo.end()) return it->second;
    uint32_t seen = 0;
    for (uint32_t bits = m; bits; bits &= bits - 1) {
        uint32_t child = m & ~(bits & (0u - bits));
        seen |= 1u << (terminal(child) ? 0 : grundy(canon(child)));
    }
    int g = 0;
    while (seen >> g & 1) g++;
    memo[m] = uint8_t(g);
    return g;
}
int main() {
    for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) for (int z = 0; z < 3; z++) {
        int v = idx(x, y, z), c[3] = {x, y, z};
        for (int j = 0; j < 3; j++) {
            if (c[j] == 0) faces[2 * j] |= 1u << v;
            if (c[j] == 2) faces[2 * j + 1] |= 1u << v;
        }
    }
    int perm[3] = {0, 1, 2};
    do {
        for (int flips = 0; flips < 8; flips++) {
            std::array<int, 27> map{};
            for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) for (int z = 0; z < 3; z++) {
                int c[3] = {x, y, z}, d[3];
                for (int j = 0; j < 3; j++) { d[j] = c[perm[j]]; if (flips >> j & 1) d[j] = 2 - d[j]; }
                map[idx(x, y, z)] = idx(d[0], d[1], d[2]);
            }
            std::array<std::array<uint32_t, 256>, 4> t{};
            for (int b = 0; b < 4; b++) for (int byte = 0; byte < 256; byte++) {
                uint32_t out = 0;
                for (int k = 0; k < 8; k++) if (byte >> k & 1 && 8 * b + k < 27) out |= 1u << map[8 * b + k];
                t[b][byte] = out;
            }
            tables.push_back(t);
        }
    } while (std::next_permutation(perm, perm + 3));
    uint32_t full = (1u << 27) - 1;
    int g = grundy(canon(full));
    std::printf("symmetries %zu  canonical states %zu  nim(TER(P3xP3xP3)) = %d\n", tables.size(), memo.size(), g);
    // also the four first-move classes: corner, edge middle, face centre, cube centre
    int moves[4] = {idx(0, 0, 0), idx(1, 0, 0), idx(1, 1, 0), idx(1, 1, 1)};
    const char* names[4] = {"corner", "edge", "face", "centre"};
    for (int i = 0; i < 4; i++) std::printf("after removing a %s vertex: %d\n", names[i], grundy(canon(full & ~(1u << moves[i]))));
}
