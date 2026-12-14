# How AI search works, from zero to the code

**46 videos, about five and a half hours, and a 23-page handbook.** They explain how an AI finds and uses your documents (called RAG), using five small Rust projects that really run. You should know how to code. You need to know nothing about AI.

[![A robot that looks up answers in a shelf of documents](course/poster.jpg)](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/0-lesson-five-ideas.mp4)

**New here?** Watch the [six-minute 3D lesson](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/0-lesson-five-ideas.mp4).

## Watch in this order

Go topic by topic, not by number. Each project topic starts with a short story, then explains the ideas, then opens the code, and ends with a recap. Clicking a video downloads it or plays it, depending on your browser. The spoken text is in [`subtitles/`](subtitles).

### Start here

No technical background needed.

| Video | Kind | Length |
|---|---|---|
| [Five ideas, in 3D](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/0-lesson-five-ideas.mp4) | 3D lesson | 6:13 |

### 1. The basics

Everything later uses these.

| Video | Kind | Length |
|---|---|---|
| [1. How a language model works](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/01-how-a-language-model-works.mp4) | Ideas | 7:17 |
| [2. Serving a model fast](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/02-serving-a-model-fast.mp4) | Ideas | 8:53 |
| [3. Embeddings: meaning as geometry](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/03-embeddings.mp4) | Ideas | 7:09 |
| [4. Retrieval, and how to grade it](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/04-retrieval-and-how-to-grade-it.mp4) | Ideas | 7:13 |
| [5. Is the difference real?](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/05-is-the-difference-real.mp4) | Ideas | 6:34 |

### 2. Chunking: cutting documents into pieces

