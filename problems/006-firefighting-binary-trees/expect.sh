# Source with set -e. Check the producer's exit status before testing its output.
expect() {
    want=$1
    shift
    output=$("$@") || { status=$?; printf '%s\n' "$output" >&2; exit "$status"; }
    printf '%s\n' "$output"
    case "$output" in
        *"$want"*) ;;
        *) printf 'Missing expected result: %s\n' "$want" >&2; exit 1 ;;
    esac
}
