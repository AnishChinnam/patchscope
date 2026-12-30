# Patchscope

[Open the interactive demo](https://anishchinnam.github.io/patchscope/) · Recorded examples online, live inference locally.

Compare a Python change with and without repository context. The reviewer reads Git blobs and reports findings on added lines. It never imports the submitted Python modules.

## Local demo

With Python 3.11, run these commands in this directory.

    python -m unittest
    python serve.py

Visit http://127.0.0.1:8761/ to edit the examples. The editor treats every line as changed. Static hosting of public/ provides recorded comparisons.

## Review a repository

From a local Git checkout run `python /path/to/review.py origin/main HEAD`. Add `--diff-only` to keep parsing the changed files but omit the repository signature index. Only committed changes since the merge base are reviewed. For CI, copy review.py into the target repository root and examples/review.yml into .github/workflows on its trusted base. The example produces a read-only report. It requires no installed GitHub App.

Only after manually checking the output, adding `--post PR_NUMBER` with an authenticated GitHub CLI posts up to 20 inline comments if both revisions still match. Repeating the command may duplicate comments.

## Evaluation

Run `python bench.py` to regenerate cases.json and the recorded site. For optional local priority ranking install requirements-model.txt and pass a local Qwen2.5-0.5B-Instruct safetensors directory as the positional argument to bench.py, via --model for review.py or via PATCHSCOPE_MODEL for serve.py. The model orders AST findings. Its scores are uncalibrated and do not determine detection.

| Mode | Precision | Recall | False positives |
| --- | --- | --- | --- |
| Changed files | 3/4 | 3/8 | 1/8 clean |
| Repository context | 6/7 | 6/8 | 1/8 clean |

These 16 handcrafted cases exercise the implemented rules. They do not estimate performance on real PRs. Simple imports and signatures only. Dynamic dispatch, wrappers and intentional suppression can mislead the checks. Local inference incurs no API fees. Timings include first-use model loading and exclude Git I/O. The index reads all Python blobs into memory, so use small repositories.
