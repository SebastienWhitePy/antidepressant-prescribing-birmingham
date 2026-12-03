# Antidepressant prescribing and deprivation in Birmingham & Solihull

Do more deprived GP practices prescribe more antidepressants? I looked at this across the 175 GP practices in NHS Birmingham and Solihull ICB, combining 12 months of NHS prescribing data (Sept 2025 – Aug 2026) with the English Indices of Deprivation 2025.

The short answer: **not on the raw numbers, but yes once age is allowed for.** Deprived areas of Birmingham have much younger populations, and that was hiding higher prescribing.

Built for the Programming for AI & Data Science module (Year in AI and Data Science, University of Birmingham), then extended with a funnel plot and regression.

![Prescribing rate by deprivation, allowing for age](figures/fig7b_deprivation_age_adjusted.png)

## Questions

1. Does prescribing per registered patient vary with deprivation across GP practices?
2. Does the mix of drug types (SSRIs, tricyclics, SNRIs and others) differ between more and less deprived practices?
3. How did volume and cost change over the year, and which practices are genuinely unusual?

## Data

All three sources are published under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

| Dataset | Publisher | What I used |
|---|---|---|
| [English Prescribing Dataset (EPD)](https://opendata.nhsbsa.net/dataset/english-prescribing-dataset-epd-with-snomed-code) | NHS Business Services Authority | Antidepressants (BNF 4.3), Birmingham & Solihull ICB, Sept 2025 – Aug 2026. 244,729 rows |
| [Patients Registered at a GP Practice](https://digital.nhs.uk/data-and-information/publications/statistical/patients-registered-at-a-gp-practice) | NHS England | August 2026 list sizes, and July 2026 patients by practice and LSOA |
| [English Indices of Deprivation 2025](https://www.gov.uk/government/statistics/english-indices-of-deprivation-2025) | MHCLG | File 7: IMD score, rank and decile for every LSOA, plus mid-2022 population by age |

One month of the full EPD is about 17 million rows (around 6.5 GB). So I pulled only the rows I needed through the NHSBSA open data API, using a SQL filter on ICB and BNF section for each of the 12 months.

## Method

- **Cleaning and checks:** missing values, duplicates, row counts per month, and prescribers that aren't GP practices (out-of-hours hubs, hospices, the prison and others). Those prescribers were flagged rather than deleted.
- **Practice-level table:** one row per GP practice, with items per 1,000 registered patients.
- **Patient-weighted deprivation:** a practice's patients live across many LSOAs (small neighbourhoods), so each LSOA's IMD score is weighted by how many of the practice's patients live there. This is the same population-weighted approach MHCLG uses for larger areas. The same method gives each practice an age profile (% of residents aged 60+).
- **Merge checks:** the two patient-count sources agree (ratio 0.98–1.03), one practice recalculated with `np.average`, and every practice has all 12 months.
- **Drug classes** from the BNF code prefix, compared across deprivation quintiles.
- **Funnel plot** with overdispersion-adjusted control limits (Spiegelhalter, 2005), to find practices that are unusual once their size is allowed for.
- **Regression** (statsmodels OLS on the log rate) of prescribing on deprivation and age, including a squared deprivation term.

## Findings

**1. Age was hiding a deprivation effect.** On its own, deprivation has no straight-line link with prescribing (r = −0.04). But the most deprived practices serve the youngest areas: about 13% of residents are aged 60+, against 24% in the least deprived. Allowing for age, each IMD point is linked to about **1.5% more prescribing** (95% CI 0.9–2.0%), or about 22% per standard deviation. Adjusted to the same age mix, the least deprived quintile falls from about 1,060 to 780 items per 1,000 patients and the most deprived rises from about 880 to 1,190.

**2. But not all the way.** Even after allowing for age, prescribing peaks at an IMD score of about 44 and falls in the most deprived practices. Ethnicity is a likely part of the rest (Walters et al., 2008), but this data can't test it.

![Prescribing rate vs deprivation, coloured by age](figures/fig7a_deprivation_coloured_by_age.png)

**3. The type of drug changes with deprivation.** SSRIs fall from 56% to 45% of items from least to most deprived quintile. Tricyclics (mainly amitriptyline) rise from 18% to 26%, and are higher per patient too. That fits more low-dose use for chronic pain and sleep.

![Drug mix by deprivation quintile](figures/fig5_drug_mix_by_quintile.png)

**4. Only five practices are real outliers.** Practices vary far more than chance would explain (163 of 175 would be flagged by simple Poisson limits). With overdispersion-adjusted limits, four are high (Hawkesley, Eden Court, Croft and Bosworth) and one is low (Halcyon, which serves very young areas). The homeless health service has the highest rate but isn't an outlier once its small list is allowed for.

![Funnel plot](figures/fig6_funnel_plot.png)

**5. Volume was flat over the year** once working days are accounted for (r = 0.76 with working days), but cost per item rose about 6%.

## Limitations

- The age adjustment uses the age mix of residents in each practice's areas (2022), not the practice's own registered patients. It's a proxy, not a proper age-standardised rate.
- Items count prescriptions, not patients, so 28-day and 56-day prescribing habits affect the rate.
- Antidepressants aren't only prescribed for depression.
- This is an ecological, practice-level analysis. It describes practices, not individual patients.

## Next steps

- Proper indirect age standardisation using NHS England's registered patients by practice and 5-year age band.
- Census 2021 ethnicity by LSOA, weighted to practices the same way, to test the remaining drop.
- Painkiller and gabapentinoid prescribing, to test the chronic-pain explanation for tricyclics.

## Run it yourself

```
├── project_notebook.ipynb
├── get_epd_data.py        # downloads the EPD extract from the NHSBSA API
├── requirements.txt
├── LICENSE
├── figures/               # every figure, saved by the notebook
└── data/                  # not in the repo — see below
```

1. `pip install -r requirements.txt`
2. Run `python get_epd_data.py` to build `data/epd_bsol_antidepressants_2025-09_to_2026-08.csv`.
3. Download the other three files from the links above into `data/`:
   - `gp-reg-pat-prac-all_2026-08.csv`
   - `gp-reg-pat-prac-lsoa-all_2026-07.csv` (inside `gp-reg-pat-prac-lsoa-male-female-July-26.zip`)
   - `IoD2025_File7_all_ranks_scores_deciles.csv`
4. Open the notebook and run all cells.

Built with Python, pandas, NumPy, Matplotlib and statsmodels.

## Licence

Code is under the MIT licence (see `LICENSE`). The data comes from NHSBSA, NHS England and MHCLG under the Open Government Licence v3.0.

## Author

Sebastien White, Biomedical Sciences with a Year in AI and Data Science, University of Birmingham.
