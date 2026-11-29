#!/bin/sh
set -eu
. "$(dirname "$0")/expect.sh"
# Lemma 1.1 certificates over all subtrees: brute force (any induced subgraph, n <= 22) against
# the subtree DP on B_3, then the DP on B_4 (m = 2) and B_5 (m = 2, 3).
B="$(dirname "$0")/target/release/ffire"
expect "with i = 3 has every |N_H(W)| >= 2" "$B" lemma bin:3 2
expect "no induced subgraph certifies ffn > 3" "$B" lemma bin:3 3
expect "80 subtrees checked, 10 certify" "$B" binlemma 3 2
expect "80 subtrees checked, 0 certify" "$B" binlemma 3 3
expect "2358 subtrees checked, 1488 certify" "$B" binlemma 4 2
expect "2358 subtrees checked, 0 certify" "$B" binlemma 4 3
expect "2600418 subtrees checked, 2574563 certify" "$B" binlemma 5 2
details=$(expect "B_5, m = 3: 2600418 subtrees checked, 4 certify ffn > 3 by Lemma 1.1" "$B" binlemma 5 3)
printf '%s\n' "$details"
printf '%s\n' "$details" | awk '
    /certificate: H =/ {total++}
    /certificate: H = .* \(40 vertices\), sizes i = \[19\]$/ {small++}
    /certificate: H = .* \(63 vertices\), sizes i = \[19, 42\]$/ {whole++}
    END {if (total != 4 || small != 3 || whole != 1) {
        print "Unexpected B_5 certificate sizes"; exit 1
    }}'
