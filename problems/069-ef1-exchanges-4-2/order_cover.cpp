// Independent check for 065 (Yuen et al., f(n, s) with s <= 2), written by hand, no SAT solver.
// Decides "is there an instance whose every allocation within k exchanges of the start fails EF1?".
// Why one strict order per agent suffices for s <= 2 (proof in ../../062-ef1-exchanges-3-2/tools/order_check.py):
// a non-EF1 pair (i, j) needs x_b > x_a1 + x_a2 for each good b of B_j and i's own goods a1, a2; a set of these is
// feasible over x >= 0 iff the edges a -> b are acyclic, and then x = 2^rank of a topological order satisfies all.
// Goods are renamed so that the start is A_i = {i*s, ..., i*s + s - 1}. Agents are never permuted.
// For each agent and order, the set of allocations where that agent is not EF1 (utilities 2^rank) is a bit mask;
// a bad instance exists iff one mask per agent covers the whole ball.
// build: clang++ -O2 -std=c++17 order_cover.cpp -o order_cover.exe     run: order_cover.exe n s k [--dump file]
// --dump writes the maximal masks (with one order each) for order_cover_sat.py instead of searching here.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <unordered_set>
#include <vector>

using Mask = std::vector<uint64_t>;
static int n, s, m, words;
static std::vector<std::vector<int>> owner;  // ball: owner[b][g] = agent holding good g

static uint64_t code(const std::vector<int>& o) {
    uint64_t c = 0;
    for (int g = 0; g < m; ++g) c = c * 8 + o[g];
    return c;
}

static bool covers(const Mask& a, const Mask& u) {  // u is a subset of a
    for (int w = 0; w < words; ++w)
        if (u[w] & ~a[w]) return false;
    return true;
}

static std::vector<Mask> maximal(std::vector<Mask> v) {
    std::sort(v.begin(), v.end());
    v.erase(std::unique(v.begin(), v.end()), v.end());
    std::vector<int> pop(v.size());
    for (size_t i = 0; i < v.size(); ++i)
        for (uint64_t x : v[i]) pop[i] += __builtin_popcountll(x);
    std::vector<size_t> idx(v.size());
    std::iota(idx.begin(), idx.end(), 0);
    std::sort(idx.begin(), idx.end(), [&](size_t a, size_t b) { return pop[a] > pop[b]; });
    std::vector<Mask> keep;
    for (size_t i : idx) {
        bool dominated = false;
        for (const Mask& k : keep)
            if (covers(k, v[i])) { dominated = true; break; }
        if (!dominated) keep.push_back(v[i]);
    }
    return keep;
}

static std::vector<std::vector<Mask>> masks;  // per agent, maximal masks
static std::vector<std::vector<std::vector<int>>> orders;  // per agent, one order (goods by rank) for each mask
static std::vector<std::pair<int, int>> chosen;  // (agent, index into masks[agent]) on the covering branch
static long long nodes = 0;

// Each agent still free must take exactly one mask; return true if the free agents can cover u.
static bool cover(Mask u, std::vector<int> freeAgents) {
    ++nodes;
    bool empty = true;
    for (uint64_t x : u) if (x) { empty = false; break; }
    if (empty) return true;
    if (freeAgents.empty()) return false;
    // the uncovered allocation with the fewest options decides the branch
    int best = -1;
    long long bestCount = -1;
    for (int b = 0; b < (int)owner.size(); ++b) {
        if (!(u[b / 64] >> (b % 64) & 1)) continue;
        long long count = 0;
        for (int a : freeAgents)
            for (const Mask& k : masks[a]) count += k[b / 64] >> (b % 64) & 1;
        if (count == 0) return false;
        if (best < 0 || count < bestCount) { best = b; bestCount = count; }
    }
    for (size_t t = 0; t < freeAgents.size(); ++t) {
        int a = freeAgents[t];
        std::vector<int> rest = freeAgents;
        rest.erase(rest.begin() + t);
        std::set<Mask> tried;  // masks of a restricted to u; equal restrictions are the same branch
        for (size_t x = 0; x < masks[a].size(); ++x) {
            const Mask& k = masks[a][x];
            if (!(k[best / 64] >> (best % 64) & 1)) continue;
            Mask r(words), left(words);
            for (int w = 0; w < words; ++w) { r[w] = k[w] & u[w]; left[w] = u[w] & ~k[w]; }
            if (!tried.insert(r).second) continue;
            chosen.push_back({a, (int)x});
            if (cover(left, rest)) return true;
            chosen.pop_back();
        }
    }
    return false;
}

