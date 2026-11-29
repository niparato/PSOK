// Exhaustive search over the labelings of Q for d x n bimatrix games whose best-response
// polytopes are the dual cyclic polytopes P = C_d(m)^dual and Q = C_n(m)^dual, m = d + n
// (Ickstadt, Theobald, von Stengel, "Equilibrium Numbers in Non-Square Bimatrix Games",
// arXiv 2609.24878, Sec. 5.4, Conjecture 1 and the secondary conjecture on mu).
//
// Vertices of P are the d-subsets S of [m] with Gale evenness; P's facet i has label i.
// Q's facet j has label rho(j). Vertex S of P contributes a completely labeled pair iff T = { j : rho(j) not in S } is a
// Gale evenness n-subset, i.e. a vertex of Q. The count f(rho) is invariant under rotations
// and reflections of [m] on either side, so rho(m-1) = m-1 is fixed (as in the paper).
//
// The search assigns rho(0), rho(1), ... and builds the strings T from the left for all S at
// once (bit-parallel). Gale evenness: between two 0s of T there is an even number of 1s.
// A string dies when a 0 closes an odd run of 1s after an earlier 0. Branches with fewer
// than thr live strings are cut. Every leaf with f >= thr is printed as "f rho(0..m-1)".
//
//   eqnum <d> <n> [thr]      (thr defaults to f(mu); both f(pi) and f(mu) are printed)
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <string>
#include <thread>
#include <vector>
using namespace std;
typedef unsigned long long u64;

static const int MW = 512;  // up to 32768 vertices of P
static int d, n, m, W, thr;
static vector<unsigned> GP;            // vertices of P (bitmasks over [m])
static u64 inS[32][MW];                // inS[l] = set of S (as bits over GP) with l in S
static u64 tailmask[MW];

static bool gale(unsigned s, int len) {
    bool seen0 = false; int run = 0;
    for (int j = 0; j < len; j++) {
        if (s >> j & 1) run++;
        else { if (seen0 && (run & 1)) return false; seen0 = true; run = 0; }
    }
    return true;
}

// Direct count, written independently of the search (used for pi, mu and as a check).
static int fdirect(const vector<int>& rho) {
    int c = 0;
    for (unsigned S : GP) {
        unsigned T = 0;
        for (int j = 0; j < m; j++) if (!(S >> rho[j] & 1)) T |= 1u << j;
        if (__builtin_popcount(T) == n && gale(T, m)) c++;
    }
    return c;
}

struct State { u64 alive[MW], seen0[MW], par[MW]; };

static inline int step(const State& a, State& b, int l) {
    int cnt = 0;
    for (int w = 0; w < W; w++) {
        u64 zero = inS[l][w], one = ~zero & tailmask[w];
        u64 dead = zero & a.seen0[w] & a.par[w];
        b.alive[w] = a.alive[w] & ~dead;
        b.seen0[w] = a.seen0[w] | zero;
        b.par[w] = ~a.par[w] & one;
        cnt += __builtin_popcountll(b.alive[w]);
    }
    return cnt;
}

static mutex outm;
static atomic<long long> leaves{0};
static thread_local long long myleaves = 0;

static void dfs(int j, const State& s, vector<int>& rho, unsigned used, vector<string>& out) {
    if (j == m - 1) {
        State t; int c = step(s, t, m - 1);
        myleaves++;
        if (c >= thr) {
            string line = to_string(c);
            for (int k = 0; k < m - 1; k++) line += " " + to_string(rho[k]);
            line += " " + to_string(m - 1);
            out.push_back(line);
        }
        return;
    }
    for (int l = 0; l < m - 1; l++) {
        if (used >> l & 1) continue;
        State t;
        if (step(s, t, l) < thr) continue;
        rho[j] = l;
        dfs(j + 1, t, rho, used | 1u << l, out);
    }
}

int main(int argc, char** argv) {
    if (argc < 3) { fprintf(stderr, "usage: eqnum d n [thr]\n"); return 1; }
    d = atoi(argv[1]); n = atoi(argv[2]); m = d + n;
    for (unsigned s = 0; s < (1u << m); s++)
        if (__builtin_popcount(s) == d && gale(s, m)) GP.push_back(s);
    W = (int)(GP.size() + 63) / 64;
    if (W > MW || m > 31) { fprintf(stderr, "too large\n"); return 1; }
    for (int w = 0; w < W; w++) {
        int lo = 64 * w, hi = min<int>(64 * (w + 1), (int)GP.size());
        tailmask[w] = (hi - lo == 64) ? ~0ULL : ((1ULL << (hi - lo)) - 1);
    }
    for (int l = 0; l < m; l++)
        for (size_t i = 0; i < GP.size(); i++)
            if (GP[i] >> l & 1) inS[l][i / 64] |= 1ULL << (i % 64);
    vector<int> pi(m), mu(m);
    for (int i = 0; i < m; i++) pi[i] = i ^ 1;
    for (int i = 0; i < m; i++) mu[i] = i < 4 ? 3 - i : (i % 2 == 0 ? i + 1 : i - 1);
    int fpi = fdirect(pi), fmu = fdirect(mu);
    thr = argc > 3 ? atoi(argv[3]) : fmu;
    printf("d=%d n=%d m=%d vertices(P)=%zu f(pi)=%d f(mu)=%d thr=%d\n", d, n, m, GP.size(), fpi, fmu, thr);
    fflush(stdout);

    State root;
    for (int w = 0; w < W; w++) { root.alive[w] = tailmask[w]; root.seen0[w] = 0; root.par[w] = 0; }
    vector<pair<int, int>> tasks;
    for (int a = 0; a < m - 1; a++)
        for (int b = 0; b < m - 1; b++) if (a != b) tasks.push_back({a, b});
    atomic<size_t> next{0};
    vector<string> all;
    long long checked = 0;
    unsigned nt = max(1u, thread::hardware_concurrency());
    vector<thread> pool;
    for (unsigned t = 0; t < nt; t++) pool.emplace_back([&]() {
        vector<string> out; vector<int> rho(m);
        for (size_t i; (i = next++) < tasks.size();) {
            State s1, s2;
            if (step(root, s1, tasks[i].first) < thr) continue;
            if (step(s1, s2, tasks[i].second) < thr) continue;
            rho[0] = tasks[i].first; rho[1] = tasks[i].second;
            dfs(2, s2, rho, (1u << tasks[i].first) | (1u << tasks[i].second), out);
        }
        leaves += myleaves;
        lock_guard<mutex> g(outm);
        for (auto& x : out) all.push_back(x);
    });
    for (auto& t : pool) t.join();
    // Direct recount of every reported labeling.
    int best = -1;
    for (auto& line : all) {
        vector<int> rho; int c; size_t pos = 0;
        c = stoi(line, &pos);
        const char* p = line.c_str() + pos;
        for (int k = 0; k < m; k++) rho.push_back((int)strtol(p, (char**)&p, 10));
        if (fdirect(rho) != c) { printf("MISMATCH %s\n", line.c_str()); return 2; }
        best = max(best, c);
        checked++;
    }
    for (auto& line : all) printf("%s\n", line.c_str());
    printf("leaves=%lld reported=%lld best=%d (all recounted directly)\n", (long long)leaves, checked, best);
    return 0;
}
