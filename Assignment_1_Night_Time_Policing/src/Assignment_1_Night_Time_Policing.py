# Assignment 1 - Night-Time Policing
# Student: Ranveer
# Roll Number: 12413026
# Branch: DSA | Semester: 5th


# -------- Code Cell --------

from pathlib import Path

# Main project folder
BASE = Path("Assignment_1_Night_Time_Policing")

# Create required folders
folders = [
    "data/raw",
    "data/processed",
    "notebooks",
    "outputs/figures",
    "src"
]

for folder in folders:
    (BASE / folder).mkdir(parents=True, exist_ok=True)

print("Project setup completed successfully!")
print("Project location:", BASE.resolve())



# -------- Code Cell --------

import numpy as np
import pandas as pd

# Student details
STUDENT_NAME = "Ranveer"
ROLL_NO = 12413026
BRANCH = "DSA"
SEMESTER = "5th"

# Required random seed
np.random.seed(ROLL_NO)

print("Student:", STUDENT_NAME)
print("Roll Number:", ROLL_NO)
print("Branch:", BRANCH)
print("Semester:", SEMESTER)
print("Random Seed:", ROLL_NO)



# -------- Code Cell --------

import numpy as np
import pandas as pd
import json
from pathlib import Path

# Reproducibility
ROLL_NO = 12413026
np.random.seed(ROLL_NO)

# Dataset size
n = 1500

# ----------------------------------
# 1. Generate incident information
# ----------------------------------

incident_id = [f"INC{i:05d}" for i in range(1, n + 1)]

dates = np.random.choice(
    pd.date_range("2025-01-01", "2025-12-31"),
    n
)

hours = np.random.choice(
    [18, 19, 20, 21, 22, 23, 0, 1, 2, 3, 4, 5],
    n,
    p=[0.09, 0.11, 0.13, 0.15, 0.16, 0.12,
       0.08, 0.05, 0.04, 0.03, 0.025, 0.015]
)

minutes = np.random.randint(0, 60, n)

incident_time = [
    f"{h:02d}:{m:02d}" for h, m in zip(hours, minutes)
]

shift = np.select(
    [
        np.isin(hours, [18, 19, 20, 21]),
        np.isin(hours, [22, 23, 0, 1])
    ],
    [
        "Evening",
        "Late Night"
    ],
    default="Early Morning"
)

zones = np.random.choice(
    ["Z01", "Z02", "Z03", "Z04", "Z05"],
    n
)

incident_type = np.random.choice(
    ["Theft", "Traffic", "Disturbance", "Burglary", "Harassment"],
    n,
    p=[0.25, 0.25, 0.20, 0.15, 0.15]
)

severity = np.random.choice(
    ["Low", "Medium", "High"],
    n,
    p=[0.50, 0.35, 0.15]
)

# ----------------------------------
# 2. Generate patrol information
# ----------------------------------

patrol_units = np.random.randint(0, 6, n)

patrol_distance = np.round(
    np.random.uniform(0.5, 12, n), 2
)

# ----------------------------------
# 3. Generate response time
# ----------------------------------

severity_delay = pd.Series(severity).map({
    "Low": 0,
    "Medium": 5,
    "High": 10
}).to_numpy()

zone_delay = pd.Series(zones).map({
    "Z01": 0,
    "Z02": 2,
    "Z03": 3,
    "Z04": 4,
    "Z05": 6
}).to_numpy()

response_time = (
    10
    + patrol_distance * 1.8
    - patrol_units * 1.4
    + severity_delay
    + zone_delay
    + np.random.normal(0, 5, n)
)

response_time = np.clip(response_time, 2, 90)

# Introduce a few unusual values for outlier analysis
outlier_indices = np.random.choice(n, 8, replace=False)

response_time[outlier_indices] = np.random.uniform(
    95, 150, 8
)

response_time = np.round(response_time, 2)

# ----------------------------------
# 4. Generate remaining information
# ----------------------------------

weather = np.random.choice(
    ["Clear", "Rainy", "Foggy"],
    n
)

reporting_channel = np.random.choice(
    ["Phone", "Mobile App", "Police Patrol"],
    n
)

resolution_status = np.random.choice(
    ["Resolved", "Under Investigation", "Pending"],
    n,
    p=[0.55, 0.30, 0.15]
)

# ----------------------------------
# 5. Create main DataFrame
# ----------------------------------

incidents = pd.DataFrame({
    "incident_id": incident_id,
    "incident_date": dates,
    "incident_time": incident_time,
    "hour": hours,
    "shift": shift,
    "zone_id": zones,
    "incident_type": incident_type,
    "severity": severity,
    "patrol_units": patrol_units,
    "patrol_distance_km": patrol_distance,
    "response_time_min": response_time,
    "weather": weather,
    "reporting_channel": reporting_channel,
    "resolution_status": resolution_status
})

