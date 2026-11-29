// L=7: unrestricted defence. L=8: ten-stone D2. L=9,10: ordinary Hex
// with a deadline of L black stones (every winning path then has <= L cells).
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using Mask = uint64_t;
constexpr Mask full = (Mask(1) << 36) - 1, top = 63, bottom = top << 30;
Mask adj[36];
std::vector<Mask> paths;
void enumerate(int i, Mask p, int L) {
  if (p & bottom) {
    paths.push_back(p);
    return;
  }
  if (std::popcount(p) == L)
    return;
  for (Mask a = adj[i] & ~(p | top); a; a &= a - 1) {
    int j = std::countr_zero(a);
    if ((adj[j] & p) == (Mask(1) << i))
      enumerate(j, p | (Mask(1) << j), L);
  }
}
bool connected(Mask b) {
  Mask reached = b & top, todo = reached;
  while (todo) {
    int i = std::countr_zero(todo);
    todo &= todo - 1;
    Mask more = adj[i] & b & ~reached;
    reached |= more;
    todo |= more;
  }
  return reached & bottom;
}
// A cached result is used only for identical boards and side (no pass moves).
struct Entry {
  Mask b = 0, w = 0, support = 0;
};
std::vector<Entry> cache(1 << 20);
int cap;
bool first_short;
// Zero means Black cannot force a win; otherwise the mask covers all future
// Black moves of one winning strategy (not merely one successful line).
Mask win(Mask b, Mask w, bool black, const std::vector<Mask> &live) {
  int used = std::popcount(b), left = cap - used;
  Mask h = (b * 0x9e3779b97f4a7c15ULL) ^ (w * 0xbf58476d1ce4e5b9ULL);
  Entry &e = cache[(h ^ (h >> 32)) & (cache.size() - 1)];
  if (e.b == b && e.w == w)
    return e.support;
  int score[36] = {}, potential = 0;
  Mask threats = 0, relevant = 0, intersection = full;
  for (Mask p : live) {
    Mask need = p & ~b;
    int d = std::popcount(need);
    if (!d)
      throw std::logic_error("completed path at nonterminal node");
    if (d > left)
      continue;
    if (d == 1)
      threats |= need;
    int weight = 1024 >> d;
    potential += weight;
    relevant |= need;
    intersection &= need;
    for (; need; need &= need - 1)
      score[std::countr_zero(need)] += weight;
  }
  // A long first connection ends D2 immediately, even with moves to spare.
  if (first_short && used >= 9 && connected(b))
    return false;
  if (!relevant || (!black && (intersection || potential < 1024)))
    return false;
  if (black && threats)
    return threats & -threats;
  if (!black && std::popcount(threats) > 1)
    return threats;
  if (black && std::popcount(intersection) > 1)
    return false;
  Mask moves = black && intersection ? intersection
               : !black && threats   ? threats
                                     : full & ~(b | w);
  std::array<int, 36> order;
  int n = 0;
  for (; moves; moves &= moves - 1)
    order[n++] = std::countr_zero(moves);
  std::sort(order.begin(), order.begin() + n,
            [&](int i, int j) { return score[i] > score[j]; });
  Mask result = 0, pending = full;
  for (int k = 0; k < n; k++) {
    Mask x = Mask(1) << order[k];
    if (!black && !(pending & x))
      continue;
    Mask v;
    if (black)
      v = win(b | x, w, false, live);
    else {
      std::vector<Mask> child;
      for (Mask p : live)
        if (!(p & x) && std::popcount(p & ~b) <= left)
          child.push_back(p);
      v = win(b, w | x, true, child);
    }
    if (black && v) {
      result = x | v;
      break;
    }
    if (!black && !v) {
      result = 0;
      break;
    }
    // The strategy against x works against any alternative outside v.
    // Union the supports of strategies used; try replies not yet covered.
    if (!black) {
      result |= v;
      pending &= v;
    }
  }
  if (!black && result && threats)
    result |= threats;
  e = {b, w, result};
  return result;
}
int main(int argc, char **argv) {
  int L = argc == 2 ? std::stoi(argv[1]) : 0;
  if (L < 7 || L > 10) {
    std::cerr << "specify 7, 8, 9 or 10\n";
    return 2;
  }
  first_short = L == 8;
  cap = L == 7 ? 18 : first_short ? 10 : L;
  if (L >= 9)
    std::cout << "ordinary 6x6 cap=" << cap << " table=2^20 threads=1\n";
  for (int i = 0; i < 36; i++)
    for (int j = 0; j < 36; j++) {
      int r = i / 6 - j / 6, c = i % 6 - j % 6;
      if (i != j && std::max({abs(r), abs(c), abs(r + c)}) == 1)
        adj[i] |= Mask(1) << j;
    }
  for (int i = 0; i < 6; i++)
    enumerate(i, Mask(1) << i, L);
  std::cout << "minimal paths <= " << L << ": " << paths.size() << std::endl;
  for (int i = 0; i < 18; i++) {
    if (L == 8 && i != 14 && i != 15)
      continue;
    bool v = win(Mask(1) << i, 0, false, paths);
    std::cout << "opening (" << i / 6 << "," << i % 6
              << "): " << (v ? "WIN" : "BLOCKED") << std::endl;
    if (L <= 8 && v != (L == 8 && i == 15))
      return 1;
    if (L >= 8 && v) {
      for (int j = 0; j < 36; ++j)
        if (j != i) {
          Mask white = Mask(1) << j;
          std::vector<Mask> live;
          for (Mask p : paths)
            if (!(p & white))
              live.push_back(p);
          bool reply_win = win(Mask(1) << i, white, true, live);
          if (L >= 9)
            std::cout << "first (" << i / 6 << "," << i % 6 << ") reply ("
                      << j / 6 << "," << j % 6 << "): " << (reply_win ? "WIN" : "BLOCKED") << '\n';
          if (!reply_win)
            return 1;
        }
      std::cout << "individual first White replies checked: 35/35" << std::endl;
    }
  }
}
