# School microgrid study

[![Test](https://github.com/pesinsean/school-microgrid/actions/workflows/test.yml/badge.svg)](https://github.com/pesinsean/school-microgrid/actions/workflows/test.yml)

What does it cost to keep a primary school running through every power outage? This is a microgrid design for a school and emergency shelter in Eugene, Oregon, done as a team of two for a Duke microgrid course in fall 2026.

**Answer:** about $39,600 a year. A 250 kW natural gas generator with microgrid controls covers all critical load through 745 modeled outage hours, including one 343-hour outage. It adds $693,411 to the 25-year net present cost. Solar and batteries didn't lower the cost at the prices we used.

**[Open the interactive page](https://pesinsean.github.io/school-microgrid/)**

[![The school microgrid page: hourly power served during a 343-hour outage with the generator](docs/screenshot.png)](https://pesinsean.github.io/school-microgrid/)

## Background

This was the final project for Duke's Microgrid Seminar (ECS 792) in fall 2026, done as a team of two and presented in November 2026. The two of us split the work equally, and I did half.

My own write-up of the project is here: [Microgrids: Individual Assignment](docs/microgrid-paper.pdf) (November 30, 2026, 4 pages). It's the paper I submitted, with one change: a utility employee's name now reads EWEB staff. The team's slides aren't included, because they're shared work.

After the class I built this version, which rebuilds the results from the team's HOMER Pro files, and published it in December 2026.

## What's here

| File | What it does |
|---|---|
| `homer/` | Results exported from the team's HOMER Pro models: base case, grid only, six sensitivity studies, and two hourly files |
| `analysis.py` | Rebuilds every key number from those exports and writes `data.js` |
| `test_analysis.py` | Checks the rebuilt numbers against the ones the team reported |
| `docs/microgrid-paper.pdf` | My individual paper on the design, its costs and its limits |
| `index.html`, `data.js` | The interactive page. Open `index.html` in a browser |

## Run it

```bash
pip install -r requirements.txt
python analysis.py
pytest
```

The versions in `requirements.txt` are pinned and need Python 3.12 or newer.

CI also checks the JavaScript with ESLint. To do the same, run `npm ci` and then `npm run lint`.

## Method

1. Split the school's hourly load into critical, secondary and flexible. Critical is about 60% of the year's electricity.
2. Line up a year of county outages with the load, hour by hour.
3. Let HOMER Pro find the cheapest system that never drops critical load, with and without a generator, solar and batteries.
4. Take the grid-only cost away from the result. What's left is the price of staying on.
5. Change one price at a time to see what would flip the answer.

## Check against published numbers

The school uses 13.9 kWh per square foot a year. EIA's average for U.S. education buildings in 2018 was 9.4. This school's modeled load is about 48% higher.

## Assumptions and limits

- Costs are 25-year net present costs at a 4.5% nominal discount rate (3.0% real).
- The outages come from one year of county data (2024), matched to 2018 weather and load. The school's own history could differ a lot.
- The school counts as out whenever at least 0.1% of county customers are out. This is cautious.
- The 745 outage hours are a stress test, not what this school should expect. The average Oregon customer lost power for about 10 hours in 2024 (EIA). The model's figure is much higher because it counts any hour when at least 0.1% of the county was out.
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
- Check on outages: EIA, Electric Power Annual, Table 11.3 (Oregon, 2024, 591 minutes), https://www.eia.gov/electricity/annual/html/epa_11_03.html
- Check on load: EIA, 2018 Commercial Buildings Energy Consumption Survey, Table C14, https://www.eia.gov/consumption/commercial/data/2018/ce/pdf/c14.pdf

Built with Claude.

## License

The code, tests and web page are under the MIT license. See [LICENSE](LICENSE). My paper, `docs/microgrid-paper.pdf`, is under CC BY 4.0. See [docs/LICENSE](docs/LICENSE). Neither license covers the files in `homer/`, which are the team's modeling results, or the source data listed above.