# Introduce missing values for preprocessing practice
for column, percentage in {
    "response_time_min": 0.05,
    "patrol_units": 0.03,
    "patrol_distance_km": 0.02,
    "weather": 0.02
}.items():

    missing_indices = np.random.choice(
        incidents.index,
        int(n * percentage),
        replace=False
    )

    incidents.loc[missing_indices, column] = np.nan

# Introduce duplicate records for data cleaning practice
duplicates = incidents.sample(8, random_state=ROLL_NO)

incidents = pd.concat(
    [incidents, duplicates],
    ignore_index=True
)

# ----------------------------------
# 6. Create zone metadata (JSON)
# ----------------------------------

zone_metadata = [
    {
        "zone_id": "Z01",
        "zone_name": "Central Zone",
        "area_type": "Commercial",
        "population_density": 12500,
        "street_lighting_pct": 82
    },
    {
        "zone_id": "Z02",
        "zone_name": "Residential Zone",
        "area_type": "Residential",
        "population_density": 9000,
        "street_lighting_pct": 76
    },
    {
        "zone_id": "Z03",
        "zone_name": "Market Zone",
        "area_type": "Market",
        "population_density": 14500,
        "street_lighting_pct": 70
    },
    {
        "zone_id": "Z04",
        "zone_name": "Industrial Zone",
        "area_type": "Industrial",
        "population_density": 5500,
        "street_lighting_pct": 65
    },
    {
        "zone_id": "Z05",
        "zone_name": "Outer Zone",
        "area_type": "Suburban",
        "population_density": 3200,
        "street_lighting_pct": 58
    }
]

# ----------------------------------
# 7. Create patrol shift dataset
# ----------------------------------

patrol_data = []

for zone in ["Z01", "Z02", "Z03", "Z04", "Z05"]:

    for shift_name in ["Evening", "Late Night", "Early Morning"]:

        patrol_data.append({
            "zone_id": zone,
            "shift": shift_name,
            "available_patrol_units": np.random.randint(2, 8),
            "average_patrol_distance_km": round(
                np.random.uniform(2, 10), 2
            )
        })

patrol_df = pd.DataFrame(patrol_data)

# ----------------------------------
# 8. Save all files
# ----------------------------------

BASE = Path("Assignment_1_Night_Time_Policing")
RAW_DIR = BASE / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

incidents.to_csv(
    RAW_DIR / "incident_records.csv",
    index=False
)

patrol_df.to_csv(
    RAW_DIR / "patrol_shift_summary.csv",
    index=False
)

with open(RAW_DIR / "zone_metadata.json", "w") as file:
    json.dump(zone_metadata, file, indent=4)

print("All datasets generated successfully!")
print("Incident records:", incidents.shape)
print("Zone records:", len(zone_metadata))
print("Patrol records:", patrol_df.shape)
print("\nFiles saved in:", RAW_DIR.resolve())
print("\nFirst five incident records:")
print(incidents.head())



# -------- Code Cell --------

import pandas as pd
import json
from pathlib import Path

# ==========================================
# 1. LOAD ALL THREE DATASETS
# ==========================================

BASE = Path("Assignment_1_Night_Time_Policing")
RAW_DIR = BASE / "data" / "raw"

incidents = pd.read_csv(RAW_DIR / "incident_records.csv")
patrol = pd.read_csv(RAW_DIR / "patrol_shift_summary.csv")

with open(RAW_DIR / "zone_metadata.json", "r") as file:
    zones = pd.DataFrame(json.load(file))

print("=" * 55)
print("       DATASETS LOADED SUCCESSFULLY")
print("=" * 55)

print("Incident Dataset:", incidents.shape)
print("Patrol Dataset:", patrol.shape)
print("Zone Dataset:", zones.shape)


# ==========================================
# 2. DATASET EXPLORATION
# ==========================================

print("\n1. FIRST FIVE RECORDS")
display(incidents.head())

print("\n2. DATASET INFORMATION")
incidents.info()

print("\n3. NUMERICAL SUMMARY")
display(incidents.describe())

print("\n4. CATEGORICAL SUMMARY")
display(incidents.describe(include="object"))


# ==========================================
# 3. MISSING VALUES AND DUPLICATES
# ==========================================

print("\n5. MISSING VALUES")
display(incidents.isnull().sum().to_frame("Missing Values"))

print("Total Missing Values:", incidents.isnull().sum().sum())

