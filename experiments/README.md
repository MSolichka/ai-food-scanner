# Experiments for section 2.6-2.8 of the thesis

Reproduces the measurements of criteria K1, K2, K4, K7 and the robustness analysis of the payoff matrix.
All commands are run from this `experiments/` folder (project root must be on `PYTHONPATH`, `.env` must contain `GOOGLE_API_KEY`).

| Script | What it does | Needs the Gemini API |
|---|---|---|
| `measure.py <out.json>` | 20 dishes x 3 repeats: latency (K2), tokens (K7), macros (K1) | yes |
| `measure_insights.py <out.json> data/dishes_k4.json` | advice texts for the K4 check | yes |
| `analyze.py` | K1/K2/K7 from `data/measure*.json` and USDA references | no |
| `k4.py` | share of advice meeting the prompt rules (K4) | no |
| `montecarlo.py`, `montecarlo2.py` | robustness of the payoff matrix (200 000 trials, seed 20261128) | no |

Run the model scripts with `GOOGLE_MODEL_NAME=gemini-3.1-flash-lite` (theta 1) and `gemini-3.5-flash-lite` (theta 2).

## Tests and performance (thesis chapter 4)

Gemini is replaced by a stub model, so no API calls are made. Run from the project root:

```bash
PYTHONPATH=.:experiments python experiments/test_api.py
```

```bash
PYTHONPATH=.:experiments python experiments/perf.py
```

Results are written to `data/test_results.json` and `data/perf_results.json`.

## Reference data

`data/usda_index.json` holds the 20 USDA FoodData Central (SR Legacy, 2018-04) records used as references (per 100 g).
Measured on 2026-11-26/28. Prices: Google Gemini API standard tier (see thesis, section 2.6).
