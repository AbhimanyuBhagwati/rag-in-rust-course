# Release gate for a documentation chatbot

Asks 100 test questions before each release and blocks the update if answers get worse. Built for bots whose answers change from run to run.

## Design

```mermaid
flowchart LR
  N[New version] --> A[Ask 100 questions to both versions]
  O[Old version] --> A
  A --> T{Exact shuffle test: clearly worse?}
  T -- yes --> B[Block, exit code 1, list broken questions]
  T -- no, fewer than 5 rounds --> A
  T -- no, after 5 rounds --> S[Ship]
```

Code: [`crates/evalgate`](../../crates/evalgate/src). `gate.rs` holds the statistical tests, `main.rs` the bot, the simulation and the gate.

## Run it

```bash
serving/serve.sh
```
```bash
cargo run --release -p evalgate -- gate --candidate projects/5-evals/configs/missing-10.json
```

To rebuild the question set and compare the rules:

```bash
cargo run --release -p evalgate -- make
```
```bash
cargo run --release -p evalgate -- pool
```
```bash
cargo run --release -p evalgate -- simulate
```

## What to know before using it

- "Block on any drop" stopped 36% of releases in which nothing had changed.
- A single careful pass rarely catches a 3-point drop (2%). Up to five rounds catch it 95% of the time, with about 1% false alarms.
- A good release costs all five rounds, 1,000 model calls. A large failure stops after 200.
- Shipping means that no decline was found. The gate knows only about the questions in the set.

Paper: [`paper/5-evals.pdf`](paper/5-evals.pdf). Films: `video/out/5a-*.mp4`, `video/out/5b-*.mp4`.
