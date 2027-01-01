# NewsCrossword

NewsCrossword builds 9×9 puzzles from news articles. Three simulated players
try each training puzzle, and their scores guide how the engine chooses clues
for the next round.

## Play the sample puzzle

From the repository root, run these commands with Python 3.10 or later.
The sample works offline and needs no API key.

```sh
cd NewsCrossword
python demo.py starter/sample_puzzle.json
```

Type `hint 1D` to see where the first word starts. Enter a clue ID followed
by your guess. Correct answers reveal letters in the crossing words.
Type `quit` to exit.

## Run the tests

From the `NewsCrossword` directory, run `python -m unittest discover -s tests -v`.

The [project guide](NewsCrossword/README.md) covers news collection, training,
and generating final puzzles. See [design and results](NewsCrossword/DESIGN_AND_RESULTS.md)
for the measured scores and limitations.
