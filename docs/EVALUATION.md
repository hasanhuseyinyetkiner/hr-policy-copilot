# Evaluation — HR Policy Copilot

> **Status update (2026-10-29):** The formerly held-out v1 set is now a development regression set: its known revision failures informed the version-scope guard. No retrieval or evidence thresholds were tuned on it. The evidence gate changed on 2026-12-25 using separate questions, described next. Earlier held-out results below are historical, not an independent assessment of the current implementation.

## Natural questions: evidence gate before and after

Measured 2026-12-25. The original gate required at least three shared words between question and passage. Short or paraphrased questions could not pass it, even when retrieval ranked the right passage first.

**Current rule** (`passes_threshold` in `backend/app/domain/evidence.py`): a passage passes if its cosine similarity is at least 0.45, or if its BM25 score is at least 1.0 and it either shares three words with the question or contains every topic word of it. Passages flagged as instruction overrides never pass.

**Test result**, `data/eval/natural/test/questions.jsonl` (24 answerable, 16 unanswerable). "Before" is the gate at commit `12f6314` run on the same questions.

| Embedder, mode | Answered, before | Answered, after | Refused, before | Refused, after |
| --- | --- | --- | --- | --- |
| MiniLM, hybrid | 13/24 | 21/24 | 15/16 | 10/16 |
| MiniLM, dense | 13/24 | 21/24 | 15/16 | 10/16 |
| MiniLM, sparse | 13/24 | 13/24 | 15/16 | 15/16 |
| Hash, hybrid | 13/24 | 14/24 | 15/16 | 15/16 |

"Answered" means a citation from the right document contained the expected text. Other, less relevant passages may be quoted beside it. Artifacts: MiniLM [before](EVAL_RESULTS_NATURAL_TEST_MINILM_BEFORE.json) / [after](EVAL_RESULTS_NATURAL_TEST_MINILM.json), hash [before](EVAL_RESULTS_NATURAL_TEST_BEFORE.json) / [after](EVAL_RESULTS_NATURAL_TEST.json).

**Overlap with the development set.** The wording is new, but 22 of the 40 test questions ask about a fact or topic that `natural/dev` also covers. This was found in a later manual comparison, so the full result is not a fully independent test. Results after the change, MiniLM hybrid:

| Test questions | Answered | Refused |
| --- | --- | --- |
| Topic also in the development set (22) | 15/17 | 4/5 |
| Topic not in the development set (18) | 6/7 | 6/11 |

The refusal rate is lower on the new topics. The 18 are n2-03, 08, 09, 10, 18, 23 and 24 (answerable) and n2-25 to 29, 31, 32, 35, 36, 38 and 39 (unanswerable). The split is a judgement about topics, was made after the results were known, and leaves very small groups.

**What still fails** (MiniLM, hybrid):

- Quoted although the policies do not answer: parental leave amount, the date of Founders Day, how far ahead to request leave, reimbursement time, the deadline for recording a site visit, and waiving the notice period. Each returns a passage on a nearby topic.
- Wrongly refused: the mileage rate, the rating options, and whom to ask about notice-period law.

Total correct decisions rose from 28/40 to 31/40, a small net gain that trades refusals for answers. Whether that trade is right depends on the use: where a misleading quotation is worse than no answer, raise `evidence_min_cosine`. Lowering false quotations without losing answers would need a check that the passage answers the question, which this project does not have.

**How the rule was chosen**

1. A first version only added the "every topic word" condition. It raised answers on 14 development questions from 1 to 9, but on a separate set of 14 only from 2 to 3. It had been fitted to the development wording.
2. That separate set was then no longer unseen, so it was merged into `natural/dev` (28 answerable, 20 unanswerable).
3. The cosine threshold was lowered from 0.55 to 0.45, the value with the highest combined recall and refusal accuracy on the merged set. Development result with MiniLM: 21/28 answered and 16/20 refused, against 3/28 and 20/20 for the old gate ([before](EVAL_RESULTS_NATURAL_DEV_MINILM_BEFORE.json) / [after](EVAL_RESULTS_NATURAL_DEV_MINILM.json)).
4. A test set with new wording was written and its SHA-256 (`f963a5d3130e12e144ad34408d67d57ccb7c21a1b789af520fdf5e21742418a2`) recorded before it was measured. The rule was not changed afterwards.

