# Changelog

## Unreleased

- Accept short and paraphrased questions in the evidence gate: a strong embedding match, or every topic word present, no longer needs three shared words. On 40 synthetic questions (MiniLM, hybrid), answered questions rose from 13/24 to 21/24 and correct refusals fell from 15/16 to 10/16. 22 of the 40 share a topic with the development questions.
- Keep the text of numbered rules and list items that were previously read as headings and dropped from the index.
- Keep the current policy version in place when a new upload fails, allow the same file to be uploaded again, and show the failed version as "Not used".
- Ignore PDF line wraps when the eval compares a quotation with its expected text.
- Add `natural/dev` and `natural/test` question sets and their results.
- Abstain on explicitly numbered or historical policy-version requests that current-only search cannot answer. The detector is conservative and does not cover every historical phrase.
- Document a before/after regression on the formerly held-out synthetic set, including the remaining unsupported-answer failure. Current results are written separately from the historical baseline.
- Describe the system as hybrid retrieval and extractive question answering; document the work needed to evaluate a public policy corpus.

## v0.1.0

- First public release. See the [release notes](https://github.com/hasanhuseyinyetkiner/hr-policy-copilot/releases/tag/v0.1.0).
