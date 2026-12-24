# School microgrid study

[![Test](https://github.com/pesinsean/school-microgrid/actions/workflows/test.yml/badge.svg)](https://github.com/pesinsean/school-microgrid/actions/workflows/test.yml)

What does it cost to keep a primary school running through every power outage? This is a microgrid design for a school and emergency shelter in Eugene, Oregon, done as a team of two for a Duke microgrid course in fall 2026.

**Answer:** about $39,600 a year. A 250 kW natural gas generator with microgrid controls covers all critical load through 745 modeled outage hours, including one 343-hour outage. It adds $693,411 to the 25-year net present cost. Solar and batteries didn't lower the cost at the prices we used.

**[Open the interactive page](https://pesinsean.github.io/school-microgrid/)**

[![The school microgrid page: hourly power served during a 343-hour outage with the generator](docs/screenshot.png)](https://pesinsean.github.io/school-microgrid/)

## What's here

| File | What it does |
|---|---|
| `homer/` | Results exported from the team's HOMER Pro models: base case, grid only, six sensitivity studies, and two hourly files |
| `analysis.py` | Rebuilds every key number from those exports and writes `data.js` |
| `test_analysis.py` | Checks the rebuilt numbers against the ones the team reported |
| `index.html`, `data.js` | The interactive page. Open `index.html` in a browser |

## Run it

```bash
pip install -r requirements.txt
python analysis.py
pytest
```

The versions in `requirements.txt` are pinned and need Python 3.12 or newer.

CI also checks the JavaScript with ESLint. To do the same, run `npm ci` and then `npm run lint`.

## Assumptions and limits

- Costs are 25-year net present costs at a 4.5% nominal discount rate (3.0% real).
- The outages come from one year of county data (2024), matched to 2018 weather and load. The school's own history could differ a lot.
- The school counts as out whenever at least 0.1% of county customers are out. This is cautious.
- The model assumes the gas pipeline keeps working during storms.
- Solar panel wear isn't modeled. The utility's $12,500 solar incentive is assumed to be available.
- HOMER gives full retail credit to solar above 25 kW, which the utility doesn't. One 25 kW value is therefore a straight-line estimate, marked in `analysis.py`.
- For the discount rate and power price cases, the grid-only cost is calculated rather than run in HOMER.

## Main sources

- Outages: Oak Ridge National Laboratory, EAGLE-I 2024, https://doi.org/10.13139/OLCF/2500278
- Load: NREL ComStock (Lane County, Oregon, primary schools) and the DOE commercial reference building for primary schools
- Power prices and rules: Eugene Water & Electric Board, 2026
- Gas price: Oregon Public Utility Commission, docket UG 531
- Generator cost: NREL REopt default inputs
- Grid carbon intensity: Oregon DEQ, 2025 values (36 g CO2e/kWh)

This draws on a team course project and its HOMER Pro results. Sean Pesin and Claude built this version together.

## License

The code, tests and web page are under the MIT license. See [LICENSE](LICENSE). It doesn't cover the files in `homer/`, which are the team's modeling results, or the source data listed above.
