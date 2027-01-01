#!/bin/sh
set -eu
root=$(CDPATH='' cd -- "$(dirname "$0")/../.." && pwd -P)
test -n "${ICK:-}" && test -x "$ICK" || {
    printf 'qualified ICK host executable not available\n' >&2
    exit 2
}
compiler=$(sha256sum "$ICK")
test "${compiler%% *}" = "${QUALIFIED_ICK_SHA256:?missing qualified compiler digest}" || {
    printf 'wrong ICK executable\n' >&2
    exit 1
}
printf 'ick_sha256\t%s\n' "${compiler%% *}"
check() {
    location=$1
    expected=$2
    test -d "$root/.deps/$location/.git" || {
        printf 'unmaterialized pinned source: %s\n' "$location" >&2
        exit 1
    }
    actual=$(git -C "$root/.deps/$location" rev-parse HEAD)
    test "$actual" = "$expected" || {
        printf 'wrong source %s: expected %s observed %s\n' "$location" "$expected" "$actual" >&2
        exit 1
    }
    checkout="$root/.deps/$location"
    shift 2
    for input do
        file="$checkout/$input"
        test -f "$file" && test ! -L "$file" || exit 1
        expected_blob=$(git -C "$checkout" rev-parse --verify "$expected:$input")
        actual_blob=$(git -C "$checkout" hash-object --no-filters "$file")
        test "$actual_blob" = "$expected_blob" || {
            printf 'changed input: %s/%s\n' "$location" "$input" >&2
            exit 1
        }
        sha256sum "$file"
    done
    # Also cover headers and previously untracked files that could shadow them.
    git -C "$checkout" diff --no-ext-diff --quiet "$expected" -- || exit 1
    extras=$(git -C "$checkout" ls-files --others)
    test -z "$extras" || { printf 'extra inputs: %s\n' "$location" >&2; exit 1; }
    printf 'source_pin\t%s\t%s\n' "$location" "$actual"
}
check ib152 d6c74283fa6bc41462a5af53c022894fe66cad90 native/android/ib_arena_slice.c tests/icu_native_transport_probe.c tests/test_android_icu_arena.sh tests/test_android_icu_native_bridge.sh
check ib153 d9f18955801864cce2e8c8ac02df853772b271ac native/android/ib_reader_pfd.c native/android/ib_arena_source_owner.c tests/test_android_reader_pfd.c tests/test_android_arena_source_owner.c tests/test_android_arena_source_owner_synthetic.sh tests/test_android_arena_source_owner.sh
check icu 0da041fbe906657f4f705da45a842d96832e5ee1 native/transport.c
check appendfat 05a0cb7246c5a9f46abfbe92925812e7b607f454 lib/appendfat_arena.c tools/appendfat_arena.c
check ai-ci 634626a14834e14b776616440e0a9071708f81b7 ib-source/verify.sh ib-source/self-test.sh
check ike 93f9eb0aee9094757414df8a7929c89b6a294b0c ike.c
test -f "$root/.deps/ai-ci/ib-source/verify.sh"
printf 'verified_ick_host\t%s\n' "$ICK"
