# Vector search that respects permissions

Search over one million documents that returns only what the person asking may read, without losing good results for people with little access.

## Design

```mermaid
flowchart LR
  U[User] --> D[Directory: 128-byte group set, copied once per search]
  D --> C{Count readable documents}
  C -- "fewer than sqrt(12 x ef x n)" --> S[Scan the user's own group lists]
  C -- more --> W[Walk the HNSW graph, check every node]
  S --> A[can_read: one function, deny wins]
  W --> A
  A --> R[Top 10]
```

- Vectors: 8-bit integers plus a 1-bit sketch. Graph: HNSW, M = 16. All in one Rust crate, [`crates/aclsearch`](../../crates/aclsearch/src).
- Permissions are shared by all users (about 20 bytes per document), so there is no index per user.
- A revocation applies to every search that starts after it.

## Run it

```bash
envs/py/bin/python projects/3-vector-search/experiments/prepare.py
```
```bash
cargo run --release -p aclsearch -- sweep --out projects/3-vector-search/results/sweep_1m.json
```
```bash
cargo run --release -p aclsearch -- cross --out projects/3-vector-search/results/cross.json
```
```bash
cargo run --release -p aclsearch -- stress --out projects/3-vector-search/results/stress.json
```

`cross` measures the planner's constant on your machine. Run it before trusting the 12 above on other hardware.

## What to know before using it

- Permissions in the experiments are synthetic. The vectors are real.
- Above about 5% access, FAISS with a wide beam is as good.
- The index is built once. Adding and deleting documents is not implemented.

Paper: [`paper/3-vector-search.pdf`](paper/3-vector-search.pdf). Films: `video/out/3a-*.mp4`, `video/out/3b-*.mp4`.
