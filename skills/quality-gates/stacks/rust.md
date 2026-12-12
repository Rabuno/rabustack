# Rust

Tools: crapper needs `cargo llvm-cov` (`cargo install cargo-llvm-cov --locked`, or the release binary from github.com/taiki-e/cargo-llvm-cov, plus `rustup component add llvm-tools-preview`): a global install, so ask the user. Without `--use-existing-coverage` crapper installs it itself and runs the whole suite.

A crate in a subfolder (`src-tauri/`) stays out of the way: pass files from the project root (`src-tauri/src/lib.rs`); crapper and mutator find the nearest `Cargo.toml`.

MSVC on Windows: when cargo needs MSVC on PATH, the project has a wrapper (FptTools: `scripts/cargo.ps1` loads vcvars64 and enters `src-tauri/`). Every cargo call below goes through it, never bare `cargo`:

```bash
CARGO="pwsh -NoProfile -File scripts/cargo.ps1"   # plain projects: CARGO=cargo
export CARGO_BUILD_JOBS=1                          # on tight RAM
```

Coverage. crapper reads `target/coverage/**/lcov.info` under the project root, so the report goes there whichever folder the crate sits in; a wrapper that changes directory needs the absolute path:

```bash
mkdir -p target/coverage/rust
$CARGO llvm-cov --lcov --output-path "$(cygpath -m "$PWD")/target/coverage/rust/lcov.info" --lib --test <it> -- <filters>
```

Related tests: `--lib` runs the inline `#[cfg(test)]` modules, `--test <name>` each integration binary that reaches the files (`tests/it/main.rs` is `it`). `<filters>` are libtest substrings of the full test path, so `dup::` selects one module's tests and a test named `classifies` does not match `classify`. Add `--ignore-run-fail` to get a report when a test fails.

Function ranges for step 3 come from crapper's own Rust parser, so the step runs under its environment:

```bash
printf '%s\n' "${FILES[@]}" | uvx --constraints "$CONSTRAINTS" --from $CRAPPER python -I <skill>/scripts/fn-ranges.py | bash <skill>/scripts/in-scope-fns.sh "$BASE"
```

Mutation `<cmd>`: `pwsh -NoProfile -File scripts/cargo.ps1 test --lib --test <it> -- <filters>` (plain projects: `cargo test ...`). Keep the wrapper path relative: workers are symlink overlays under `target/mutation-workers/`, and a wrapper that finds its crate from its own location tests the worker's mutated copy. mutator's Rust set: comparisons, arithmetic, `&&`/`||`, `!`, unary `-`, `true`/`false`, `0`/`1`. A mutant that does not compile counts as killed. It caches per file under `.metrics/mutate` without hashing the tests: delete that folder after editing a test, or the run finishes in 1 s with stale results.

test-integrity reads inline test modules (from the first `#[cfg(test)]`) and `tests/` files: a `#[test]`-style attribute (`#[tokio::test]`, `#[rstest]`, `#[test_case]`) marks a test, `#[ignore]` counts as a skip, `assert!`, `assert_eq!`, `assert_ne!` as assertions. Generated cases (`#[rstest]` `#[case]`, macro-built tests) count once.

Format and lint on committed content. `rustfmt --check` on stdin prints a diff and still exits 0, so any output is a finding; clippy reads the working tree, so run it once the work is committed:

```bash
git show HEAD:<f> | rustfmt --check --edition <edition from Cargo.toml>
$CARGO clippy --all-targets -- -D warnings
```
