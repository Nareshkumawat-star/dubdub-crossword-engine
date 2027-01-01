# NewsCrossword — Design & results

**Candidate: Naresh Kumawat · dubdub AI Engineer (Intern, Content Engine)**  
AI-assisted implementation; candidate review required before submission.

**Design.** A Python creator extracts grounded answers from date-verified news, builds short context clues, and uses bounded backtracking to place eight unique entries in a connected 9×9 grid. The referee owns the solution. A fixed extractive player only receives a masked grid, clues, correct crossing letters, full text in its own interest category, and headlines elsewhere. It ranks candidate guesses by local token context, crossing compatibility, and topic overlap; it stops after the specified consecutive misses (3/4/6). There is no answer-key access or memory across games. Python's standard library keeps the shipped baseline independently runnable; an optional LLM adapter is included but was not used for these measured results.

**Why this design.** Random layout generation was unsuitable because it could create stray words or invalid crossings. A deterministic grid search and the employer's checker constrain validity. Directly asking a model to invent a completed grid was avoided because structural correctness and provenance should not depend on prompt luck. A fixed player separates learning by the creator from changes in player capability. No API key or hidden service is required for the measured baseline.

**Learning.** The creator tracks correct/attempted answers by topic and recalibrates a four-level policy: easier means a higher fraction of headline terms; harder means more article-body terms. A topic rate below 62.5% lowers difficulty, above 75% raises difficulty, otherwise it stays. All five rounds run in one command with no human intervention. The resulting policy is frozen for three unseen days. Compare with a non-learning policy on the same held-out dates, seed, and player.

| Round | News date | Sports | Entertainment | Current affairs |
|---|---|---:|---:|---:|
| 1 | Dec 24 | 8 | 8 | 8 |
| 2 | Dec 25 | 6 | 5 | 6 |
| 3 | Dec 26 | 5 | 5 | 4 |
| 4 | Dec 27 | 6 | 5 | 6 |
| 5 | Dec 28 | 6 | 6 | 6 |
| Final 1 | Dec 29 | 5 | 3 | 5 |
| Final 2 | Dec 30 | 4 | 5 | 5 |
| Final 3 | Dec 31 | 4 | 4 | 6 |

**Results.** All 8 generated training/final puzzles pass the supplied checker; 9 unit tests and the independent run audit pass. The frozen initial policy's mean absolute error from 5.5 solves was 1.61 on the three held-out puzzles, versus 1.06 with learning (34.5% lower). Target-band (5–6 solves) performance improved from 1/9 to 5/9 player-puzzle pairs. Improvement is real for this experiment, but the target was not achieved for every persona. Training data and holdouts were disjoint; Dec 31 meets the prior-day requirement for Jan 1 submission.

**Limitations.** The player is an extractive ranking algorithm rather than a real human, so it overuses near-exact text and lacks human semantic/world knowledge. One attempt per clue is a simplifying assumption. Article-body cloze clues can be obscure, generic, or less enjoyable than expertly written clues; a semantic clue generator and human playtesting would improve quality. Three holdout dates are a small sample, and these results do not establish broad generalization. The public news fetcher requires free, date-confirmed article availability; full article text is cached locally, not distributed.
