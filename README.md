# LoL Win Predictor

How much of a League of Legends ranked match is already decided after 10 minutes? This project predicts the winning side from early-game data (Riot Games API: MATCH-V5 + match timeline) and, more importantly, evaluates honestly how much those features really tell.

## Key finding

After minute 10, almost all the signal is in the **overall economic lead**. A logistic regression on gold difference alone is as good as models using all features, and a tuned-down XGBoost does not beat it. The extra features (XP, level, CS, kills) are strongly correlated with gold (up to r = 0.91), so they mostly repeat the same information.

## Approach

- **Target:** whether the blue side wins.
- **Granularity:** one row per match, so the same match never lands in both train and test.
- **Features** (blue minus red, at 10:00): gold, XP, level and CS difference, kills difference, first blood (+1 blue / -1 red).
- **Data:** 1585 ranked solo/duo matches collected by a snowball crawl (every match adds its participants to the crawl queue). Matches shorter than 15 minutes (remakes) and timelines with fewer than 11 frames are dropped.
- **Validation:** time-ordered split (older matches for training, newer for testing) and 5-fold `TimeSeriesSplit`, so the model never sees the future. No random shuffling.

## Results

Cross-validated ROC-AUC (mean ± std over 5 time-ordered folds):

| Model | ROC-AUC |
|---|---|
| Logistic regression, gold difference only | 0.726 ± 0.016 |
| Logistic regression, all 6 features | 0.715 ± 0.012 |
| XGBoost, all 6 features (untuned) | 0.694 ± 0.026 |

On the single time-ordered hold-out (317 newest matches) the "always blue" baseline scores 49.8% accuracy, while logistic regression on gold difference reaches 69.4% accuracy (ROC-AUC 0.744).

How to read this:

- The first two rows are statistically indistinguishable (the difference is within one standard deviation).
- XGBoost looks worse, but it was not tuned and the folds are small; treat it as a tendency, not a proven result.
- An AUC around 0.72 means a match is far from decided after 10 minutes.

## Project structure

```
lol-win-predictor/
├── .github/workflows/ci.yml   # runs pytest on every push
├── src/
│   ├── riot_client.py         # Riot API client with rate-limit handling
│   └── features.py            # feature extraction from match + timeline
├── tests/
│   └── test_features.py       # pytest tests for the feature code
├── collect.py                 # snowball crawl -> data/raw/*.json
├── build_dataset.py           # data/raw -> data/features.csv
├── analyze.py                 # time-based split, baselines, models, CV
├── requirements.txt
└── README.md
```

## Getting started

1. Clone the repo and create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Create a `.env` file with your Riot API key from the [Riot Developer Portal](https://developer.riotgames.com/):
   ```
   RIOT_API_KEY=your-key-here
   ```
3. Set your Riot ID in `collect.py` (the starting point of the crawl) and run the pipeline from the repo root:
   ```bash
   python collect.py          # downloads matches + timelines into data/raw/
   python build_dataset.py    # builds data/features.csv
   python analyze.py          # trains and evaluates the models
   ```
4. Run the tests:
   ```bash
   python -m pytest
   ```

`collect.py` is resumable: matches already in `data/raw/` are skipped, so it can be stopped and restarted (useful because the development key expires every 24 hours).

## Tests

The feature extraction is covered by pytest tests built on small synthetic matches and timelines (so they run without any downloaded data). They check the gold difference, the win label, the kill count and, importantly, that events after the 10:00 cut-off are ignored, which protects the model from using information from the future.

## Known limitations

- The crawl starts from a single account, so the data comes from a similar rank range as that player's games. Results should not be generalized to all ranks.
- Game patches change balance, and most matches come from the most recent patch.
- The development API key expires every 24 hours and has a low rate limit, so collecting data takes several sessions.
- Features are limited to the state at minute 10; there is no information about champion picks or player skill.
- Raw data (including other players' identifiers) is not committed to the repository.

## Ideas not implemented

- Trend features (for example gold lead at minute 10 minus the lead at minute 5), the most likely way to add information that is not a copy of gold.
- Hyperparameter tuning and a small neural network for comparison.
- A serving endpoint for predictions.

## Disclaimer

This project is not endorsed by Riot Games and does not reflect the views of Riot Games or anyone officially involved in producing or managing League of Legends.

## License

MIT