print("\n6. DUPLICATE RECORDS")
print("Total Duplicates:", incidents.duplicated().sum())

print("\n7. MISSING VALUE PERCENTAGE")
display(
    (incidents.isnull().mean() * 100)
    .round(2)
    .to_frame("Missing Percentage")
)


# ==========================================
# 4. DATA VALIDITY AND VERACITY AUDIT
# ==========================================

incidents["incident_date"] = pd.to_datetime(
    incidents["incident_date"], errors="coerce"
)

invalid_hours = (~incidents["hour"].between(0, 23)).sum()

invalid_response = (
    (incidents["response_time_min"] < 0).sum()
)

invalid_zones = (
    (~incidents["zone_id"].isin(zones["zone_id"])).sum()
)

invalid_dates = incidents["incident_date"].isna().sum()

print("\n8. DATA VALIDITY AUDIT")
print("Invalid Hours:", invalid_hours)
print("Negative Response Times:", invalid_response)
print("Unknown Zone IDs:", invalid_zones)
print("Invalid Dates:", invalid_dates)


# ==========================================
# 5. FINAL AUDIT SUMMARY
# ==========================================

print("\n" + "=" * 55)
print("             AUDIT SUMMARY")
print("=" * 55)

print("Total Incident Records:", len(incidents))
print("Total Columns:", len(incidents.columns))
print("Missing Values:", incidents.isnull().sum().sum())
print("Duplicate Records:", incidents.duplicated().sum())
print("Invalid Hours:", invalid_hours)
print("Invalid Response Times:", invalid_response)
print("Unknown Zones:", invalid_zones)
print("Invalid Dates:", invalid_dates)

print("\nDATA EXPLORATION COMPLETED!")



# -------- Code Cell --------

import pandas as pd
import numpy as np
import json
from pathlib import Path

from scipy.stats import chi2_contingency

from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer, KNNImputer
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer
from sklearn.linear_model import BayesianRidge, LogisticRegression
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

# ==========================================
# 1. LOAD DATASETS
# ==========================================

BASE = Path("Assignment_1_Night_Time_Policing")
RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW / "incident_records.csv")
patrol = pd.read_csv(RAW / "patrol_shift_summary.csv")

with open(RAW / "zone_metadata.json", "r") as f:
    zones = pd.DataFrame(json.load(f))

df["incident_date"] = pd.to_datetime(df["incident_date"])

print("DATASETS LOADED")


# ==========================================
# 2. DUPLICATE REMOVAL AND ENTITY RESOLUTION
# ==========================================

before = len(df)

# Every incident should have a unique ID
df = df.drop_duplicates(
    subset="incident_id", keep="first"
).copy()

print("\nDUPLICATES REMOVED:", before - len(df))

# Resolve duplicate reference keys, if any
zones = zones.drop_duplicates(
    subset="zone_id", keep="first"
)

patrol = patrol.drop_duplicates(
    subset=["zone_id", "shift"], keep="first"
)

# Standardize categorical values
category_cols = [
    "shift", "incident_type", "severity",
    "weather", "reporting_channel", "resolution_status"
]

for col in category_cols:
    df[col] = df[col].str.strip().str.title()

df["zone_id"] = df["zone_id"].str.strip().str.upper()


# ==========================================
# 3. MISSING VALUE IMPUTATION COMPARISON
# ==========================================

numeric_cols = [
    "patrol_units",
    "patrol_distance_km",
    "response_time_min"
]

# Split data before fitting imputers
train_num, test_num = train_test_split(
    df[numeric_cols],
    test_size=0.2,
    random_state=12413026
)

imputers = {
    "Mean": SimpleImputer(strategy="mean"),
    "Median": SimpleImputer(strategy="median"),
    "KNN": KNNImputer(n_neighbors=5),
    "Regression": IterativeImputer(
        estimator=BayesianRidge(),
        max_iter=10,
        random_state=12413026
    )
}

print("\nMISSING VALUE IMPUTATION COMPARISON")

for name, imputer in imputers.items():

    imputer.fit(train_num)
    result = imputer.transform(test_num)

    print(
        name,
        "- Missing values remaining:",
        np.isnan(result).sum()
    )

# Choose median for our main cleaned dataset
cleaned = df.copy()

for col in numeric_cols:
    cleaned[col] = cleaned[col].fillna(
        cleaned[col].median()
    )

# Categorical missing value treatment
for col in cleaned.select_dtypes(include="object").columns:

    mode = cleaned[col].mode()

    if not mode.empty:
        cleaned[col] = cleaned[col].fillna(mode.iloc[0])

