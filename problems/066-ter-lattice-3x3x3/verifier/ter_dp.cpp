// Exhaustive subset Sprague-Grundy dynamic program. No game-specific values.
#include <cstdint>
#include <exception>
#include <iostream>
#include <vector>

int main() {
    try {
        unsigned n, face_count;
        if (!(std::cin >> n >> face_count) || n == 0 || n > 30 || face_count == 0)
            return 2;
        const std::uint32_t end = std::uint32_t(1) << n;
        std::vector<std::uint32_t> faces(face_count);
        for (auto &face : faces)
            if (!(std::cin >> face) || face == 0 || face >= end) return 2;
        std::string extra;
        if (std::cin >> extra) return 2;
        // A position has at most n options, hence its mex is at most n.
        std::vector<std::uint8_t> grundy(end, 0);
        for (std::uint32_t remaining = 1; remaining < end; ++remaining) {
            bool terminal = false;
            for (auto face : faces) {
                if (!(remaining & face)) {
                    terminal = true;
                    break;
                }
            }
            if (terminal) continue;
            std::uint32_t seen = 0;
            for (auto bits = remaining; bits; bits &= bits - 1) {
                const auto bit = bits & (0u - bits);
                seen |= std::uint32_t(1) << grundy[remaining ^ bit];
            }
            unsigned value = 0;
            while (seen & (std::uint32_t(1) << value)) ++value;
            grundy[remaining] = static_cast<std::uint8_t>(value);
        }
        std::cout << unsigned(grundy[end - 1]) << '\n';
        return 0;
    } catch (const std::exception &e) {
        std::cerr << "exhaustive DP failed: " << e.what() << '\n';
        return 2;
    }
}
