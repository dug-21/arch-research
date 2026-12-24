# #1027 chore: 5 pre-existing clippy lints fail workspace -D warnings (unimatrix-server)
(created 2026-11-26T00:32:55Z)

Pre-existing clippy lints on main that make `cargo clippy --workspace --all-targets -- -D warnings` fail. Found during #1003 verification; none are in files touched by that fix.

| File:line | Lint |
|---|---|
| crates/unimatrix-server/src/infra/transcript_hold.rs:268 | clippy::question_mark |
| crates/unimatrix-server/src/main.rs:666 | clippy::unneeded_struct_pattern / redundant `stdio: _` with `..` |
| crates/unimatrix-server/src/main.rs:690 | same as above |
| crates/unimatrix-server/src/mcp/response/verbosity.rs:192 | clippy::manual_repeat_n |
| crates/unimatrix-server/src/mcp/response/verbosity.rs:208 | clippy::manual_repeat_n |

Toolchain: clippy rust-1.97.0. Refs #1003.

