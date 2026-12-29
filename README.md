# Improvement of "Smart Technology, Artificial Intelligence, Robotics, and Algorithms (STARA): Employees' perceptions of our future workplace" (Brougham and Haar)

Journal of Management & Organization 24(2), 239-257, 2018, https://doi.org/10.1017/jmo.2016.55

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that goes from the item answers of the authors' survey to the numbers of Tables 1 and 3 (scale scores, reliability, the
principal components of the four STARA items, and the four-step regressions with standardized coefficients). **It holds code and no result.**
The survey answers of the 120 employees are private, so the code has been run only on made-up files, and no result was compared with the paper.
**It has never run on the authors' data.** Everything is in `improved/`. It holds none of the authors' materials and no data.

## Where to get the original materials

- **The paper**: https://doi.org/10.1017/jmo.2016.55. No code and no data of the authors were found for it. Section 2 of the report lists the places searched.
- **The survey answers** (120 employees in New Zealand, online and paper copies): held by the authors, not published. The code needs one CSV per
  survey copy, named `survey_*.csv`, with the item columns named as in `improved/code/settings.py`.

## Running

Python 3 with numpy, pandas, scipy and statsmodels. From `improved/`:

    python3 code/make_fake.py fake120                                    # the made-up 120-row file, in two copies
    python3 code/make_fake.py fake50000 --n 50000 --seed 2 --continuous  # the large file for the recovery test (about 30 MB)
    python3 code/run_all.py fake120 out                                  # our Tables 1 and 3 on the made-up file
    python3 test/run_tests.py fake120 fake50000 out                      # checks and planted errors, under a minute

The command for a holder of the data is in `improved/README.md`.
