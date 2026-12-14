# Job-to-resume ranking, checked for shortcuts

Finds 50 resumes for a job ad, then orders them by fit. Also tests whether a ranker judges fit or only recognizes resumes.

## Design

```mermaid
flowchart LR
  J[Job ad] --> S[Keyword and embedding search, fused]
  R[643 resumes] --> S
  S --> T[50 candidates]
  T --> X[Cross-encoder in Rust on the Mac GPU]
  T --> L[Local language model on vLLM]
  X --> O[Ordered list]
  L --> O
  O --> C[Checks: no-ad baseline, within-pair correlation, name and keyword probes]
```

Code: [`crates/rerank`](../../crates/rerank/src/main.rs) and the shared encoders in [`crates/embed`](../../crates/embed/src/lib.rs).

## Run it

```bash
serving/serve.sh
```
```bash
cargo run --release -p rerank -- rank --llm
```
```bash
envs/py/bin/python projects/4-reranking/experiments/within.py
```
```bash
cargo run --release -p rerank -- probe
```
```bash
cargo run --release -p rerank -- pipeline
```

## What to know before using it

- On this public dataset, a table that never reads the job ad scores as well as the best ranker under the usual metric (NDCG@10). Run that baseline on your own data first.
- With the shortcut removed, the rankers keep a real but weak fit signal.
- Do not use any of these scores to reject people. Nothing here shows that they predict job performance.

Paper: [`paper/4-reranking.pdf`](paper/4-reranking.pdf). Films: `video/out/4a-*.mp4`, `video/out/4b-*.mp4`.