print("\nMISSING VALUES AFTER CLEANING:")
print(cleaned.isnull().sum().sum())


# ==========================================
# 4. OUTLIER DETECTION: Z-SCORE AND IQR
# ==========================================

x = cleaned["response_time_min"]

# Z-score method
z_scores = ((x - x.mean()) / x.std()).abs()
z_outliers = (z_scores > 3)

# IQR method
Q1 = x.quantile(0.25)
Q3 = x.quantile(0.75)

IQR = Q3 - Q1

lower = Q1 - 1.5 * IQR
upper = Q3 + 1.5 * IQR

iqr_outliers = (x < lower) | (x > upper)

print("\nOUTLIER DETECTION")
print("Z-score outliers:", z_outliers.sum())
print("IQR outliers:", iqr_outliers.sum())
print("IQR lower fence:", round(lower, 2))
print("IQR upper fence:", round(upper, 2))

# Cap extreme values using IQR fences
cleaned["response_time_min"] = (
    cleaned["response_time_min"].clip(lower, upper)
)


# ==========================================
# 5. NOISE SMOOTHING USING BINNING
# ==========================================

# Divide response time into 5 equal-width bins
cleaned["response_bin"] = pd.cut(
    cleaned["response_time_min"],
    bins=5
)

# Replace each value with its bin average
cleaned["response_time_smoothed"] = (
    cleaned.groupby(
        "response_bin", observed=False
    )["response_time_min"].transform("mean")
)

print("\nNOISE SMOOTHING COMPLETED")
print(cleaned[
    ["response_time_min", "response_bin",
     "response_time_smoothed"]
].head())


# ==========================================
# 6. MULTI-SOURCE DATA INTEGRATION
# ==========================================

integrated = cleaned.merge(
    zones,
    on="zone_id",
    how="left",
    validate="many_to_one"
)

integrated = integrated.merge(
    patrol,
    on=["zone_id", "shift"],
    how="left",
    validate="many_to_one"
)

print("\nDATA INTEGRATION COMPLETED")
print("Integrated dataset shape:", integrated.shape)


# ==========================================
# 7. PEARSON CORRELATION REDUNDANCY TEST
# ==========================================

corr_cols = [
    "response_time_min",
    "patrol_units",
    "patrol_distance_km",
    "population_density",
    "street_lighting_pct",
    "available_patrol_units"
]

print("\nPEARSON CORRELATION MATRIX")

display(
    integrated[corr_cols].corr().round(2)
)


# ==========================================
# 8. CHI-SQUARE TEST
# ==========================================

table = pd.crosstab(
    integrated["incident_type"],
    integrated["severity"]
)

chi2, p_value, dof, expected = chi2_contingency(table)

print("\nCHI-SQUARE TEST")
print("Chi-square value:", round(chi2, 3))
print("P-value:", round(p_value, 4))

if p_value < 0.05:
    print("Result: Significant association")
else:
    print("Result: No significant association")


# ==========================================
# 9. LEAKAGE-FREE SCIKIT-LEARN PIPELINE
# ==========================================

# Reuse original records with missing feature values.
# Imputation and scaling will be fitted only on training data.

model_data = df.merge(
    zones,
    on="zone_id",
    how="left",
    validate="many_to_one"
).merge(
    patrol,
    on=["zone_id", "shift"],
    how="left",
    validate="many_to_one"
)

# Define a fixed response-time threshold
model_data = model_data.dropna(
    subset=["response_time_min"]
).copy()

y = (
    model_data["response_time_min"] >= 30
).astype(int)

numeric_features = [
    "hour",
    "patrol_units",
    "patrol_distance_km",
    "population_density",
    "street_lighting_pct",
    "available_patrol_units"
]

categorical_features = [
    "shift",
    "zone_id",
    "incident_type",
    "severity",
    "weather",
    "reporting_channel",
    "area_type"
]

X = model_data[numeric_features + categorical_features]

# Split before learning preprocessing parameters
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=12413026,
    stratify=y
)

# Numerical preprocessing
num_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

# Categorical preprocessing
cat_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

# Combine preprocessing
preprocessor = ColumnTransformer([
    ("numerical", num_pipeline, numeric_features),
    ("categorical", cat_pipeline, categorical_features)
])

# Complete ML pipeline
model = Pipeline([
    ("preprocessing", preprocessor),
    ("classifier", LogisticRegression(max_iter=1000))
])

model.fit(X_train, y_train)

accuracy = model.score(X_test, y_test)

print("\nLEAKAGE-FREE PIPELINE")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Model accuracy:", round(accuracy * 100, 2), "%")


# ==========================================
# 10. SAVE PROCESSED DATASETS
# ==========================================