Code: [table-aware-chunker](https://github.com/AbhimanyuBhagwati/table-aware-chunker)

| Video | Kind | Length |
|---|---|---|
| [1a. Tables that keep their meaning](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/1a-tables-that-keep-their-meaning.mp4) | Story | 2:56 |
| [6. Chunking 1: the design](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/06-chunking-the-design.mp4) | Ideas | 7:50 |
| [7. Chunking 2: the proof](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/07-chunking-the-proof.mp4) | Ideas | 8:15 |
| [16. Inside the parser](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/16-inside-the-parser.mp4) | Inside the code | 7:49 |
| [17. How a program reads a table](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/17-how-a-program-reads-a-table.mp4) | Inside the code | 7:03 |
| [18. Filling a chunk](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/18-filling-a-chunk.mp4) | Inside the code | 8:00 |
| [19. Questions and grades without a judge](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/19-questions-and-grades-without-a-judge.mp4) | Inside the code | 7:49 |
| [1b. How the table chunker was built](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/1b-how-the-table-chunker-was-built.mp4) | Recap | 2:44 |

### 3. Embeddings: meaning as numbers

Code: [insurance-clause-search](https://github.com/AbhimanyuBhagwati/insurance-clause-search)

| Video | Kind | Length |
|---|---|---|
| [2a. Same claim, different words](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/2a-same-claim-different-words.mp4) | Story | 3:06 |
| [8. A matrix that translates](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/08-a-matrix-that-translates.mp4) | Ideas | 8:20 |
| [9. Honest tests, small vectors](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/09-honest-tests-and-small-vectors.mp4) | Ideas | 8:22 |
| [20. Inside the encoder](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/20-inside-the-encoder.mp4) | Inside the code | 11:15 |
| [21. One training step, by hand](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/21-one-training-step-by-hand.mp4) | Inside the code | 9:32 |
| [22. Numbers in silicon](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/22-numbers-in-silicon.mp4) | Inside the code | 10:24 |
| [2b. A small matrix in Rust](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/2b-a-small-matrix-in-rust.mp4) | Recap | 3:04 |

### 4. Vector search with permissions

Code: [permission-aware-vector-search](https://github.com/AbhimanyuBhagwati/permission-aware-vector-search)

| Video | Kind | Length |
|---|---|---|
| [3a. Search with permissions](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/3a-search-with-permissions.mp4) | Story | 2:17 |
| [10. HNSW: searching a graph](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/10-hnsw-searching-a-graph.mp4) | Ideas | 8:02 |
| [11. Permissions and the planner](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/11-permissions-and-the-planner.mp4) | Ideas | 9:29 |
| [23. Building the graph](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/23-building-the-graph.mp4) | Inside the code | 8:45 |
| [24. Searching with permissions](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/24-searching-with-permissions.mp4) | Inside the code | 9:17 |
| [3b. How the search was built](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/3b-how-the-search-was-built.mp4) | Recap | 2:59 |

### 5. Reranking: putting the best result first

Code: [resume-ranker-audit](https://github.com/AbhimanyuBhagwati/resume-ranker-audit)

| Video | Kind | Length |
|---|---|---|
| [4a. Fit or familiar?](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/4a-fit-or-familiar.mp4) | Story | 2:23 |
| [12. Reranking, and a shortcut](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/12-reranking-and-a-shortcut.mp4) | Ideas | 9:15 |
| [25. The ranker's lab](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/25-the-rankers-lab.mp4) | Inside the code | 9:12 |
| [4b. Build a resume ranker, then break it](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/4b-build-a-resume-ranker-then-break-it.mp4) | Recap | 2:40 |

### 6. Evals: testing a chatbot before release

Code: [rag-release-gate](https://github.com/AbhimanyuBhagwati/rag-release-gate)

| Video | Kind | Length |
|---|---|---|
| [5a. Test the bot before release](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/5a-test-the-bot-before-release.mp4) | Story | 2:06 |
| [13. A release gate for a chatbot](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/13-a-release-gate.mp4) | Ideas | 10:08 |
| [26. The shuffle test, by hand](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/26-the-shuffle-test-by-hand.mp4) | Inside the code | 8:19 |
| [27. Asking a model 16,000 times](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/27-asking-a-model-sixteen-thousand-times.mp4) | Inside the code | 11:17 |
| [5b. Choosing a release rule](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/5b-choosing-a-release-rule.mp4) | Recap | 2:56 |

### 7. Everything together

| Video | Kind | Length |
|---|---|---|
| [28. One question, through everything](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/28-one-question-through-everything.mp4) | Inside the code | 9:48 |
| [15. The whole system, at 100 million](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/15-the-whole-system-at-100-million.mp4) | Ideas | 9:46 |

### 8. Rust and Python

Watch these in order.

Code: [rust-next-to-python](https://github.com/AbhimanyuBhagwati/rust-next-to-python)

| Video | Kind | Length |
|---|---|---|
| [14. Rust for speed and memory](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/14-rust-for-speed-and-memory.mp4) | Ideas | 9:03 |
| [29. One loop, two languages](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/29-one-loop-two-languages.mp4) | Side by side | 9:13 |
| [30. The parser, written twice](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/30-the-parser-written-twice.mp4) | Side by side | 8:06 |
| [31. A million small lists](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/31-a-million-small-lists.mp4) | Side by side | 7:41 |
| [32. Fourteen cores, one program](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/32-fourteen-cores-one-program.mp4) | Side by side | 8:29 |
| [33. The walk that NumPy can't help](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/33-the-walk-numpy-cant-help.mp4) | Side by side | 7:47 |
| [34. Mistakes that don't compile](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/34-mistakes-that-dont-compile.mp4) | Side by side | 7:43 |
| [35. Rust inside Python](https://github.com/AbhimanyuBhagwati/rag-in-rust-course/releases/download/v1.0/35-rust-inside-python.mp4) | Side by side | 7:16 |

## How to watch

1. One topic per day. That is about an hour a day at most.
2. Pause at "Check yourself" at the end of each numbered lesson, and answer aloud.
3. Read the same lesson in the [handbook](course/technical-handbook.pdf). It has the formulas, decisions and answers.
4. After topic 7, do the six labs in the handbook: predict a result, change one number in the code, and see if you were right. They use the program names of the project repositories, and the file paths of this one.

## How the videos are made

Every film is a Python script. The text is spoken by [Kokoro](https://github.com/thewh1teagle/kokoro-onnx), a small open voice model, and the pictures are timed by the sound. The numbers on screen are read from the result files. The 3D scenes come from Blender.

```bash
./setup.sh
```
```bash
envs/tts/bin/python video/lib/film.py make video/course/L30.py
```

| Folder | Contents |
|---|---|
| [`video/course`](video/course) | Lessons 1 to 35, one script each |
| [`video/films`](video/films), [`video/lesson`](video/lesson) | The ten short films and the 3D lesson |
| [`course`](course) | The handbook and the script that writes it |
| `crates`, `projects`, `bench` | A frozen copy of the code and results that the films show. For the real thing, use the repositories below |

Films with 3D scenes also need [Blender](https://www.blender.org) and `video/course/render_clips.sh`. Some lessons draw from the downloaded data of the project repositories. The fonts are those of macOS.

## The whole series

| Repository | What it is |
|---|---|
| [table-aware-chunker](https://github.com/AbhimanyuBhagwati/table-aware-chunker) | Cut documents without separating a number from its meaning |
| [insurance-clause-search](https://github.com/AbhimanyuBhagwati/insurance-clause-search) | Find the right clause from everyday words |
| [permission-aware-vector-search](https://github.com/AbhimanyuBhagwati/permission-aware-vector-search) | Search a million documents, return only what the user may read |
| [resume-ranker-audit](https://github.com/AbhimanyuBhagwati/resume-ranker-audit) | Does a ranker judge fit, or only recognize resumes? |
| [rag-release-gate](https://github.com/AbhimanyuBhagwati/rag-release-gate) | Stop chatbot updates that make answers worse |
| [rust-next-to-python](https://github.com/AbhimanyuBhagwati/rust-next-to-python) | The same programs in both languages, measured |
| [rag-in-rust-course](https://github.com/AbhimanyuBhagwati/rag-in-rust-course) | 46 videos and a handbook that explain all of it |

## About this course

Made by Abhimanyu Bhagwati with an AI coding agent (Claude Code), which wrote the code, the scripts and the films. Nothing here is peer reviewed. All timings are from one laptop, an Apple M3 Max with 36 GB.

Code: [MIT](LICENSE).
