# Chunking that keeps tables readable

Questions and answers over SEC annual reports, with a chunker that never separates a table's numbers from its title, unit, column headers and footnotes.

## Design

```mermaid
flowchart LR
  H[Filing as HTML] --> P[One-pass parser]
  P --> T[One text buffer plus byte spans]
  T --> S[Find header rows, unit line, footnote marks]
  S --> B[Pack rows; each piece carries title, unit, header, cited notes]
  B --> V[BM25 + dense search in the filing]
  V --> M[Model on local vLLM]
  X[Numbers the company tagged itself] --> K[Answer key: value, period, scale]
  K --> G[Grade: right, wrong scale, wrong period, wrong number, no answer]
  M --> G
```

Code: [`crates/chunker`](../../crates/chunker/src). `parse.rs` reads the filing, `chunk.rs` holds every chunker, `qa.rs` builds questions and grades answers.

## Run it

```bash
envs/py/bin/python projects/1-chunking/experiments/fetch_filings.py
```
```bash
cargo run --release -p chunker -- intact data/sec --out projects/1-chunking/results/intact.json
```
```bash
serving/serve.sh
```
```bash
projects/1-chunking/experiments/run_qa.sh
```

## What to know before using it

- It makes about 1.8 times as many chunks as a recursive splitter, so the vector index grows.
- Use the `bound+inline` method, which also writes the unit on every row. Given the right chunk, it raised fully right answers of a 4B model from 21% to 30%, where binding alone gave no clear gain. A 30B model went from 37% to 50% with binding alone and 52% with the unit on every row.
- End to end, the gain was too small to be sure of (+2.9 points, interval -1.2 to +7.3), because retrieval missed the right chunk for about two questions in three.
- It reads SEC HTML only. It does not read PDF files.

Paper: [`paper/1-chunking.pdf`](paper/1-chunking.pdf). Films: `video/out/1a-*.mp4`, `video/out/1b-*.mp4`.