cleaned.to_csv(
    PROCESSED / "cleaned_incidents.csv",
    index=False
)

integrated.to_csv(
    PROCESSED / "integrated_incidents.csv",
    index=False
)

print("\n" + "=" * 50)
print("DATA PREPROCESSING COMPLETED SUCCESSFULLY!")
print("=" * 50)
print("Cleaned dataset:", PROCESSED / "cleaned_incidents.csv")
print("Integrated dataset:", PROCESSED / "integrated_incidents.csv")



# -------- Code Cell --------

import pandas as pd
import numpy as np
from pathlib import Path

from sklearn.preprocessing import RobustScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

# ==========================================
# 1. LOAD INTEGRATED DATASET
# ==========================================

BASE = Path("Assignment_1_Night_Time_Policing")
PROCESSED = BASE / "data" / "processed"

df = pd.read_csv(PROCESSED / "integrated_incidents.csv")

print("Dataset Loaded:", df.shape)


# ==========================================
# 2. ROBUST NORMALIZATION
# ==========================================

features = [
    "response_time_min",
    "patrol_units",
    "patrol_distance_km",
    "population_density",
    "street_lighting_pct",
    "available_patrol_units",
    "average_patrol_distance_km"
]

scaler = RobustScaler()

scaled_data = scaler.fit_transform(df[features])

print("\n1. ROBUST NORMALIZATION COMPLETED")
print("Scaled dataset shape:", scaled_data.shape)


# ==========================================
# 3. PCA DIMENSIONALITY REDUCTION
# ==========================================

pca = PCA(n_components=2)

pca_data = pca.fit_transform(scaled_data)

print("\n2. PCA DIMENSIONALITY REDUCTION")
print("Original dimensions:", len(features))
print("Reduced dimensions:", pca_data.shape[1])

print(
    "Explained variance:",
    np.round(pca.explained_variance_ratio_, 3)
)

print(
    "Total information retained:",
    round(pca.explained_variance_ratio_.sum() * 100, 2),
    "%"
)


# ==========================================
# 4. K-MEANS CLUSTERING
# ==========================================

kmeans = KMeans(
    n_clusters=3,
    random_state=12413026,
    n_init=10
)

df["cluster"] = kmeans.fit_predict(scaled_data)

print("\n3. K-MEANS CLUSTERING")

print(
    "Records in each cluster:"
)

print(df["cluster"].value_counts().sort_index())


# ==========================================
# 5. PARAMETRIC REGRESSION
# ==========================================

X = df[
    [
        "patrol_distance_km",
        "patrol_units",
        "population_density",
        "street_lighting_pct",
        "available_patrol_units"
    ]
]

y = df["response_time_min"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=12413026
)

regression = LinearRegression()

regression.fit(X_train, y_train)

predictions = regression.predict(X_test)

print("\n4. LINEAR REGRESSION")
print("R2 Score:", round(r2_score(y_test, predictions), 3))
print("Mean Absolute Error:", round(
    mean_absolute_error(y_test, predictions), 2
))

print("\nRegression Coefficients:")
print(pd.Series(regression.coef_, index=X.columns).round(3))


# ==========================================
# 6. STRATIFIED SAMPLING
# ==========================================

sampled_df = (
    df.groupby("severity", group_keys=False)
      .sample(frac=0.20, random_state=12413026)
)

print("\n5. STRATIFIED SAMPLING")
print("Original records:", len(df))
print("Sampled records:", len(sampled_df))

print("\nOriginal severity distribution:")
print(df["severity"].value_counts(normalize=True).round(3))

print("\nSample severity distribution:")
print(sampled_df["severity"].value_counts(normalize=True).round(3))


# ==========================================
# 7. SUPERVISED DISCRETIZATION
# ==========================================

# Use a decision tree to find useful
# patrol-distance boundaries for severity.

tree = DecisionTreeClassifier(
    max_leaf_nodes=4,
    min_samples_leaf=40,
    random_state=12413026
)

tree.fit(
    df[["patrol_distance_km"]],
    df["severity"]
)

thresholds = sorted([
    t for t in tree.tree_.threshold if t != -2
])

bins = [-np.inf] + thresholds + [np.inf]

labels = [
    f"Distance_{i+1}"
    for i in range(len(bins) - 1)
]

df["distance_category"] = pd.cut(
    df["patrol_distance_km"],
    bins=bins,
    labels=labels
)

print("\n6. SUPERVISED DISCRETIZATION")
print("Decision tree boundaries:", np.round(thresholds, 2))
print(df["distance_category"].value_counts().sort_index())


