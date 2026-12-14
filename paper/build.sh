#!/bin/bash
# Rebuild figures, numbers and PDF for the named projects (default: all).
cd "$(dirname "$0")/.." || exit 1; R=$PWD
export PATH=$PATH:$HOME/Library/TinyTeX/bin/universal-darwin TEXMFHOME=$R/envs/texmf TEXMFVAR=$R/envs/texmf-var TEXMFCONFIG=$R/envs/texmf-config TEXINPUTS=$R/paper: BIBINPUTS=$R/paper: BSTINPUTS=$R/paper:
[ $# = 0 ] && set -- 1-chunking 2-embeddings 3-vector-search 4-reranking 5-evals
for p in "$@"; do PYTHONPATH=paper envs/py/bin/python projects/$p/paper/figs.py || exit 1
 (cd projects/$p/paper && rm -rf build && latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build main.tex > build.log 2>&1 && cp build/main.pdf $p.pdf && echo "$p: $(grep -c 'undefined' build/main.log) undefined, $(grep -c 'Overfull' build/main.log) overfull" || { grep -A6 '^!' build.log | head -20; tail -5 build.log; }); done