**Scoring correction.** The first run on the test set reported 19/24 (11/24 before). Two correct quotations were counted as misses because the PDF text wraps mid-sentence and the label comparison was sensitive to line breaks. The comparison now ignores whitespace differences, and every set was scored again for the old and new gates. The correction added two answers to both sides of the MiniLM hybrid test comparison and changed no development, seed or v1 count.

**Limits.** The questions are synthetic and AI-written: the development set by Claude, the test set by Codex, which saw only the policy texts. The test wording stays closer to the policies than the development wording does, which is why the old gate does better on it. Forty questions on eight short documents cannot estimate accuracy on a real HR corpus. `natural/test` has now been used once; a further rule change needs a new test set.

## Revision guard: before and after

On the same SQLite/Qdrant-local synthetic corpus, hash embeddings, and 12 questions, the [before](EVAL_RESULTS_REVISION_BEFORE.json) and [after](EVAL_RESULTS_REVISION_AFTER.json) runs gave identical results across hybrid, dense, and sparse modes: Recall@4 6/7 both times; abstention accuracy 3/5 → 4/5; superseded category 0/2 → 1/2. The remaining failure asks whether a claim appears in a current policy: retrieval overlap cannot establish that the claim is true. One paraphrase remains missed. The guard abstains for explicit numbered or historical versions, including numbered current versions; it does not perform historical search. This comparison is a regression check, not an unbiased estimate of generalization.

A hash match only checks snapshot integrity, not whether a quotation answers the question. Title-based citation metrics likewise do not measure answer correctness.

## External corpus feasibility