# ==========================================
# 8. OLAP OPERATIONS
# ==========================================

# ROLL-UP: Summary by shift
roll_up = df.groupby("shift").agg(
    incident_count=("incident_id", "count"),
    average_response=("response_time_min", "mean")
).round(2)

print("\n7. OLAP - ROLL-UP")
display(roll_up)


# DRILL-DOWN: Shift and zone level
drill_down = df.groupby(
    ["shift", "zone_id"]
).agg(
    incident_count=("incident_id", "count"),
    average_response=("response_time_min", "mean")
).round(2)

print("\n8. OLAP - DRILL-DOWN")
display(drill_down)


# SLICE: Select only Z01
slice_data = df[df["zone_id"] == "Z01"]

print("\n9. OLAP - SLICE (Zone Z01)")
display(
    slice_data.groupby("shift")["incident_id"]
    .count().to_frame("Incident Count")
)


# DICE: Select specific zones and shifts
dice_data = df[
    (df["zone_id"].isin(["Z01", "Z03"])) &
    (df["shift"].isin(["Late Night", "Early Morning"]))
]

print("\n10. OLAP - DICE")
display(
    dice_data.groupby(["zone_id", "shift"])["incident_id"]
    .count().to_frame("Incident Count")
)


# PIVOT: Zones versus shifts
pivot_data = pd.pivot_table(
    df,
    index="zone_id",
    columns="shift",
    values="incident_id",
    aggfunc="count",
    fill_value=0
)

print("\n11. OLAP - PIVOT")
display(pivot_data)


# ==========================================
# 9. SAVE REDUCED DATA
# ==========================================

reduced_df = pd.DataFrame({
    "incident_id": df["incident_id"],
    "PCA_1": pca_data[:, 0],
    "PCA_2": pca_data[:, 1],
    "cluster": df["cluster"],
    "distance_category": df["distance_category"]
})

reduced_df.to_csv(
    PROCESSED / "reduced_dataset.csv",
    index=False
)

sampled_df.to_csv(
    PROCESSED / "stratified_sample.csv",
    index=False
)

df.to_csv(
    PROCESSED / "transformed_dataset.csv",
    index=False
)

print("\n" + "=" * 50)
print("DATA REDUCTION COMPLETED SUCCESSFULLY!")
print("=" * 50)
print("Reduced dataset saved.")
print("Stratified sample saved.")
print("Transformed dataset saved.")



# -------- Code Cell --------

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from scipy.stats import pearsonr, f_oneway

# ==========================================
# 1. LOAD INTEGRATED DATASET
# ==========================================

BASE = Path("Assignment_1_Night_Time_Policing")
PROCESSED = BASE / "data" / "processed"
FIGURES = BASE / "outputs" / "figures"

FIGURES.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(PROCESSED / "integrated_incidents.csv")

shift_order = ["Evening", "Late Night", "Early Morning"]
zone_order = ["Z01", "Z02", "Z03", "Z04", "Z05"]

print("DATASET LOADED:", df.shape)


# ==========================================
# 2. PEARSON CORRELATION TEST
# ==========================================

correlation_data = df[
    ["response_time_min", "patrol_distance_km"]
].dropna()

r, p = pearsonr(
    correlation_data["response_time_min"],
    correlation_data["patrol_distance_km"]
)

print("\n1. PEARSON CORRELATION TEST")
print("Correlation coefficient:", round(r, 3))
print("P-value:", round(p, 4))

if p < 0.05:
    print("Result: Significant correlation")
else:
    print("Result: No statistically significant correlation")


# ==========================================
# 3. ONE-WAY ANOVA
# ==========================================

groups = [
    df.loc[
        df["shift"] == shift,
        "response_time_min"
    ].dropna()
    for shift in shift_order
]

f_stat, anova_p = f_oneway(*groups)

print("\n2. ONE-WAY ANOVA")

print("H0: Average response time is equal across shifts.")
print("H1: At least one shift has a different average response time.")

print("F-statistic:", round(f_stat, 3))
print("P-value:", round(anova_p, 4))

if anova_p < 0.05:
    print("Result: Reject H0. Significant difference exists.")
else:
    print("Result: Fail to reject H0. No significant difference found.")


# ==========================================
# 4. CREATE INDIVIDUAL VISUALIZATIONS
# ==========================================

# Chart 1: Histogram
plt.figure(figsize=(7, 5))
plt.hist(
    df["response_time_min"].dropna(),
    bins=25,
    edgecolor="black"
)
plt.title("Distribution of Police Response Time")
plt.xlabel("Response Time (Minutes)")
plt.ylabel("Number of Incidents")
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.savefig(FIGURES / "01_histogram.png", dpi=300)
plt.show()


