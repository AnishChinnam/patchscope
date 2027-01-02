# Patchscope

[![CI](https://github.com/AnishChinnam/patchscope/actions/workflows/verify.yml/badge.svg)](https://github.com/AnishChinnam/patchscope/actions/workflows/verify.yml)

## Python architecture review

```sh
python review.py HEAD~1 HEAD --architecture --graph imports.dot
# Optional with Graphviz installed
dot -Tsvg imports.dot -o imports.svg
```

The JSON report includes import cycles, transitive callers of changed and deleted files, unresolved references to deleted modules, shared dependencies and skipped files. Add `--zones zones.json` with a path map such as `{"app.py":"web","review.py":"analysis"}` to highlight cross-zone imports. Green nodes are affected callers and orange edges cross declared zones. The graph file must be new.

This uses Python ASTs and repository-root module names. Dynamic imports, external services, nested source roots and runtime access controls need separate review. A crossing is a review prompt, not proof of a missing control. High fan-in alone does not establish a single point of failure.

## Five merged fixes

[Per-file results](docs/pr-results.json) · [Labeled lines and commit IDs](docs/pr-labels.json) · [Replay script](replay_defaults.py)

Run `python replay_defaults.py` to fetch source as text. On seven files from five PRs selected for mutable-default fixes, the shared-default rule found 11/11 labeled lines before the changes and flagged none after. Line precision was 11/11 and recall was 11/11. Extra flags on changed lines in either revision count as false positives. This narrow, hand-selected sample cannot estimate general review accuracy.

### What it cannot catch

The rule misses aliases such as `cache = {}` followed by `def f(data=cache)`, and calls through a custom factory such as `def f(data=make_cache())`. It cannot infer whether a function mutates a shared object. The broader [BugsInPy replay](paired.json) recorded zero flags on both sides of Black bug 1.

**Patchscope reviews Python changes with repository-aware AST checks.** It reads Git blobs and reports findings only on added lines. For pull requests, the example workflow in `examples/review.yml` produces a read-only report; setup steps are under [Review a repository](#review-a-repository).

[Real pull request replay](docs/pr15.md) · Three shared defaults before the fix, zero after. [Raw output](docs/pr15.json)

## Run on another repository

Add these steps to a `pull_request` job with `contents: read` on an Ubuntu runner. Pin the action to a reviewed commit for production. No token or model key is required by the scanner.

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0
    persist-credentials: false
- uses: AnishChinnam/patchscope@main
  id: review
  with:
    base: ${{ github.event.pull_request.base.sha }}
    head: ${{ github.event.pull_request.head.sha }}
- uses: actions/upload-artifact@v4
  with:
    name: patchscope
    path: ${{ steps.review.outputs.report }}
```

## From finding to proposed fix

Run `python3 repair.py path/to/file.py 12` with the reported line. It proposes a unified diff for a single unannotated empty list or dictionary default and rechecks syntax and the finding. Inspect the patch before applying it. Passing explicit None now initializes an empty collection, which may change the intended API. Only the local fixture in `test_repair.py` runs behavior checks. This command never executes a target repository or posts a PR.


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

From a local Git checkout run `python /path/to/review.py origin/main HEAD`. Add `--diff-only` to keep parsing the changed files but omit the repository signature index. Only committed changes since the merge base are reviewed. For CI, copy review.py, assistant_review.py, risk.py, hunk_model.json and diagnostics.py into the target repository root and examples/review.yml into .github/workflows on its trusted base. The example produces a read-only report. It requires no installed GitHub App.

Only after manually checking the output, adding `--post PR_NUMBER` with an authenticated GitHub CLI posts up to 20 inline comments if both revisions still match. Repeating the command may duplicate comments.

## Evaluation

Run `python bench.py` to regenerate cases.json and the recorded site. For optional local priority ranking install requirements-model.txt and pass a local Qwen2.5-0.5B-Instruct safetensors directory as the positional argument to bench.py, via --model for review.py or via PATCHSCOPE_MODEL for serve.py. The model orders AST findings. Its scores are uncalibrated and do not determine detection.

| Mode | Precision | Recall | False positives |
| --- | --- | --- | --- |
| Changed files | 5/6 | 5/8 | 1/8 clean |
| Repository context | 8/9 | 8/8 | 1/8 clean |

These 16 handcrafted cases exercise the implemented rules. They do not estimate performance on real PRs. Simple imports and signatures only. Dynamic dispatch, wrappers and intentional suppression can mislead the checks. Local inference incurs no API fees. Timings include first-use model loading and exclude Git I/O. The index reads all Python blobs into memory, so use small repositories.

### Held-out patch screening

[Paired rules](paired.json) and [model scores](scores.json) use 120 available Python fixes from [BugsInPy](https://github.com/soarsmu/BugsInPy/tree/11c5f1eea954a42132cfd06bf257766a7963e0fd). Run `python real_cases.py PATH_TO_PROJECTS` then `python model_bench.py PATH_TO_PROJECTS QWEN_FOLDER`. The first stage fetches before/after files as text, filters to parseable pairs with changed lines on both sides, and skips unavailable cases. Selection depends on network availability. The second stage independently scores each first hunk without exposing labels to Qwen2.5-0.5B-Instruct.

The original AST rules flagged zero changed lines. At threshold 0.5 the model flagged 1/120 before and 0/120 after. Using before as positive and after as negative yields 1/1 proxy precision and 1/120 proxy recall. A single positive says little about precision. Scores favored the pre-fix side in 57/120 comparisons. Mean forward pass was 398 ms per excerpt, excluding tokenization. Paid API spend was zero. Unrelated edits can occur in the same file, so these proxy labels do not identify specific faulty lines.

### Local assistant and GitHub App

Add `--query "data validation" --encoder PATH_TO_MINILM` to review.py to search source chunks. With --model, --explain generates local suggestions for up to five findings. Verify them manually. JavaScript and TypeScript checks use line patterns for async forEach and NaN comparisons. They may match comments and strings.

Install requirements-app.txt and configure a GitHub App with contents and pull requests read access. Disable webhooks for polling. Install on a selected public repository. Set APP_ID, INSTALLATION_ID, APP_KEY_FILE (outside the repository), and GITHUB_REPOSITORY. Run `python app.py` periodically with a single scheduler. The worker fetches Git blobs without checking out PR code and stores reports by revision. Optional --post requires pull request write permission. Use that only after validating the rules. The example Actions workflow needs review.py and assistant_review.py in the target root.


### Additional diagnostics and triage

Run `python -m pip install -r requirements-app.txt`, then `python review.py --checks --triage BASE HEAD`. Static analysis runs Ruff in isolated mode on changed Python files. The CLI also detects literal zero divisors and shared mutable constructor defaults. The hand-written suite is a regression suite, not an estimate of general accuracy.

On the 120 development pairs, [broad linting](checks.json) flagged 5 pre-fix and 12 post-fix files. Restricting this to [correctness diagnostics](strict_checks.json) found one real undefined name in PySnooper and flagged zero fixed files. With Ruff installed, run `python evaluate_checks.py PATH_TO_PROJECTS`. This comparison informed rule selection and needs independent validation.

The optional triage model ranks code excerpts without creating findings or posting comments. A logistic regression over normalized Python token patterns learned from 378 other pairs. Identical evaluation excerpts were excluded from training. It ranked 79 of the 120 pre-fix excerpts above their post-fix counterparts. A naive shorter-excerpt baseline scored 99, so the model is experimental. Run `python learn.py PATH_TO_PROJECTS` with scikit-learn to reproduce. See [scores](hunk_scores.json).

### Register a private read-only GitHub App

Run `python install_app.py OWNER REPO` from a private machine. Select only the intended repository on GitHub. The setup utility stores its key outside the checkout under ~/.config/patchscope with owner-only permissions. Use `python app.py` to collect reports. Each scan explicitly requests a single-repository token, checks its access list and revokes it after use. Keep installation access set to Only select repositories as well. This app has no write permissions. GitHub Actions runs the same checks on pull requests even without the installation.
