# Programming I – Final Project

Universitat Pompeu Fabra · Programming I (21960) · Fall 2026

## Group members

| Full name | GitHub username |
|---|---|
| Carles Aliern Fons | `carlesaliernfons` |
| Bruno Vescovo | `brunovescovo` |
| Jon Navarro | `jonnago` |
| Jan Tarrats | `jantarrats05` |

## Datasets (Inside Airbnb)

Two cities from the same quarter (release of 17 September 2026). Download both files into the `data/` folder **and save them with the file name shown** (both downloads are called `listings.csv.gz`):

| Dataset | Download link | Save as |
|---|---|---|
| Barcelona, 17 September 2026 | https://data.insideairbnb.com/spain/catalonia/barcelona/2026-09-17/data/listings.csv.gz | `data/barcelona_listings_2026-09-17.csv.gz` |
| Madrid, 17 September 2026 | https://data.insideairbnb.com/spain/comunidad-de-madrid/madrid/2026-09-17/data/listings.csv.gz | `data/madrid_listings_2026-09-17.csv.gz` |

If a file is not in `data/`, `notebooks/part2.ipynb` downloads it from these links and saves it with the right name.

## How to run

```bash
conda env create -f environment.yml
conda activate final-project
pip install -e .
python main.py
```

- `python main.py` runs the simulation (10×10 city, 180 monthly steps, fixed seed) and saves `reports/graph1.png`, `reports/graph2_v0.png` and `reports/graph2_v1.png`.
- `notebooks/part2.ipynb` reads the datasets from `data/` and saves `reports/graph3.png`.

## Part 1: Simulation

- `src/final_project/place.py`, `host.py`, `city.py`: the `Place`, `Host` and `City` classes.
- Results are reproducible: `main.py` sets `random.seed(2026)` before each run.
- **Rule change.** In the original model a buyer bids **all its funds** (`bid_price = self.profits`). We think this is unrealistic and creates a price bubble (see `graph2_v0.png`). In the modified rule a buyer pays **the asking price plus a 5% premium** (`bid_price = ask_price * 1.05`). The original line is kept in `Host.make_bids()`, and `City(..., rule="v0")` runs the original model while `rule="v1"` runs the modified one. `main.py` runs both with the same seed.

## Part 2: Data analysis

**Question:** in Barcelona and Madrid, what share of the active entire-home listings belongs to hosts with many listings, and is it different in the tourist centre and in the rest of the city?

- **Cleaning:** duplicated listings and rows without host, district or room type are removed; `price` is converted from text (`"$1,234.00"`) to a number; only active listings are kept (price above 0 and at least one available night in the next 365 days).
- **Subset:** `room_type == "Entire home/apt"`.
- **Conditioning variables:** host size (active listings per `host_id`, grouped as 1, 2–9, 10–49 and 50+) and zone (`neighbourhood_group_cleansed`: tourist centre = Ciutat Vella and Eixample in Barcelona, Centro in Madrid; the rest of the city).
- **Output:** `reports/graph3.png`, a 100% stacked bar chart per city and zone.

## Repository structure

```
data/.gitkeep
notebooks/part2.ipynb
reports/graph1.png, graph2_v0.png, graph2_v1.png, graph3.png, presentation.pdf
src/final_project/__init__.py, city.py, host.py, place.py
.gitignore  environment.yml  pyproject.toml  main.py  README.md
```