# Chart 2: ECDF
values = np.sort(df["response_time_min"].dropna())
ecdf = np.arange(1, len(values) + 1) / len(values)

plt.figure(figsize=(7, 5))
plt.plot(values, ecdf, linewidth=2)
plt.title("ECDF of Police Response Time")
plt.xlabel("Response Time (Minutes)")
plt.ylabel("Cumulative Proportion")
plt.grid(alpha=0.2)
plt.tight_layout()
plt.savefig(FIGURES / "02_ecdf.png", dpi=300)
plt.show()


# Chart 3: Box Plot by Shift
box_data = [
    df.loc[df["shift"] == shift, "response_time_min"].dropna()
    for shift in shift_order
]

plt.figure(figsize=(7, 5))
plt.boxplot(box_data, tick_labels=shift_order)
plt.title("Response Time Across Night Shifts")
plt.xlabel("Shift")
plt.ylabel("Response Time (Minutes)")
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.savefig(FIGURES / "03_boxplot.png", dpi=300)
plt.show()


# Chart 4: Violin Plot by Zone
violin_data = [
    df.loc[df["zone_id"] == zone, "response_time_min"].dropna()
    for zone in zone_order
]

plt.figure(figsize=(7, 5))
plt.violinplot(violin_data, showmedians=True)
plt.xticks(range(1, 6), zone_order)
plt.title("Response Time Distribution Across Zones")
plt.xlabel("City Zone")
plt.ylabel("Response Time (Minutes)")
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()
plt.savefig(FIGURES / "04_violinplot.png", dpi=300)
plt.show()


# Chart 5: Correlation Heatmap
corr_cols = [
    "response_time_min",
    "patrol_units",
    "patrol_distance_km",
    "population_density",
    "street_lighting_pct",
    "available_patrol_units"
]

corr = df[corr_cols].corr()

plt.figure(figsize=(8, 6))
plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
plt.colorbar(label="Correlation")

plt.xticks(
    range(len(corr_cols)),
    corr_cols,
    rotation=45,
    ha="right"
)

plt.yticks(range(len(corr_cols)), corr_cols)

for i in range(len(corr_cols)):
    for j in range(len(corr_cols)):
        plt.text(
            j, i, round(corr.iloc[i, j], 2),
            ha="center", va="center"
        )

plt.title("Correlation Heatmap")
plt.tight_layout()
plt.savefig(FIGURES / "05_correlation_heatmap.png", dpi=300)
plt.show()


# Chart 6: Stratification by Shift and Severity
severity_table = pd.crosstab(
    df["shift"],
    df["severity"]
).reindex(shift_order)

severity_table.plot(
    kind="bar",
    stacked=True,
    figsize=(8, 5)
)

plt.title("Incident Severity Across Night Shifts")
plt.xlabel("Shift")
plt.ylabel("Number of Incidents")
plt.xticks(rotation=0)
plt.legend(title="Severity")
plt.tight_layout()
plt.savefig(FIGURES / "06_stratification.png", dpi=300)
plt.show()


# ==========================================
# 5. MULTI-PANEL EXECUTIVE DASHBOARD
# ==========================================

fig, axes = plt.subplots(2, 3, figsize=(17, 10))

fig.suptitle(
    "NIGHT-TIME POLICING ANALYTICS DASHBOARD",
    fontsize=17,
    fontweight="bold"
)

# Panel 1: Incident counts by shift
shift_counts = df["shift"].value_counts().reindex(shift_order)

axes[0, 0].bar(shift_counts.index, shift_counts.values)
axes[0, 0].set_title("Incidents by Shift")
axes[0, 0].set_ylabel("Number of Incidents")
axes[0, 0].tick_params(axis="x", rotation=15)

# Panel 2: Response time histogram
axes[0, 1].hist(
    df["response_time_min"].dropna(),
    bins=20,
    edgecolor="black"
)
axes[0, 1].set_title("Response Time Distribution")
axes[0, 1].set_xlabel("Minutes")

# Panel 3: Average response by zone
zone_response = df.groupby("zone_id")[
    "response_time_min"
].mean().reindex(zone_order)

axes[0, 2].bar(
    zone_response.index,
    zone_response.values
)
axes[0, 2].set_title("Average Response by Zone")
axes[0, 2].set_ylabel("Minutes")

# Panel 4: Box plot by shift
axes[1, 0].boxplot(
    box_data,
    tick_labels=shift_order
)
axes[1, 0].set_title("Response Time by Shift")
axes[1, 0].tick_params(axis="x", rotation=15)

