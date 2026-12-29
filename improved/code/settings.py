"""Every choice the paper leaves open, with its place in the paper.
Brougham and Haar (2018), Journal of Management & Organization 24(2). Pages are those of the journal."""

# Item columns of each scale (names only; the wording of the items is the authors' text and is not used).
SCALES = {
    "stara":    ["stara_1", "stara_2", "stara_3", "stara_4"],             # Table 1, p. 246: 4 items
    "commit":   [f"commit_{i}" for i in range(1, 7)],                     # p. 245: 6 items
    "carsat":   [f"carsat_{i}" for i in range(1, 6)],                     # p. 245: 5 items
    "turnover": [f"turnover_{i}" for i in range(1, 5)],                   # p. 245: 4 items
    "depress":  [f"depress_{i}" for i in range(1, 4)],                    # p. 245: 3 items
    "cynic":    [f"cynic_{i}" for i in range(1, 6)],                      # p. 245: 5 items
    "jobinsec": [f"jobinsec_{i}" for i in range(1, 4)],                   # p. 246: 3 items
}
ITEM_RANGE = (1, 5)  # p. 245-246: coded 1 to 5 (C8: depression range not stated, same range assumed)

# C2: reverse-coded items. Not named in the paper; the commitment scale of Meyer, Allen and Smith (1993) has three
# negatively worded items (its 3rd, 4th and 5th); the paper's sample item (p. 245) is one of them.
REVERSE_ITEMS = ["commit_3", "commit_4", "commit_5"]

# C5: blanks inside a scale. "any" = mean of the answered items (SPSS MEAN()); "complete" = all items needed.
SCALE_RULE = "any"

OUTCOMES = ["commit", "carsat", "turnover", "depress", "cynic"]           # Table 3, columns

# C1: controls. Table 3 (p. 248) shows six; the Analysis paragraph (p. 246) names five (no ethnicity).
CONTROLS_SETS = {
    "table3": ["gender", "education", "tenure", "hours", "ethnicity", "jobinsec"],
    "text_p246": ["gender", "education", "tenure", "hours", "jobinsec"],
}
CONTROLS = "table3"

PREDICTOR = "stara"   # Step 2
MODERATOR = "age"     # Step 3, years (p. 246)

# C3: which model each block's coefficients come from. "entry" = the model of the step where the block enters;
# "final" = the Step 4 model for every row.
COEF_FROM = "entry"

# C4: "beta" = SPSS standardized coefficient b*sd(x)/sd(y), product term with its own sd; "b" = unstandardized.
COEF_KIND = "beta"

# C6: listwise deletion over all variables of the Step 4 model, one sample for every step.
# C7: education codes kept as a number 1-4; any other code is set blank.
EDUCATION_CODES = [1, 2, 3, 4]

# Input files: the online and paper copies (p. 245), stacked. Glob inside the inputs folder.
INPUT_GLOB = "survey_*.csv"
