# NewsCrossword: a creator that learns from player behavior

AI-assisted implementation for the dubdub AI Engineer (Content Engine) assignment.
The primary reproducible run uses a transparent, model-free **extractive language
agent** (lexical context, pattern constraints and a feedback-driven policy). There
is also an optional OpenAI-compatible LLM adapter; don't label baseline results
as LLM results. The initial implementation and testing used ChatGPT assistance;
the candidate should review and run it personally before submission.

## Requirements and behavior

- Python 3.10+; standard library only for the baseline.
- Exactly 9×9, eight unique crossword entries, one connected component, correct
  crossword numbering and intersections. Backtracking rejects unintended adjacent
  words, mismatched letters and duplicate sources/answers. It fails explicitly
  instead of outputting an invalid grid.
- The source archive fetcher uses public free articles and checks the article's
  actual datePublished metadata. It stores full text locally in ignored `news/`.
  Committed source manifests contain only title, publication date, topic, URL.
  Full article contents are **not** bundled with the repository or ZIP.
- Creator extracts grounded candidate terms and concise context-based clues from
  the day's articles. It chooses a balanced mix of headline and article-body words
  based on a learned difficulty policy; each puzzle uses at most one word per
  article. The baseline clues are mostly news cloze snippets, not sophisticated
  cryptic clues.
- Independent player receives masked grid, clues, title-only context outside its
  own topic, full article text inside its own topic, and only correctly revealed
  crossing letters. The referee holds the solution, scores guesses, and enforces
  consecutive-miss caps (3/4/6). No memory across puzzles. Each entry attempted once.
- Learning is deterministic and automatic: adjust topic difficulty by the actual
  attempted-answer accuracy, moving the fraction of headline-level terms up/down.
  Log every change and score. Target per persona: 5 or 6 solves (5.5 midpoint).
- Five chronologically distinct training days. Frozen policy used on three unseen
  dates, including the day before submission. Compare with a frozen initial
  policy on the **same** holdout days and random seed, rather than claiming
  differences between unrelated days are causal.
- Every generated puzzle passes the supplied, unmodified `starter/check_puzzle.py`
  or the runner stops. The supplied sample uses fictional news and is never
  used as final output.

## Quick start

```bash
python -m unittest discover -s tests -v
python starter/check_puzzle.py starter/sample_puzzle.json
python fetch_news.py 2026-12-24 2026-12-25 2026-12-26 2026-12-27 2026-12-28
python engine.py --train news/2026-12-{24,25,26,27,28}.json --output output
```

On Windows PowerShell provide the five paths individually or use WSL/bash.
Fetching can take several minutes; the archive may be unavailable or individual
articles may become inaccessible. The program fails without enough verified news.

For a January 1, 2027 IST submission, the final unseen dates are December 29,
30, and 31 (the day before submission). Use the exact planned submission date:
```bash
python fetch_news.py 2026-12-29 2026-12-30 2026-12-31
python engine.py --final-only --final news/2026-12-29.json news/2026-12-30.json news/2026-12-31.json --submission-date 2027-01-01 --output output
python starter/check_puzzle.py output/final-1.json output/final-2.json output/final-3.json
```
If submitting January 2 or January 3 instead, replace the last final date with
January 1 or January 2 respectively, and set the matching submission date.
Do not fetch tomorrow’s news before it exists. The runner verifies this date rule.

Both steps may be combined in **one command** with `--train ... --final ...`
when all eight datasets are available. The training phase is always run by one
command with no manual prompt or code edits between rounds.

## Optional LLM backend

Set `CROSSWORD_API_BASE` (an OpenAI-compatible base URL, including /v1 where
required), `CROSSWORD_MODEL`, and `CROSSWORD_API_KEY` securely in environment.
Run the same commands with `--mode llm`. The model is fixed for both agents and
all rounds; the creator's policy changes only clue difficulty settings.
Model calls may cost money and share public news context with your configured
provider. No API credentials are supplied or stored. Use the same exact model,
mode and seed for the final-only run. The LLM integration has not been tested
against a live service without a user-authorized API key; baseline is runnable
without one. Malformed model responses fail explicitly or are treated as misses
as appropriate. No fallback silently inserts staged answers.

## Expected artifacts

`output/training/round-1.json` through `round-5.json`, `output/improvement_log.json`,
`output/learned_policy.json`, run configuration, three final JSONs, and a separate
frozen-policy comparison. Preserve raw results (including non-improvement).
The comparison is a diagnostic and does not replace the required three final
puzzles. After final evaluation, explain actual choices, results, failures, and
limitations in your own words. The referee never manufactures score data.

## Human walkthrough

1. Read `fetch_news.py` (date-verified provenance and local-only news).
2. Read `layout` and `legal` in `engine.py` (connected grid search).
3. Read `player_view`, `baseline_guess` and `play` (information separation,
   valid guesses, misses, crossings).
4. Read `adapt` (actual feedback to difficulty policy).
5. Run unit tests, review all three final puzzles manually against original
   sources, and check the logs. Explain why a real person might solve differently:
   the extractive player uses stored news text, cannot infer cultural knowledge
   like a human, guesses once per clue, and has deterministic ranking.

## Play the puzzle interactively

```bash
python demo.py output/final-1.json
```

The number in a clue ID marks its starting square. `A` means Across (left to
right) and `D` means Down (top to bottom). Each `_` is a missing letter and
`#` marks a blocked square. Enter a clue ID followed by your guess, such as
`1D WORD`. Correct guesses reveal shared letters in the grid and clue list.
Type `hint 1D` to see the topic, starting position, direction and known letters
for that clue. Use `hint` for the first unsolved clue or `quit` to exit.
The interactive human demo does not
affect the automated players or their evaluation. Run the independent audit:
```bash
python verify_run.py --submission-date 2027-01-01
```
