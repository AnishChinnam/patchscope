# Patchscope

[Watch the short walkthrough](docs/walkthrough.mp4)

```mermaid
flowchart LR
    Git --> Diff --> Checks --> Ranking --> Review
```

[Open the interactive demo](https://anishchinnam.github.io/patchscope/) · Live JavaScript and TypeScript pattern checks, recorded Python examples and optional local Qwen inference.

Compare a Python change with and without repository context. The reviewer reads Git blobs and reports findings on added lines. It never imports the submitted Python modules.

## Local demo

With Python 3.11, run these commands in this directory.

    python -m unittest
    python serve.py

Visit http://127.0.0.1:8761/ to edit the examples. The editor treats every line as changed. Static hosting of public/ provides recorded Python comparisons and editable JS/TS checks. Select Suggest a fix locally to generate a proposal for the first finding with PATCHSCOPE_MODEL configured. Always verify generated edits.

## Review a repository

From a local Git checkout run `python /path/to/review.py origin/main HEAD`. Add `--diff-only` to keep parsing the changed files but omit the repository signature index. Only committed changes since the merge base are reviewed. For CI, copy review.py and assistant_review.py into the target repository root and examples/review.yml into .github/workflows on its trusted base. The example produces a read-only report. It requires no installed GitHub App.

Only after manually checking the output, adding `--post PR_NUMBER` with an authenticated GitHub CLI posts up to 20 inline comments if both revisions still match. Repeating the command may duplicate comments.

## Evaluation

Run `python bench.py` to regenerate cases.json and the recorded site. For optional local priority ranking install requirements-model.txt and pass a local Qwen2.5-0.5B-Instruct safetensors directory as the positional argument to bench.py, via --model for review.py or via PATCHSCOPE_MODEL for serve.py. The model orders AST findings. Its scores are uncalibrated and do not determine detection.

| Mode | Precision | Recall | False positives |
| --- | --- | --- | --- |
| Changed files | 3/4 | 3/8 | 1/8 clean |
| Repository context | 6/7 | 6/8 | 1/8 clean |

These 16 handcrafted cases exercise the implemented rules. They do not estimate performance on real PRs. Simple imports and signatures only. Dynamic dispatch, wrappers and intentional suppression can mislead the checks. Local inference incurs no API fees. Timings include first-use model loading and exclude Git I/O. The index reads all Python blobs into memory, so use small repositories.

### Held-out patch screening

[Paired rules](paired.json) and [model scores](scores.json) use 120 available Python fixes from [BugsInPy](https://github.com/soarsmu/BugsInPy/tree/11c5f1eea954a42132cfd06bf257766a7963e0fd). Run `python real_cases.py PATH_TO_PROJECTS` then `python model_bench.py PATH_TO_PROJECTS QWEN_FOLDER`. The first stage fetches before/after files as text, filters to parseable pairs with changed lines on both sides, and skips unavailable cases. Selection depends on network availability. The second stage independently scores each first hunk without exposing labels to Qwen2.5-0.5B-Instruct.

The AST rules flagged zero changed lines. At threshold 0.5 the model flagged 1/120 before and 0/120 after. Using before as positive and after as negative yields 1/1 proxy precision and 1/120 proxy recall. A single positive says little about precision. Scores favored the pre-fix side in 57/120 comparisons. Mean forward pass was 398 ms per excerpt, excluding tokenization. Paid API spend was zero. Unrelated edits can occur in the same file, so these proxy labels do not identify specific faulty lines.

### Local assistant and GitHub App

Add `--query "data validation" --encoder PATH_TO_MINILM` to review.py to search source chunks. With --model, --explain generates local suggestions for up to five findings. Verify them manually. JavaScript and TypeScript checks use line patterns for async forEach and NaN comparisons. They may match comments and strings.

Install requirements-app.txt and configure a GitHub App with contents and pull requests read access. Disable webhooks for polling. Install on a selected public repository. Set APP_ID, INSTALLATION_ID, APP_KEY_FILE (outside the repository), and GITHUB_REPOSITORY. Run `python app.py` periodically with a single scheduler. The worker fetches Git blobs without checking out PR code and stores reports by revision. Optional --post requires pull request write permission. Use that only after validating the rules. The example Actions workflow needs review.py and assistant_review.py in the target root.
