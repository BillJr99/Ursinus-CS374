#!/usr/bin/env bash
# run.sh: build and run every memory example, saving each program's output
# (and each expected compile error) in out/.  Needs rustc and g++ (for example
# the rust:1 Docker image, which has both):
#   docker run --rm -v "$PWD":/work -w /work rust:1 bash run.sh
set -u
# The C locale keeps compiler messages in plain ASCII, as in expected/.  Under a
# UTF-8 locale, g++ prints curly quotes around names instead of straight ones.
export LC_ALL=C
mkdir -p out build
{ rustc --version; g++ --version | head -1; } > out/versions.txt

for src in rust/*.rs; do
    name=$(basename "$src" .rs)
    if rustc --edition 2021 -o "build/$name" "$src" 2> "out/rust-$name.compile.txt"; then
        "./build/$name" > "out/rust-$name.txt" 2>&1
        echo "rust $name: ran (exit $?)"
    else
        echo "rust $name: did not compile (see out/rust-$name.compile.txt)"
    fi
done

for src in cpp/*.cpp; do
    name=$(basename "$src" .cpp)
    flags="-std=c++20 -Wall"
    [ "$name" = use_after_free ] && flags="$flags -g -fsanitize=address"
    if g++ $flags -o "build/$name" "$src" 2> "out/cpp-$name.compile.txt"; then
        ASAN_OPTIONS=detect_leaks=0 "./build/$name" > "out/cpp-$name.txt" 2>&1
        echo "cpp $name: ran (exit $?)"
    else
        echo "cpp $name: did not compile (see out/cpp-$name.compile.txt)"
    fi
done

for src in c/*.c; do
    name=$(basename "$src" .c)
    # Both C programs carry the bug on purpose: the sanitizer report IS the output.
    if gcc -std=c11 -g -fsanitize=address -o "build/$name" "$src" 2> "out/c-$name.compile.txt"; then
        "./build/$name" > "out/c-$name.txt" 2>&1
        echo "c $name: ran (exit $?)"
    else
        echo "c $name: did not compile (see out/c-$name.compile.txt)"
    fi
done
