"""Rewrites the course table in README.md from the finished videos. envs/tts/bin/python video/course/readme_table.py"""
import pathlib, re, subprocess
R = pathlib.Path(__file__).resolve().parents[2]; D = R / "video/out/course"
COV = {1: "tokens, attention, temperature", 2: "prefill and decode, KV cache, vLLM", 3: "vectors, cosine, how embedding models learn", 4: "BM25, rank fusion, recall, MRR, NDCG", 5: "noise, paired tests, bootstrap", 6: "parsing tables, binding context to each piece", 7: "answer keys, ablation, where the speed comes from", 8: "loss, gradient, Adam, written by hand", 9: "leakage, 8-bit and 1-bit vectors, SIMD", 10: "graph search, building, M and ef", 11: "filtering, the planner formula, testing for leaks", 12: "cross-encoders, shortcuts in data, bias probes", 13: "exact tests, early stopping, betting", 14: "cache, mmap, threads, atomics, async", 15: "estimates, two pipelines, failures, six hard questions",
16: "one HTML pass, spans instead of copies, hidden labels", 17: "header rows, years, units, footnotes, checking by outside labels", 18: "a real table packed token by token, cost of repeated context", 19: "152k facts to 43k, fair budgets, grading by code", 20: "one sentence through twelve layers, with the real numbers", 21: "a 2×2 matrix trained by hand, then the real one", 22: "bytes, bits, SIMD, rounding error, memory, mmap", 23: "inserting one node, the diversity rule, locks", 24: "bitsets, a walk for three users, the crossing formula", 25: "expected digits, clean splits, subtracting person and job", 26: "ten cards, convolution, a blocked release, betting", 27: "cache keys, seeds, batching, Little's law, schemas", 28: "every step with its time and result, then 100 times the size", 29: "bytecode, boxed numbers, SIMD, when NumPy wins", 30: "borrowing instead of copying, identical output in both", 31: "nested or flat, garbage collection, ownership", 32: "the global lock, processes, free-threaded Python, data races", 33: "a filtered walk in Python, NumPy, Numba and Rust", 34: "five silent bugs, and what Rust misses too", 35: "a Rust module for Python, Amdahl, where Rust lost"}
T = {}
for f in sorted((R / "video/course").glob("L[0-9]*.py")): m = re.search(r'Lesson\("([^"]+)", "([^"]+)"', f.read_text()); T[int(m[1][:2])] = (m[1], m[2])
def rows(a, z):
    o, tot = ["| | Lesson | Covers | Length |", "|---|---|---|---|"], 0
    for i in range(a, z + 1): s = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", D / f"{T[i][0]}.mp4"], capture_output=True, text=True).stdout)); tot += s; o.append(f"| {i} | [{T[i][1]}](video/out/course/{T[i][0]}.mp4) | {COV[i]} | {s // 60}:{s % 60:02d} |")
    return "\n".join(o), tot
A, a = rows(1, 15); B, b = rows(16, 28); C, c = rows(29, 35); h = lambda s: f"{s / 3600:.1f} hours"
new = f"""## The lessons: how everything works

35 technical lessons, about {h(a + b + c)} in total. They assume you can code, and explain every AI idea from zero. Each ends with questions to check yourself.

The [technical handbook](course/technical-handbook.pdf) has the formulas, decisions, key points of every lesson, and six experiments with tested answers.

**Part 1: ideas and decisions** ({h(a)}). What each part does, the options, and why one was chosen.

{A}

**Part 2: inside the code** ({h(b)}). Each lesson follows one real item through the actual program. Numbers were recorded from our runs; made-up examples are labelled.

{B}

**Part 3: Rust next to Python** ({h(c)}). The same programs in both languages, with the same answers and measured times. It also shows where Python wins.

{C}

By project: chunking 6, 7, 16–19 · embeddings 3, 8, 9, 20–22 · vector search 10, 11, 23, 24 · reranking 12, 25 · evals 5, 13, 26 · model server 1, 2, 27 · everything together 15, 28 · Rust or Python 14, 29–35.

To rebuild a lesson: `envs/tts/bin/python video/lib/film.py make video/course/L05.py`. All of them: `video/course/render_all.sh`. The 3D clips need Blender: `video/course/render_clips.sh`.

"""
p = R / "README.md"; s = p.read_text(); i = s.index("## The "); j = s.index("## Where Rust helps"); s = s[:i] + new + s[j:]; s = s.replace("`course/`: the interview handbook", "`course/`: the technical handbook"); p.write_text(s); print(h(a), h(b), h(c))
