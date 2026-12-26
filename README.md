EU countries granted a record 1.18 million citizenships in 2024, up from 712,000 in 2019. Syrians received the most, 110,000, followed by Moroccans (97,000) and Albanians (48,000). This dataset gives the number of people granted citizenship each year in each European country since 1998, and the citizenship they held before, from Eurostat.

## What stands out

- **Germany granted 289,000 citizenships in 2024**, up from 200,000 in 2023; 83,000 went to Syrians. By [Germany's own count](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/06/PD26_186_125.html), which runs slightly higher, it rose again in 2025, to a record 332,500.
- **Spain and Italy were next**, with 252,000 and 217,000; in Spain many new citizens came from Morocco, Venezuela and Colombia.
- **Grants to Syrians across the EU nearly quadrupled in five years**, from 29,000 in 2019 to 110,000 in 2024.

## Data

- `data/citizenship-grants.csv`: one row per country per year: the number of people granted citizenship, and how many were previously citizens of another EU country or of a non-EU country (where available), with Eurostat's notes.
- `data/grants-by-previous-citizenship.csv`: one row per granting country, year and previous citizenship, with the number of grants (zeros left out).

Grants by previous citizenship do not always add up to the totals: some countries report only part of the breakdown, and historical groupings (such as the former Soviet Union) are left out of the detail file. The detail file keeps stateless people, unknown citizenship and Latvia's recognised non-citizens as separate rows. The EU series starts in 2008 and has no total for 2010. Rules on who can become a citizen, and how fast, differ between countries and change over time; Germany, for example, eased its rules in 2024, then in October 2025 ended the fast route after three years. The EU total counts people who became citizens of an EU country, including citizens of one EU country taking another's citizenship.

## Source and licence

Eurostat, [Acquisition of citizenship by age group, sex and former citizenship (migr_acq)](https://ec.europa.eu/eurostat/databrowser/view/migr_acq/default/table), via the Eurostat dissemination API, with names from Eurostat's citizenship code list. Eurostat data may be reused free of charge with acknowledgement of the source, under CC BY 4.0 ([copyright notice](https://ec.europa.eu/eurostat/web/main/help/copyright-notice)); this package is also CC BY 4.0. Please credit Eurostat. One exception: Eurostat's notice says data for countries outside the EU, the European Free Trade Association and the official candidates may not be reused for commercial purposes. Here that means the United Kingdom, Armenia, Belarus and Russia as granting countries.

## Upkeep

Updated annually. A GitHub Actions job checks Eurostat monthly, rebuilds the files with `python3 scripts/build.py`, runs a data check (no empty, shrunken or reshaped files) and commits to the main branch if it passes. Eurostat adds each year's figures in spring.
