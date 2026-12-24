# #1028 fix: stdio server aborts (double panic) on shutdown when stderr pipe is closed
(created 2026-11-26T01:18:04Z)

`unimatrix serve --stdio` aborts (SIGABRT, double panic) instead of shutting down cleanly when its client dies with the stderr pipe closed. Found during #1003 verification; reproduces on main. Full diagnosis: https://github.com/dug-21/unimatrix/issues/1003#issuecomment-7179125716

**Mechanism:** client dies → stdin EOF → `graceful_shutdown` (`infra/shutdown.rs`) logs via the tracing stderr writer (`main.rs:825,834`) → write fails (EPIPE) → tracing-subscriber falls back to `eprintln!`, which panics → panic hook (`main.rs:543-556`) calls `eprintln!`, panics inside the hook → std aborts. Backtrace: `abort` ← panic hook ← `tracing_subscriber::fmt::Layer::on_event` ← `graceful_shutdown` ← `tokio_main_stdio` ← `main`.

**Impact (inferred, not traced):** shutdown persistence (vector dump, adaptation save, compact) skipped.

**Repro:** start `serve --stdio`, close the stderr read end, then close stdin → exit -6 (SIGABRT). With stderr open → exit 0. Observed in infra-001 when a `timeout N pytest` wrapper killed pytest mid-test (core.PID dumps in product/test/infra-001/).

**Suggested fix:** panic hook uses non-panicking `writeln!` (ignore errors); tracing uses a stderr writer that swallows write errors.

**Missing test:** infra-001 case that closes stderr then stdin; assert exit 0 and vector dump exists.

Refs #1003. Unimatrix lesson #5895.