# Panel 5: Severity distribution
severity_table.plot(
    kind="bar",
    stacked=True,
    ax=axes[1, 1],
    legend=False
)
axes[1, 1].set_title("Incident Severity")
axes[1, 1].set_xlabel("Shift")
axes[1, 1].tick_params(axis="x", rotation=15)

# Panel 6: Correlation heatmap
axes[1, 2].imshow(
    corr,
    cmap="coolwarm",
    vmin=-1,
    vmax=1
)
axes[1, 2].set_title("Correlation Matrix")
axes[1, 2].set_xticks(range(len(corr_cols)))
axes[1, 2].set_xticklabels(
    corr_cols, rotation=90, fontsize=7
)
axes[1, 2].set_yticks(range(len(corr_cols)))
axes[1, 2].set_yticklabels(corr_cols, fontsize=7)

# Add correlation values
for i in range(len(corr_cols)):
    for j in range(len(corr_cols)):
        axes[1, 2].text(
            j, i, round(corr.iloc[i, j], 1),
            ha="center", va="center", fontsize=7
        )

# Clean dashboard styling
for ax in axes.flat:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.15)

fig.tight_layout(rect=[0, 0, 1, 0.95])

fig.savefig(
    FIGURES / "07_executive_dashboard.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ==========================================
# 6. SAVE STATISTICAL RESULTS
# ==========================================

results = pd.DataFrame({
    "Test": ["Pearson Correlation", "One-Way ANOVA"],
    "Statistic": [r, f_stat],
    "P_Value": [p, anova_p]
})

results.to_csv(
    PROCESSED / "statistical_results.csv",
    index=False
)

print("\n" + "=" * 50)
print("STATISTICAL ANALYSIS COMPLETED!")
print("=" * 50)

print("\nCorrelation:", round(r, 3))
print("ANOVA P-value:", round(anova_p, 4))

print("\nAll charts saved inside:")
print(FIGURES.resolve())

print("\nExecutive dashboard generated successfully!")



# -------- Code Cell --------

import pandas as pd
from pathlib import Path

BASE = Path("Assignment_1_Night_Time_Policing")
PROCESSED = BASE / "data" / "processed"
FIGURES = BASE / "outputs" / "figures"

# Load final datasets and statistical results
df = pd.read_csv(PROCESSED / "integrated_incidents.csv")
stats = pd.read_csv(PROCESSED / "statistical_results.csv")

print("=" * 55)
print("       ASSIGNMENT 1 - FINAL RESULTS")
print("=" * 55)

# 1. Overall statistics
print("\n1. OVERALL SUMMARY")
print("Total incidents:", len(df))
print("Number of zones:", df["zone_id"].nunique())
print("Average response time:",
      round(df["response_time_min"].mean(), 2), "minutes")

# 2. Shift-wise analysis
print("\n2. INCIDENTS AND RESPONSE TIME BY SHIFT")

shift_summary = df.groupby("shift").agg(
    incidents=("incident_id", "count"),
    average_response=("response_time_min", "mean")
).round(2)

display(shift_summary)

# 3. Zone-wise analysis
print("\n3. ZONE-WISE ANALYSIS")

zone_summary = df.groupby("zone_id").agg(
    incidents=("incident_id", "count"),
    average_response=("response_time_min", "mean")
).round(2)

display(zone_summary)

# 4. Statistical findings
print("\n4. HYPOTHESIS TESTING RESULTS")
display(stats.round(4))

# 5. Visualization files
charts = list(FIGURES.glob("*.png"))

print("\n5. GENERATED CHARTS")
for chart in charts:
    print("-", chart.name)

print("\nTotal charts generated:", len(charts))

# 6. Save final summary
summary_path = BASE / "final_results.txt"

with open(summary_path, "w") as f:
    f.write("ASSIGNMENT 1: NIGHT-TIME POLICING\n\n")
    f.write("Student: Ranveer\n")
    f.write("Roll Number: 12413026\n\n")

    f.write("OVERALL SUMMARY\n")
    f.write(f"Total incidents: {len(df)}\n")
    f.write(
        f"Average response time: "
        f"{df['response_time_min'].mean():.2f} minutes\n\n"
    )

    f.write("SHIFT ANALYSIS\n")
    f.write(shift_summary.to_string())
    f.write("\n\nZONE ANALYSIS\n")
    f.write(zone_summary.to_string())
    f.write("\n\nSTATISTICAL RESULTS\n")
    f.write(stats.to_string(index=False))

print("\nFINAL RESULTS SAVED:", summary_path)
print("\nASSIGNMENT 1 ANALYSIS COMPLETED!")



# -------- Code Cell --------


