# Herd Immunity Simulation

**Charisse Lai · GOA CS II: Analyzing Data with Python · Global Capstone (SDG 3: Good Health and Well-being)**

> Investigative Question: What vaccination rate is needed to stop an outbreak in my simulation, and how does it compare with real-world herd immunity thresholds?

200 cells bounce around a box in Pygame Zero. One cell (patient zero) starts infected, and some cells start vaccinated. I run every combination of disease, vaccination rate and vaccine effectiveness 50 times. Then I find the lowest vaccination rate where the effective reproduction number (Rₑ) drops below 1, and compare it with the herd immunity threshold from the formula 1 − 1/R₀.

## Files

```
├── simulationwatch.py        watch only: draws one setting, saves nothing
├── herdimmunity.py           data collection only: runs all 4,000 trials and saves the data
├── bokehvisualisation.py     reads the data, prints the results, draws the charts
├── infected/                 data from herdimmunity.py
├── patient_zero/             data from herdimmunity.py
├── curves/                   data from herdimmunity.py
└── archived/                 older versions of the data folders, and graph0.py to graph4.py
                              (my chart code before I combined it into one file)
```

## How to run it

You need Python 3 with Pygame Zero, Bokeh and NumPy:

```
pip install pgzero bokeh numpy
```

1. **Watch one setting.** Set `DISEASE`, `VAX` and `EFFECTIVENESS` at the top of `simulationwatch.py`, then run `pgzrun simulationwatch.py`. Keep `VAX` between 0 and 95: at 100 there are no unvaccinated cells left, so the share infected divides by zero.
2. **Collect the data.** Run `python herdimmunity.py`. It prints each trial as it goes and fills the three data folders. Running it again replaces each setting's files instead of adding to them.
3. **Make the charts.** Run `python bokehvisualisation.py` from the same folder as the three data folders. It prints the 50-trial average for every setting and the threshold next to the theory value. Then it opens `herd_immunity_charts.html` with all four charts. To show different vaccination rates in the histograms and outbreak curves, change `HISTOGRAM_RATES` and `CURVE_RATES` at the top.

## The data

Each setting saves one text file in each folder, named `disease_vaxRATE_effEFFECTIVENESS.txt`. For example, `omicron_vax60_eff100.txt` is Omicron with 60% of cells vaccinated and a 100% effective vaccine.

| Folder | Each line holds | Used for |
|---|---|---|
| `infected/` | the share of unvaccinated cells infected in one trial (50 lines) | outbreak size (chart 1) and histograms (chart 3) |
| `patient_zero/` | how many cells patient zero infected in one trial (50 lines) | Rₑ (chart 2) and the threshold |
| `curves/` | `frame,healthy,infected,recovered,vaccinated` for every frame of the first trial only | outbreak curves (chart 4) |

That is 80 settings (2 diseases × 2 vaccine effectiveness levels × 20 vaccination rates from 0% to 95%), with 50 trials each, for 4,000 trials in total.

## How the simulation works

- Each cell is **healthy, infected, recovered or vaccinated**. Immunity from infection (recovered) is tracked separately from immunity from vaccination.
- When an infected cell touches a healthy cell it wasn't already touching, it infects that cell with chance **p**.
- Infected cells **recover after 400 frames** and can't be infected again.
- **Coverage** sets how many cells start vaccinated. **Effectiveness** sets the chance that each vaccinated cell is actually protected. If the vaccine fails, the cell stays healthy but still counts as vaccinated.
- A trial ends when **no infected cells are left**.

### Choosing p

In epidemiology, R₀ = c × p × d, so p = R₀ ÷ (c × d).

| Setting | Value | Where it comes from |
|---|---|---|
| R₀, original COVID-19 | 2.79 | Liu et al. (2020) |
| R₀, Omicron | 8.2 | Liu and Rocklöv (2022) |
| c, new contacts per frame | 0.0243 | measured: one cell moving for 400 frames, averaged over 400 trials |
| d, infectious period | 400 frames | chosen; it must be at least R₀ ÷ c ≈ 338 frames, or Omicron's p would be over 1 |
| p, original COVID-19 | 2.79 ÷ (0.0243 × 400) = 0.287 | calculated |
| p, Omicron | 8.2 ÷ (0.0243 × 400) = 0.844 | calculated |
| Vaccine effectiveness | 100%, plus 86% (original) and 44% (Omicron) | Pfizer against infection, Plans-Rubió (2022) |

As a check, I ran trials with nobody vaccinated where only patient zero could spread. Patient zero infected 2.73 cells on average for original COVID-19 and 8.01 for Omicron, close to the targets.

The value of c only holds for 200 cells of radius 7, moving at speed up to 2, in an 800 × 600 box. With different settings, c has to be measured again.

## Results

My threshold is the lowest vaccination rate where patient zero's average number of infections over 50 trials (Rₑ) is below 1. The theory threshold is 1 − 1/R₀ for a perfect vaccine, and (1 − 1/R₀) ÷ E for a vaccine with effectiveness E.

| Disease | Vaccine effectiveness | Simulation threshold | Theory threshold |
|---|---|---|---|
| Original COVID-19 | 100% | 65% | 64.2% |
| Original COVID-19 | 86% | 65%* | 74.6% |
| Omicron | 100% | 90% | 87.8% |
| Omicron | 44% | Rₑ never below 1 | 199.6% (impossible) |

\* Rₑ dips under 1 at 65%, goes back above 1 at 70% and 75%, and stays under 1 from 80%. With 50 trials, values near Rₑ = 1 can land on either side.

## Limitations

- Every cell mixes randomly. Real contact rates vary by age.
- Immunity never fades, but real protection against infection does.
- With only 200 cells, results depend more on chance.
- There is no incubation period.
- The vaccination rate goes up in steps of 5%, so a threshold can only be accurate to within 5 percentage points.

## References

- Bauch, C. T., & Earn, D. J. D. (2004). Vaccination and the theory of games. *PNAS, 101*(36), 13391–13394. https://doi.org/10.1073/pnas.0403823101
- Liu, Y., Gayle, A. A., Wilder-Smith, A., & Rocklöv, J. (2020). The reproductive number of COVID-19 is higher compared to SARS coronavirus. *Journal of Travel Medicine, 27*(2), taaa021. https://doi.org/10.1093/jtm/taaa021
- Liu, Y., & Rocklöv, J. (2022). The effective reproductive number of the Omicron variant of SARS-CoV-2 is several times relative to Delta. *Journal of Travel Medicine, 29*(3), taac037. https://doi.org/10.1093/jtm/taac037
- Plans-Rubió, P. (2022). Percentages of vaccination coverage required to establish herd immunity against SARS-CoV-2. *Vaccines, 10*(5), 736. https://doi.org/10.3390/vaccines10050736