int main(int argc, char** argv) {
    if (argc != 4 && argc != 6) { std::fprintf(stderr, "usage: order_cover n s k [--dump file]\n"); return 2; }
    n = std::atoi(argv[1]); s = std::atoi(argv[2]); int k = std::atoi(argv[3]);
    m = n * s;
    if (s > 2 || m > 12 || n > 7) { std::fprintf(stderr, "only s <= 2 and n*s <= 12\n"); return 2; }
    std::vector<int> start(m);
    for (int g = 0; g < m; ++g) start[g] = g / s;
    std::unordered_set<uint64_t> seen{code(start)};
    owner.push_back(start);
    std::vector<std::vector<int>> frontier{start};
    for (int step = 0; step < k; ++step) {
        std::vector<std::vector<int>> next;
        for (const auto& o : frontier)
            for (int g = 0; g < m; ++g)
                for (int h = g + 1; h < m; ++h) {
                    if (o[g] == o[h]) continue;
                    std::vector<int> p = o;
                    std::swap(p[g], p[h]);
                    if (seen.insert(code(p)).second) { owner.push_back(p); next.push_back(p); }
                }
        frontier = next;
    }
    int ball = (int)owner.size();
    words = (ball + 63) / 64;
    masks.assign(n, {});
    std::vector<int> order(m);
    orders.assign(n, {});
    for (int i = 0; i < n; ++i) {
        std::vector<Mask> all;
        std::map<Mask, std::vector<int>> firstOrder;
        std::iota(order.begin(), order.end(), 0);
        do {
            std::vector<uint64_t> u(m);
            for (int r = 0; r < m; ++r) u[order[r]] = 1ull << r;  // utility 2^rank
            Mask mask(words, 0);
            for (int b = 0; b < ball; ++b) {
                const auto& o = owner[b];
                uint64_t mine = 0;
                for (int g = 0; g < m; ++g) if (o[g] == i) mine += u[g];
                bool bad = false;
                for (int j = 0; j < n && !bad; ++j) {
                    if (j == i) continue;
                    uint64_t total = 0;
                    int count = 0;
                    for (int g = 0; g < m; ++g) if (o[g] == j) { total += u[g]; ++count; }
                    if (count == 0) continue;
                    bool all = true;  // for every g in B_j: u(B_j - g) > u(B_i)
                    for (int g = 0; g < m && all; ++g) if (o[g] == j && !(total - u[g] > mine)) all = false;
                    bad = all;
                }
                if (bad) mask[b / 64] |= 1ull << (b % 64);
            }
            if (firstOrder.emplace(mask, order).second) all.push_back(mask);
        } while (std::next_permutation(order.begin(), order.end()));
        masks[i] = maximal(all);
        for (const Mask& k : masks[i]) orders[i].push_back(firstOrder[k]);
    }
    if (argc == 6 && std::string(argv[4]) == "--dump") {  // masks for an outside cover search (order_cover_sat.py)
        FILE* f = std::fopen(argv[5], "w");
        std::fprintf(f, "%d %d %d %d\n", n, s, k, ball);
        for (int i = 0; i < n; ++i)
            for (size_t x = 0; x < masks[i].size(); ++x) {
                std::fprintf(f, "%d", i);
                for (int w = 0; w < words; ++w) std::fprintf(f, " %llu", (unsigned long long)masks[i][x][w]);
                std::fprintf(f, " |");
                for (int g : orders[i][x]) std::fprintf(f, " %d", g);
                std::fprintf(f, "\n");
            }
        std::fclose(f);
        std::printf("(%d,%d,%d) allocations %d, masks per agent:", n, s, k, ball);
        for (int i = 0; i < n; ++i) std::printf(" %zu", masks[i].size());
        std::printf(", written to %s\n", argv[5]);
        return 0;
    }
    Mask full(words, 0);
    for (int b = 0; b < ball; ++b) full[b / 64] |= 1ull << (b % 64);
    std::vector<int> agents(n);
    std::iota(agents.begin(), agents.end(), 0);
    bool bad = cover(full, agents);
    std::printf("(%d,%d,%d) allocations within k: %d  maximal masks per agent:", n, s, k, ball);
    for (int i = 0; i < n; ++i) std::printf(" %zu", masks[i].size());
    std::printf("  search nodes: %lld  %s\n", nodes, bad ? "bad instance exists" : "no bad instance");
    if (bad) {  // the instance as JSON: utilities 2^rank (an agent off the covering branch gets any order)
        std::vector<std::vector<int>> pick(n, std::vector<int>(m));
        for (int i = 0; i < n; ++i) std::iota(pick[i].begin(), pick[i].end(), 0);
        for (auto [a, x] : chosen) pick[a] = orders[a][x];
        std::printf("{\"n\": %d, \"s\": %d, \"k\": %d, \"utilities\": [", n, s, k);
        for (int i = 0; i < n; ++i) {
            std::vector<uint64_t> u(m);
            for (int r = 0; r < m; ++r) u[pick[i][r]] = 1ull << r;
            std::printf("%s[", i ? ", " : "");
            for (int g = 0; g < m; ++g) std::printf("%s%llu", g ? ", " : "", (unsigned long long)u[g]);
            std::printf("]");
        }
        std::printf("], \"allocation\": [");
        for (int i = 0; i < n; ++i) {
            std::printf("%s[", i ? ", " : "");
            for (int g = 0; g < s; ++g) std::printf("%s%d", g ? ", " : "", i * s + g);
            std::printf("]");
        }
        std::printf("]}\n");
    }
    return 0;
}
