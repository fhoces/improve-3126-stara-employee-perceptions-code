# Code for Tables 1 and 3, written from the paper

The study is "Smart Technology, Artificial Intelligence, Robotics, and Algorithms (STARA): Employees' perceptions of our future workplace"
(Brougham and Haar, Journal of Management & Organization, 2018). **It has never been run on the authors' data. It has no result.**
What was done and checked: [the report](../IMPROVEMENT-REPORT.md).

## The chain
1. `code/stara.py`: stacks the survey copies, reverse-codes the items named in the settings, builds each scale as the mean of its items,
   computes Cronbach's alpha, the principal components of the STARA items, and the four-step regressions for the five outcomes.
2. `code/run_all.py`: runs it and writes `out/table3_ours.tsv`, `out/table1_stara.txt` and `out/reliability.tsv`.

`code/settings.py` holds every open choice; `out/choices.tsv` gives each one its place in the paper.

## How to run it on the authors' file

    python3 code/run_all.py <folder with survey_*.csv> <output folder>

Name the item columns, and the negatively worded items, in `code/settings.py` first.

## The tests, on made-up files

    python3 code/make_fake.py fake120
    python3 code/make_fake.py fake50000 --n 50000 --seed 2 --continuous
    python3 test/run_tests.py fake120 fake50000 out

The made-up answers are invented and say nothing about the study.
