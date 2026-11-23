# Internet use in six Southeast Asian countries

This data analysis compares internet use in **Indonesia, Malaysia, the Philippines, Singapore, Thailand, and Vietnam**. It asks how internet use changed after 2015 and how far the six countries differed in the most recent year with data for all of them.

![Trends in internet use for the six countries from 2015 to 2024](results/internet_use_trends.png)

[Download the one-page English data brief (PDF)](brief/southeast-asia-internet-use-brief.pdf)

## Findings

- The highest-to-lowest gap narrowed from **57.0 percentage points in 2015** to **30.8 points in 2024**, a reduction of **26.2 points**.
- **Thailand recorded the largest rise**, from **39.3% to 90.9%**. Indonesia was close behind, rising from **22.1% to 72.8%**.
- In **2024**, the latest common year, **Malaysia** had the highest internet-use share in this group (**98.0%**) and the **Philippines** had the lowest (**67.3%**). The 2025 values were missing for all six countries in the snapshot.

![Internet use by country in the latest common year, 2024](results/internet_use_comparison.png)

## Data and method

The [World Bank World Development Indicators series IT.NET.USER.ZS](https://data.worldbank.org/indicator/IT.NET.USER.ZS) measures individuals using the internet as a share of the population. The underlying source is the **International Telecommunication Union (ITU) World Telecommunication/ICT Indicators Database**. The World Bank indicator page lists a **CC BY 4.0** license.

The included [raw API snapshot](data/world_bank_internet_use.json) was retrieved on **2026-11-22**. Its metadata gives a source update date of **2026-11-11**. The [API request](https://api.worldbank.org/v2/country/IDN;MYS;PHL;SGP;THA;VNM/indicator/IT.NET.USER.ZS?date=2015:2026&format=json&per_page=1000) returned 66 country–year rows spanning 2015–2025. Of these, 60 have reported values. The Notebook checks indicator and country codes, duplicate records, and the 0–100 range. It preserves missing values and automatically picks the newest year with complete coverage for the comparison.

These six countries form a selected comparison group. National averages can conceal differences within countries, and changes in this series cannot establish the causes of adoption or describe connection quality and affordability. The underlying source can revise past observations.

## Reproduce

From the repository root, use an activated Python virtual environment and run:

```sh
python -m pip install -r requirements.txt
python -m notebook internet_use_analysis.ipynb
```

Restart the kernel and run all cells. The analysis reads the bundled snapshot, so reproducing the results requires no live API call. The Notebook was verified with Python 3.13, pandas 3.1, and Matplotlib 3.11.

| Output | Contents |
| --- | --- |
| [Country–year observations](results/internet_use_by_country_year.csv) | Full 2015–2025 analysis grid |
| [Coverage audit](results/coverage.csv) | Latest reported year and missing years by country |
| [Latest common year table](results/latest_common_year.csv) | Comparable 2015 and 2024 values and percentage-point changes |

## Rebuild the one-page brief

After running the notebook, install ReportLab and rebuild the PDF from the exported tables.

```sh
python -m pip install "reportlab>=4,<5"
python brief/generate_brief.py
```

## Check for new data and revisions

```sh
python check_data_revisions.py --output-dir refresh-results
```

The command checks the World Bank API against the bundled source snapshot. It identifies new, revised, and withdrawn values and automatically selects the latest year with data for all six countries. The optional output directory receives the candidate snapshot, a revision log, and an updated same-year comparison as CSV. The bundled snapshot remains the reference for the published notebook and brief. Pass `--candidate PATH` to compare a saved API response offline.

Run `python -m unittest -v test_data_revisions` to check the handling of incomplete years, revised and withdrawn values, zero values, and duplicate rows.
