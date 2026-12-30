# Improvement report: STARA awareness and employee outcomes in New Zealand

| | |
|---|---|
| Study | Smart Technology, Artificial Intelligence, Robotics, and Algorithms (STARA): Employees' perceptions of our future workplace |
| Authors | David Brougham and Jarrod Haar, 2018 (online 2017) |
| Version used | Journal of Management & Organization 24(2), 239-257, https://doi.org/10.1017/jmo.2016.55 |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: code of the census project written from the paper, tested on made-up answer files; mark "our code, never run on the authors' data" |
| Date | 29 December 2026 |
| Done by | Claude Opus, under the census project's improvement protocol |
| Cost | 4.02 dollars at API list prices: 1.85 for the searches, the code and its checks and 2.17 for the second check and this repository |

## 1. Summary
The authors published no code and no data, and the survey answers of their 120 employees are private. This repository adds code, written from the paper, that goes from the item answers of such a survey to every number of Tables 1 to 3: scale scores, reliability, the factor analysis of the STARA items, and the four-step regressions with standardized coefficients. It was tested only on made-up answer files, so it shows how the published numbers can be computed, not that they are right.

## 2. What the authors published
The article only. Searched on 29 December 2026: the journal's article page (no supplementary material, no correction or related item); Crossref (no linked dataset); DataCite (no candidate); GitHub repositories and code (nothing by the authors); OpenAlex (no dataset by the authors); openICPSR (server error); the authors' university profile pages at the addresses tried (not found). OSF and Harvard Dataverse could not be searched from the census project's network. The census score of 23 December 2026 found nothing either.

## 3. What was improved
The code stacks the online and paper copies of the survey (p. 245), reverse-codes negatively worded items, builds each scale as the mean of its items, and computes Cronbach's alpha for every scale. For the four STARA items it computes the principal components result of Table 1: first eigenvalue, share of variance, loadings and corrected item-total correlations.

It then runs, for each of the five outcomes, the hierarchical regression of p. 246: Step 1 the controls, Step 2 STARA awareness, Step 3 age, Step 4 the product of z-scored STARA and z-scored age (p. 247). It reports the standardized coefficients, the R2 change of each step with its F test, total and adjusted R2, the F statistic and the sample size, in the layout of Table 3. Every open choice is a named setting in one file.

A generator writes made-up answer files shaped like the survey: two copies, 120 rows, items on 1 to 5, scattered blanks, one block skipped by a few respondents, education codes outside the four printed ones. Its planted effects are free choices of the census project, not numbers from the paper.

## 4. How it was checked
- Every coefficient shown in our Table 3 equals an independent computation (a separate reading of the files and a standard regression package on z-scored data) to within 1e-10, for all five outcomes and all steps. Passed.
- The regression sample size equals an independent count after stacking and listwise deletion. Passed.
- Alpha and the first eigenvalue equal a second formula. Passed.
- On a made-up file of 50,000 rows with little noise, the coefficients come back within 0.03 of the planted values, for the full model and for STARA in Step 2. Passed after one fix of the generator: the first run failed for turnover intentions (gap 0.035) because the generator clipped many item values at 1 and 5. The fix touched the generator only; the tolerance was not changed.
- Five planted errors were each caught by at least one check: no reverse coding; only the online copy read; STARA taken from the Step 4 model; unstandardized coefficients; the wrong three commitment items reversed (4 to 6 in place of 3 to 5).
- After reverse coding, every item correlates positively with the rest of its scale (lowest corrected item-total correlation 0.57). Passed.
- On a copy of the 120-row file with blanks put into age, gender and tenure, the regression sample size equals an independent count (96, and 94 for depression). Passed.
- A run from a clean copy gave identical files and outputs.
- Diagnostic only, not a match test: from the correlations printed in Table 2, with the four controls that Table 2 prints (gender and ethnicity are not in it), the standardized coefficient of STARA is -0.255 on organisational commitment and 0.240 on depression. Table 3 prints -0.21 and 0.25 with all six controls. The gap may come from the two missing controls.
- A second check by a new agent, on 29 December 2026. Its own code, written from the paper before it opened ours, gave the same Step 2 coefficients of STARA on the made-up 120-row file (organisational commitment -0.477, depression 0.179, with 109 and 106 rows). It planted five errors. Three were caught. Two were not: reversing commitment items 4 to 6 in place of 3 to 5 (which moves the commitment coefficient on the made-up file from -0.477 to -0.322), and a sample rule that ignores blanks in age (the made-up file had none). Two checks were added, the item-total check and the sample-size check with blanks in age, gender and tenure, and the first error was added to the planted list. Before: 28 checks and 4 planted errors; after: 34 checks and 5 planted errors, all passed and all caught. No output of the code changed.
- Diagnostic only: the total R2, adjusted R2 and F statistic printed in Table 3 fit the six controls with about 94 to 99 respondents, and five controls with about 83 to 88. The regressions therefore ran on fewer than the 120 respondents of Table 2, which fits listwise deletion. These printed values cannot tell five controls from six.

## 5. What it does not do
It has never run on the authors' data, so it does not reproduce -0.21 or 0.25. It does not code the open-ended answers (Table 4) or run the analysis of variance across age groups. It does not draw Figures 1 and 2. It holds none of the authors' item wording.

## 6. Choices the paper does not state
- Controls: Table 3 shows six (with ethnicity); the Analysis paragraph names five. Default six.
- Reverse-coded items: not named. Default: the three negatively worded items of the commitment scale's source (Meyer, Allen and Smith, 1993). The order of the items in the authors' own file is not known: a user of the code names the negatively worded items in the settings.
- Which model each row of Table 3 comes from: default the model of the step where the variable enters; other: the Step 4 model.
- Blanks inside a scale: default the mean of the answered items; other: complete items only.
- Blanks across the model: listwise deletion over all Step 4 variables, one sample for all steps.
- Education outside the four codes (the printed shares sum to 92.5 percent): default blank.
The full list, with pages, is in `out/choices.tsv`; the settings are in `code/settings.py`.

## 7. How to get the data
The survey answers belong to the authors and are not public. A reader with the authors' file needs one CSV per survey copy, named `survey_*.csv`, with the item columns named as in `code/settings.py`. The repository holds no data; the made-up files are written by the generator.

## 8. How to run it
Python 3.11 with numpy 1.26, pandas 2.2, scipy 1.13 and statsmodels 0.14. From the folder `improved/`:
- `python3 code/make_fake.py fake120` and `python3 code/make_fake.py fake50000 --n 50000 --seed 2 --continuous` (the made-up files; the same bytes each time)
- `python3 code/run_all.py fake120 out`
- `python3 test/run_tests.py fake120 fake50000 out`

## 9. Files
- `code/`: `settings.py` (every open choice), `stara.py` (the chain), `run_all.py` (one command), `make_fake.py` (made-up files).
- `test/`: `run_tests.py` (checks T1 to T6 and the planted errors), and `table2_as_printed.tsv` (correlations typed from Table 2, for the diagnostic only).
- `out/`: our Table 1 and Table 3 on the made-up file, reliability, checks, choices, and the checks of the first run that failed (`checks-first-run.txt`).
- `log/frozen.txt`: the note written before any result, with its dated additions.
- `inputs/SOURCES.tsv`: the made-up files and their hashes; the authors' file is private.
