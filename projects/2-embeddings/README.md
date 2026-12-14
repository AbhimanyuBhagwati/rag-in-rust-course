# Insurance clause search that understands everyday words

Finds the policy clause that decides a claim, even when the claim shares no wording with it.

## Design

```mermaid
flowchart LR
  P[64 public flood and crop policies] --> C[3,749 clauses, near copies grouped in families]
  C --> E[Embeddings: BERT in Rust on the Mac GPU]
  M[Claim in everyday words] --> Q[Embed]
  Q --> A["Adapter: q + Wq, one 384 x 384 matrix"]
  A --> S[Nearest clauses]
  E --> S
  L[Local model on vLLM] -. "writes training claims, two wordings each" .-> T[Train W on the CPU]
  T -.-> A
```

Code: [`crates/clause`](../../crates/clause/src). `corpus.rs` splits the policies, `adapter.rs` holds the matrix and its training, `main.rs` compares the systems.

## Run it

```bash
cargo run --release -p clause -- clauses
```
```bash
serving/serve.sh
```
```bash
cargo run --release -p clause -- claims
```
```bash
cargo run --release -p clause -- eval --model models/bge-small-en-v1.5 --rewrite
```

## What to know before using it

- Train the matrix on your own messages. The claims here were written by a language model: on new claims by the same writer the right clause was in the top five 75% of the time instead of 59%, but on messages by a different writer only 49% instead of 43%.
- The index never changes, so the matrix can be retrained and swapped at any time.
- For a large index, embed with Python. On the same GPU it processed 339 texts per second against 180 for this Rust program. Rust uses less memory (296 against 755 MB) and starts in 0.2 seconds instead of 5.6.
- It finds clauses. It does not decide claims.

Paper: [`paper/2-embeddings.pdf`](paper/2-embeddings.pdf). Films: `video/out/2a-*.mp4`, `video/out/2b-*.mp4`.
