#!/bin/sh
set -eu
. "$(dirname "$0")/expect.sh"
# Known values (arXiv 2505.11082): ffn(K_n) = n, ffn(K_ab) = min(a,b)+1, ffn(C_n) = 3 (Prop. 2),
# caterpillars 2 (Prop. 1), spiders with >= 3 legs of length 2 are 3 (Lemma 15),
# ffn(B_2) = 2, ffn(B_3) = ffn(B_4) = 3 (Theorem 1).
B="$(dirname "$0")/target/release/ffire"
expect ": 3 firefighters cannot win |" "$B" brute complete:4 3
expect ": 4 firefighters WIN in 1 rounds |" "$B" brute complete:4 4
expect ": 2 firefighters cannot win |" "$B" brute kab:2:3 2
expect ": 3 firefighters WIN in 3 rounds |" "$B" brute kab:2:3 3
expect ": 2 firefighters cannot win |" "$B" brute cycle:7 2
expect ": 3 firefighters WIN in 5 rounds |" "$B" brute cycle:7 3
expect ": 1 firefighters cannot win |" "$B" brute path:8 1
expect ": 2 firefighters WIN in 7 rounds |" "$B" brute path:8 2
expect ": 2 firefighters cannot win |" "$B" brute spider:2,2,2 2
expect ": 3 firefighters WIN in 3 rounds |" "$B" brute spider:2,2,2 3
expect ": 2 firefighters cannot win |" "$B" brute spider:2,2,2,2 2
expect ": 3 firefighters WIN in 4 rounds |" "$B" brute spider:2,2,2,2 3
expect ": 1 firefighters cannot win |" "$B" brute bin:2 1
expect ": 2 firefighters WIN in 6 rounds |" "$B" brute bin:2 2
expect ": 2 firefighters cannot win |" "$B" brute bin:3 2
expect ": 3 firefighters WIN in 9 rounds |" "$B" brute bin:3 3
expect ": 1 firefighters WIN in 1 rounds |" "$B" bin 0 1
expect ": 1 firefighters cannot win |" "$B" bin 2 1
expect ": 2 firefighters WIN in 6 rounds |" "$B" bin 2 2
expect ": 2 firefighters cannot win |" "$B" bin 3 2
expect ": 3 firefighters WIN in 9 rounds |" "$B" bin 3 3
expect ": 2 firefighters cannot win |" "$B" bin 4 2
expect ": 3 firefighters WIN in 23 rounds |" "$B" bin 4 3
expect "B_5 (63 vertices): 3 firefighters cannot win |" "$B" bin 5 3
expect "with i = 3 has every |N_H(W)| >= 2" "$B" lemma bin:3 2
expect "with i = 3 has every |N_H(W)| >= 2" "$B" lemma spider:2,2,2 2
