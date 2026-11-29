#!/bin/sh
set -eu
B="$(dirname "$0")/../../hex/solver/target/release/hexmin"
scan() {
    output=$("$B" 5 rect "$@")
    summary=$(printf '%s\n' "$output" | tail -n 1)
    printf '%s\n' "$summary"
}
for w in 5 6 7 8 9 10 11 12; do
    scan "$w" 6 8 22
    case $w in
        5|6) expected='' ;;
        7|8) expected='(2,3)' ;;
        9|10) expected='(2,3) (2,4)' ;;
        11|12) expected='(2,3) (2,4) (2,5)' ;;
    esac
    # Parallel workers can report the same set in a different order.
    if [ -z "$expected" ]; then
        case "$summary" in *'Black cannot win within 6 moves | winning first moves: [] | '*) ;; *) exit 1 ;; esac
    else
        case "$summary" in *'Black WINS within 6 moves | winning first moves: ['*'] | '*) ;; *) exit 1 ;; esac
        moves=$(printf '%s\n' "$summary" | sed 's/.*moves: \[//; s/\].*//' | tr ' ' '\n' | sort | paste -sd ' ' -)
        [ "$moves" = "$expected" ]
    fi
done
scan 5 7 8 22
case "$summary" in *'Black WINS within 7 moves'*) ;; *) exit 1 ;; esac
scan 7 6 8 22 nomust noab
case "$summary" in *'winning first moves: [(2,3)] | '*) ;; *) exit 1 ;; esac