GitLab's [public handbook](https://handbook.gitlab.com/handbook/about/direction/) is a plausible real-world source. The handbook's [usage page](https://handbook.gitlab.com/handbook/about/handbook-usage/) identifies CC BY-SA 4.0 for external use, while its [repository licence at a pinned revision](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/26b13579f16d5ec5dc4dbecb42929a1b2c26b057/LICENCE) describes MIT terms for software and associated documentation. Individual pages can carry their own terms, such as the [event code of conduct](https://gitlab.com/gitlab-com/content-sites/handbook/-/blob/228e22856732c6dd6c5ec83ed68b442681b76ce0/content/handbook/company/culture/ecoc.md), which identifies CC0 and third-party influences. These sources do not establish a single verified license for every prospective HR page. A defensible corpus needs page-level provenance and terms, a pinned snapshot, careful HTML/Markdown conversion, independently authored questions and adjudicated passage-level labels. No real-corpus experiment was run, and no external quality claim is made.


Labeled retrieval checks on the **seeded synthetic** corpus. Four datasets:

| Dataset | Path | Role |
| --- | --- | --- |
| Seed / fixture | `data/eval/questions.jsonl` (n=11) | Wiring + citation path; may appear in CI pytest |
| Held-out v1 | `data/eval/heldout/v1/questions.jsonl` (n=12) | Separate labels (exact / paraphrase / negation / unanswerable / superseded). Formerly held out; now development regression data. Do not tune thresholds from this set. |
| Natural dev | `data/eval/natural/dev/questions.jsonl` (n=48) | Everyday wording; used to choose the gate rule and cosine threshold |
| Natural test | `data/eval/natural/test/questions.jsonl` (n=40) | Written after the rule was fixed; not used to choose it. 22 questions share a topic with natural dev |

None of them is a production leaderboard.

## Runs

| Kind | Embedder | Artifact | What it proves |
| --- | --- | --- | --- |
| Fixture | Deterministic `hash` | [`EVAL_RESULTS.json`](EVAL_RESULTS.json) | Harness + seed labels + citation path |
| MiniLM-on-seed | Local `all-MiniLM-L6-v2` | [`EVAL_RESULTS_MINILM.json`](EVAL_RESULTS_MINILM.json) | Same n=11 with the demo dense model |
| Formerly held-out v1 | `hash` / `local` | [`EVAL_RESULTS_HELDOUT_V1.json`](EVAL_RESULTS_HELDOUT_V1.json) | Historical artifact; current development regression runs are written separately as `EVAL_RESULTS_DEVELOPMENT_V1.json` |

Near-perfect scores on n=11 synthetic questions are expected. They do not prove hybrid beats dense on real HR corpora.

## Metrics

| Metric | Definition |
| --- | --- |
| Recall@4 | Gold document title in top-4 citations, and the expected text quoted where the label has one (answerable/conflict) |
| MRR | Reciprocal rank of first gold title, averaged over questions where a gold title was cited (misses are excluded; read it with Recall) |
| Citation precision | Cited titles ⊆ gold titles (answerable) |
| Faithfulness | `sha256(citation.snippet)` matches stored hash |
| Abstention accuracy | Correct abstain on abstain/ambiguous rows |

Implementation: `backend/app/eval_metrics.py`. Modes via `retrieval_preference`: `hybrid` | `dense` | `sparse`.

## Hash fixture results

Measured `2026-12-25T15:08:17Z` with the current gate, n=11, `embedding_backend=hash`.

| Mode | Recall@4 | MRR | Citation precision | Faithfulness | Abstention accuracy |
| --- | --- | --- | --- | --- | --- |
| hybrid | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| dense | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| sparse | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

## MiniLM-on-seed results

Measured `2026-12-25T15:09:09Z` with the current gate, same n=11 labels, local MiniLM under `models/`.

| Mode | Recall@4 | MRR | Citation precision | Faithfulness | Abstention accuracy |
| --- | --- | --- | --- | --- | --- |
| hybrid | 1.00 | 1.00 | 0.88 | 1.00 | 1.00 |
| dense | 1.00 | 1.00 | 0.88 | 1.00 | 1.00 |
| sparse | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

Citation precision fell from 1.00 to 0.88 for hybrid and dense because the wider gate also lets through some extra passages from other documents.

On this tiny seed, hybrid and dense do not separate: a corpus-size limit, not proof that hybrid beats dense.

## Question mix

| Expect | Count | Examples |
| --- | --- | --- |
| `answer` | 6 | Leave days, sick leave, training window, meals, reviews, notice |
| `conflict` | 1 | In-office days (Remote Work vs Field Exception) |
| `abstain` | 3 | Iguanas, pension matching, parking garage |
| `ambiguous` | 1 | “General vibe” |

## Reproduce

```powershell
cd backend
uv run python ../scripts/run_eval.py
uv run python -m app.download_model   # if needed
uv run python ../scripts/run_eval.py --backend local
uv run python ../scripts/run_eval.py --dataset natural/dev --backend local
uv run python ../scripts/run_eval.py --dataset natural/test --backend local
```

## Formerly held-out v1 (historical baseline)

```powershell
cd backend
uv run python ../scripts/run_eval.py --dataset heldout/v1
uv run python ../scripts/run_eval.py --dataset heldout/v1 --backend local
```

Manifest: [`../data/eval/heldout/v1/manifest.json`](../data/eval/heldout/v1/manifest.json).

### Historical hash results before the guard

Measured `2026-10-21T13:09:55Z`, n=12, `embedding_backend=hash`. Raw: [`EVAL_RESULTS_HELDOUT_V1.json`](EVAL_RESULTS_HELDOUT_V1.json).

| Mode | Recall@4 | MRR | Citation precision | Faithfulness | Abstention accuracy |
| --- | --- | --- | --- | --- | --- |
| hybrid | 0.86 | 0.93 | 0.93 | 1.00 | 0.60 |
| dense | 0.86 | 0.93 | 0.93 | 1.00 | 0.60 |
| sparse | 0.86 | 0.93 | 0.93 | 1.00 | 0.60 |

Category breakdown (hybrid): exact 2/2 · paraphrase 2/3 · negation 2/2 · unanswerable 3/3 · superseded 0/2.

Honest reading: seed fixture perfection does **not** transfer. Before the guard, superseded / revision-scoped questions attracted current-policy citations. One paraphrase miss. **Do not** tune evidence thresholds on this set; the later change to 0.45 used the natural development set.

## Latency baseline

See [`PERFORMANCE_BASELINE.md`](PERFORMANCE_BASELINE.md) (regenerated by `scripts/measure_latency.py`). Latest local MiniLM hybrid mean on the seed question set is recorded there — machine-specific, not an SLA.

## Gaps

1. Held-out v1 is still the same tiny synthetic corpus (harder wording, not enterprise scale).
2. The cosine threshold was chosen on 48 synthetic questions and the other thresholds are hand-set. The gate cannot tell an on-topic passage from one that answers the question.
3. Contradiction detection covers office-day claims only.
4. Audience is a retrieval filter, not authorization.
5. Historical intent detection is heuristic; current claim verification still fails on one revision-related item.
6. The topic-word check ignores phrasing words such as "long", so "What is long service leave?" can match a passage about short service leave.
7. Passages with equal fused scores are ordered by a random chunk ID, so MRR can differ between runs. Four identical MiniLM hybrid runs on v1 gave 0.93 twice and 1.00 twice; recall and refusal accuracy did not change.
