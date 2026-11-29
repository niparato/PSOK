#!/bin/sh
set -eu
D=$(dirname "$0")
S="$D/../../hex/solver/target/release/hexmin"
C="$D/../../hex/check/target/release/hexcheck"
check() {
    pattern=$1
    shift
    output=$("$@")
    summary=$(printf '%s\n' "$output" | tail -n 1)
    printf '%s\n' "$summary"
    printf '%s\n' "$summary" | grep -Eq "$pattern"
}
python3 "$D/verify.py"
export LAM_STRICT=0
for n in 3 4; do
    case $n in 3) L=3; k=3; full=5 ;; 4) L=5; k=5; full=8 ;; esac
    check 'Black WINS within' "$S" "$n" lamk "$n" "$L" "$k" 4 20
    check 'Black cannot win within' "$S" "$n" lamk "$n" "$((L-1))" "$full" 4 20
    check ': [1-9][0-9]* winning first moves' "$C" "$n" "$n" "$k" 4 20 "$L"
    check ': 0 winning first moves' "$C" "$n" "$n" "$full" 4 20 "$((L-1))"
done
centre='winning first moves: \[\(2,2\)\]'
check "$centre" "$S" 5 lamk 5 6 8 8 22
check 'Black cannot win within' "$S" 5 lamk 5 6 7 8 22
# Compare pruning at the SAME horizon; k=9 is a separate experiment.
check "$centre" "$S" 5 lamk 5 6 8 8 22 nomust noab
check "$centre" "$S" 5 lamk 5 6 9 8 22 nomust noab
LAM_STRICT=1 check "$centre" "$S" 5 lamk 5 6 10 8 22
check ': 1 winning first moves out of 1 ' "$C" 5 5 8 1 26 6 2 2
