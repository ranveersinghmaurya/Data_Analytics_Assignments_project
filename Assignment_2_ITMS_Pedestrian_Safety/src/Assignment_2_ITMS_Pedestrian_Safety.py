# Assignment 2 - ITMS Pedestrian Safety
# Student: Ranveer
# Roll Number: 12413026
# Branch: DSA | Semester: 5th


# -------- Code Cell --------

import numpy as np
import pandas as pd
import json
from pathlib import Path

# ==========================================
# 1. STUDENT DETAILS AND PROJECT SETUP
# ==========================================

ROLL_NO = 12413026
np.random.seed(ROLL_NO)

BASE = Path("Assignment_2_ITMS_Pedestrian_Safety")

folders = [
    "data/raw",
    "data/processed",
    "notebooks",
    "outputs/figures",
    "src"
]

for folder in folders:
    (BASE / folder).mkdir(parents=True, exist_ok=True)

RAW = BASE / "data" / "raw"

# ==========================================
# 2. GENERATE INTERSECTION INFORMATION
# ==========================================

n_intersections = 40

intersections = [
    f"INT{i:03d}" for i in range(1, n_intersections + 1)
]

zones = [f"Z{i:02d}" for i in range(1, 6)]

road_types = ["Main Road", "Highway", "Market Road", "Residential Road"]

intersection_metadata = []
camera_registry = []

# First 20 intersections receive ITMS
for i, intersection in enumerate(intersections):

    zone = zones[i % 5]
    treated = i < 20

    installation_month = (
        np.random.randint(12, 22) if treated else 999
    )

    road_type = np.random.choice(road_types)
    lighting = np.random.randint(50, 100)
    crossing = np.random.choice(
        ["Good", "Fair", "Poor"],
        p=[0.35, 0.40, 0.25]
    )

    camera_type = (
        np.random.choice(["Speed Camera", "Red-Light Camera", "Both"])
        if treated else "None"
    )

    install_date = (
        pd.date_range("2024-01-01", periods=30, freq="MS")
        [installation_month].strftime("%Y-%m")
        if treated else None
    )

    intersection_metadata.append({
        "intersection_id": intersection,
        "zone_id": zone,
        "road_type": road_type,
        "street_lighting_pct": lighting,
        "crossing_quality": crossing
    })

    camera_registry.append({
        "intersection_id": intersection,
        "camera_type": camera_type,
        "installation_date": install_date,
        "itms_planned": treated
    })

# ==========================================
# 3. GENERATE MONTHLY TRAFFIC DATA
# ==========================================

months = pd.date_range(
    "2024-01-01",
    periods=30,
    freq="MS"
)

records = []

for i, intersection in enumerate(intersections):

    treated = i < 20
    metadata = intersection_metadata[i]
    camera = camera_registry[i]

    # Different intersections have different baseline risk
    base_risk = np.random.uniform(1.2, 3.0)

    installation_month = (
        pd.Timestamp(camera["installation_date"]).month
        + (pd.Timestamp(camera["installation_date"]).year - 2024) * 12 - 1
        if treated else 999
    )

    # Find actual installation index
    if treated:
        installation_month = next(
            j for j, month in enumerate(months)
            if month.strftime("%Y-%m") == camera["installation_date"]
        )

    for month_index, month in enumerate(months):

        itms_installed = (
            treated and month_index >= installation_month
        )

        pedestrian_volume = np.random.randint(4000, 12000)
        vehicle_volume = np.random.randint(25000, 80000)

        average_speed = round(np.random.uniform(25, 65), 2)

        red_violations = np.random.poisson(
            18 if not itms_installed else 10
        )

        speeding_violations = np.random.poisson(
            20 if not itms_installed else 12
        )

        # Simulated accident risk
        risk = (
            base_risk
            * (pedestrian_volume / 8000)
            * (average_speed / 40)
        )

        if metadata["crossing_quality"] == "Poor":
            risk *= 1.25
        elif metadata["crossing_quality"] == "Good":
            risk *= 0.85

        if metadata["street_lighting_pct"] < 65:
            risk *= 1.15

        # Simulated improvement after ITMS installation
        if itms_installed:
            risk *= 0.78

        pedestrian_accidents = np.random.poisson(risk)

        cyclist_accidents = np.random.poisson(risk * 0.35)

        total_accidents = (
            pedestrian_accidents + cyclist_accidents
        )

        fatalities = np.random.binomial(
            total_accidents, 0.05
        )

        records.append({
            "intersection_id": intersection,
            "month": month,
            "month_index": month_index,
            "zone_id": metadata["zone_id"],
            "road_type": metadata["road_type"],
            "itms_installed": itms_installed,
            "installation_date": camera["installation_date"],
            "camera_type": (
                camera["camera_type"] if itms_installed else "None"
            ),
            "pedestrian_volume": pedestrian_volume,
            "vehicle_volume": vehicle_volume,
            "average_speed": average_speed,
            "red_light_violations": red_violations,
            "speeding_violations": speeding_violations,
            "pedestrian_accidents": pedestrian_accidents,
            "cyclist_accidents": cyclist_accidents,
            "total_accidents": total_accidents,
            "fatalities": fatalities,
            "street_lighting_pct": metadata["street_lighting_pct"],
            "crossing_quality": metadata["crossing_quality"]
        })

traffic = pd.DataFrame(records)

# ==========================================
# 4. INTRODUCE DATA QUALITY ISSUES
# ==========================================

# Missing values
for column in [
    "average_speed",
    "pedestrian_volume",
    "street_lighting_pct"
]:
    indices = np.random.choice(
        traffic.index, 25, replace=False
    )
    traffic.loc[indices, column] = np.nan

# Add six duplicate records
duplicates = traffic.sample(
    6, random_state=ROLL_NO
)

traffic = pd.concat(
    [traffic, duplicates],
    ignore_index=True
)

# ==========================================
# 5. CREATE SUPPORTING DATASETS
# ==========================================

metadata_df = pd.DataFrame(intersection_metadata)
camera_df = pd.DataFrame(camera_registry)

with open(RAW / "intersection_metadata.json", "w") as file:
    json.dump(intersection_metadata, file, indent=4)

traffic.to_csv(
    RAW / "traffic_accident_records.csv",
    index=False
)

camera_df.to_csv(
    RAW / "camera_registry.csv",
    index=False
)

# ==========================================
# 6. FINAL OUTPUT
# ==========================================

print("=" * 50)
print("ASSIGNMENT 2 DATASETS GENERATED")
print("=" * 50)

print("Student:", "Ranveer")
print("Roll Number:", ROLL_NO)

print("\nTraffic Dataset:", traffic.shape)
print("Intersection Metadata:", metadata_df.shape)
print("Camera Registry:", camera_df.shape)

print("\nFirst Five Records:")
print(traffic.head())

print("\nFiles saved in:", RAW.resolve())

print("\nDATASET GENERATION COMPLETED!")



# -------- Code Cell --------

import pandas as pd
import json
from pathlib import Path

# ==========================================
# 1. LOAD ALL DATASETS
# ==========================================

BASE = Path("Assignment_2_ITMS_Pedestrian_Safety")
RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"

PROCESSED.mkdir(parents=True, exist_ok=True)

traffic = pd.read_csv(RAW / "traffic_accident_records.csv")
camera = pd.read_csv(RAW / "camera_registry.csv")

with open(RAW / "intersection_metadata.json", "r") as file:
    metadata = pd.DataFrame(json.load(file))

# Convert date columns
traffic["month"] = pd.to_datetime(traffic["month"])
traffic["installation_date"] = pd.to_datetime(
    traffic["installation_date"], format="%Y-%m", errors="coerce"
)

print("=" * 55)
print("       DATASETS LOADED SUCCESSFULLY")
print("=" * 55)

print("Traffic Dataset:", traffic.shape)
print("Intersection Metadata:", metadata.shape)
print("Camera Registry:", camera.shape)


# ==========================================
# 2. DATASET EXPLORATION
# ==========================================

print("\n1. FIRST FIVE RECORDS")
display(traffic.head())

print("\n2. DATASET INFORMATION")
traffic.info()

print("\n3. NUMERICAL SUMMARY")
display(traffic.describe())

print("\n4. CATEGORICAL SUMMARY")
display(traffic.describe(include="object"))


# ==========================================
# 3. MISSING VALUES AND DUPLICATES
# ==========================================

print("\n5. MISSING VALUES")
display(
    traffic.isnull().sum().to_frame("Missing Values")
)

print("Total Missing Values:", traffic.isnull().sum().sum())

print("\n6. DUPLICATE RECORDS")
print("Total Duplicates:", traffic.duplicated().sum())

print("\n7. MISSING VALUE PERCENTAGE")
display(
    (traffic.isnull().mean() * 100)
    .round(2)
    .to_frame("Missing Percentage")
)


# ==========================================
# 4. DATA VALIDITY AND VERACITY AUDIT
# ==========================================

# Check invalid accident counts
invalid_accidents = (
    (traffic["pedestrian_accidents"] < 0).sum()
    + (traffic["cyclist_accidents"] < 0).sum()
)

# Check accident total consistency
invalid_totals = (
    traffic["total_accidents"]
    != traffic["pedestrian_accidents"]
       + traffic["cyclist_accidents"]
).sum()

# Check fatalities
invalid_fatalities = (
    (
        traffic["fatalities"]
        > traffic["total_accidents"]
    ).sum()
    + (traffic["fatalities"] < 0).sum()
)

# Check invalid volumes and speed
invalid_speed = (traffic["average_speed"] < 0).sum()
invalid_pedestrians = (traffic["pedestrian_volume"] <= 0).sum()
invalid_vehicles = (traffic["vehicle_volume"] <= 0).sum()

# Check metadata integration keys
unknown_intersections = (
    ~traffic["intersection_id"].isin(
        metadata["intersection_id"]
    )
).sum()

unknown_camera_ids = (
    ~camera["intersection_id"].isin(
        metadata["intersection_id"]
    )
).sum()

# Check installation date consistency
invalid_installation = (
    traffic["itms_installed"]
    & (
        traffic["installation_date"].isna()
        | (
            traffic["month"].dt.to_period("M")
            < traffic["installation_date"].dt.to_period("M")
        )
    )
).sum()

print("\n8. DATA VALIDITY AUDIT")
print("Negative accident counts:", invalid_accidents)
print("Inconsistent accident totals:", invalid_totals)
print("Invalid fatalities:", invalid_fatalities)
print("Negative speeds:", invalid_speed)
print("Invalid pedestrian volumes:", invalid_pedestrians)
print("Invalid vehicle volumes:", invalid_vehicles)
print("Unknown intersections:", unknown_intersections)
print("Unknown camera IDs:", unknown_camera_ids)
print("Invalid ITMS installation records:", invalid_installation)


# ==========================================
# 5. RESEARCH DATA OVERVIEW
# ==========================================

print("\n9. RESEARCH OVERVIEW")

print("Unique intersections:", traffic["intersection_id"].nunique())
print("Unique zones:", traffic["zone_id"].nunique())

print("First observation:", traffic["month"].min().date())
print("Last observation:", traffic["month"].max().date())

print("ITMS intersections:", camera["itms_planned"].sum())
print("Comparison intersections:", (~camera["itms_planned"]).sum())


# ==========================================
# 6. FINAL AUDIT SUMMARY
# ==========================================

print("\n" + "=" * 55)
print("             AUDIT SUMMARY")
print("=" * 55)

print("Total records:", len(traffic))
print("Total columns:", len(traffic.columns))
print("Missing values:", traffic.isnull().sum().sum())
print("Duplicate records:", traffic.duplicated().sum())
print("Unknown intersections:", unknown_intersections)
print("Inconsistent accident totals:", invalid_totals)
print("Invalid ITMS installation records:", invalid_installation)

print("\nDATA EXPLORATION COMPLETED!")

# Save audit output for later reference
audit = pd.DataFrame({
    "Check": [
        "Missing Values",
        "Duplicate Records",
        "Invalid Accident Totals",
        "Unknown Intersections",
        "Invalid ITMS Installation Records"
    ],
    "Count": [
        traffic.isnull().sum().sum(),
        traffic.duplicated().sum(),
        invalid_totals,
        unknown_intersections,
        invalid_installation
    ]
})

audit.to_csv(PROCESSED / "data_quality_audit.csv", index=False)

print("Audit summary saved successfully!")



# -------- Code Cell --------

import pandas as pd
import numpy as np
import json
from pathlib import Path

from scipy.stats import chi2_contingency

from sklearn.model_selection import train_test_split, GroupShuffleSplit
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

ROLL_NO = 12413026

BASE = Path("Assignment_2_ITMS_Pedestrian_Safety")
RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)

traffic = pd.read_csv(RAW / "traffic_accident_records.csv")
camera = pd.read_csv(RAW / "camera_registry.csv")

with open(RAW / "intersection_metadata.json", "r") as f:
    metadata = pd.DataFrame(json.load(f))

traffic["month"] = pd.to_datetime(traffic["month"])
traffic["installation_date"] = pd.to_datetime(
    traffic["installation_date"], errors="coerce"
)

# Normalize entity IDs
for data in [traffic, camera, metadata]:
    data["intersection_id"] = (
        data["intersection_id"].str.strip().str.upper()
    )

print("DATASETS LOADED")


# ==========================================
# 2. DUPLICATE REMOVAL AND ENTITY RESOLUTION
# ==========================================

before = len(traffic)

traffic = traffic.drop_duplicates(
    subset=["intersection_id", "month"],
    keep="first"
).copy()

camera = camera.drop_duplicates(
    subset="intersection_id", keep="first"
).copy()

metadata = metadata.drop_duplicates(
    subset="intersection_id", keep="first"
).copy()

print("\nDUPLICATES REMOVED:", before - len(traffic))

# Standardize categorical values
for col in ["road_type", "crossing_quality"]:
    traffic[col] = traffic[col].str.strip().str.title()

traffic["zone_id"] = traffic["zone_id"].str.strip().str.upper()


# ==========================================
# 3. MISSING VALUE IMPUTATION COMPARISON
# ==========================================

numeric_cols = [
    "pedestrian_volume",
    "average_speed",
    "street_lighting_pct",
    "vehicle_volume",
    "red_light_violations",
    "speeding_violations"
]

train_data, test_data = train_test_split(
    traffic[numeric_cols],
    test_size=0.2,
    random_state=ROLL_NO
)

imputers = {
    "Mean": SimpleImputer(strategy="mean"),
    "Median": SimpleImputer(strategy="median"),
    "KNN": KNNImputer(n_neighbors=5),
    "Regression": IterativeImputer(
        estimator=BayesianRidge(),
        max_iter=10,
        random_state=ROLL_NO
    )
}

print("\nMISSING VALUE IMPUTATION COMPARISON")

imputation_results = []

for name, imputer in imputers.items():

    imputer.fit(train_data)
    transformed = imputer.transform(test_data)

    remaining = np.isnan(transformed).sum()

    imputation_results.append({
        "Method": name,
        "Remaining Missing Values": remaining
    })

    print(name, "- Remaining missing values:", remaining)

# Use median imputation for the final cleaned dataset
cleaned = traffic.copy()

for col in numeric_cols:
    cleaned[col] = cleaned[col].fillna(
        cleaned[col].median()
    )

# Camera missing values are structural, not numerical.
# No installed camera means "Not Installed".

cleaned.loc[
    ~cleaned["itms_installed"],
    "camera_type"
] = "Not Installed"

# Handle any genuinely missing camera type after installation
installed_mask = cleaned["itms_installed"]

if cleaned.loc[installed_mask, "camera_type"].isnull().any():
    mode = cleaned.loc[installed_mask, "camera_type"].mode()
    fill_value = mode.iloc[0] if not mode.empty else "Unknown Camera"

    cleaned.loc[installed_mask, "camera_type"] = (
        cleaned.loc[installed_mask, "camera_type"].fillna(fill_value)
    )

print("\nMISSING NUMERICAL VALUES AFTER CLEANING:")
print(cleaned[numeric_cols].isnull().sum().sum())

print(
    "Installation dates not applicable:",
    cleaned["installation_date"].isnull().sum()
)


# ==========================================
# 4. OUTLIER DETECTION: Z-SCORE AND IQR
# ==========================================

x = cleaned["total_accidents"]

# Z-score
z_score = ((x - x.mean()) / x.std()).abs()
z_outliers = z_score > 3

# IQR fences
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

# Retain genuine high-accident observations.
# Such records are important for road-safety analysis.


# ==========================================
# 5. NOISE SMOOTHING USING BINNING
# ==========================================

cleaned["speed_bin"] = pd.cut(
    cleaned["average_speed"],
    bins=5
)

cleaned["smoothed_speed"] = (
    cleaned.groupby(
        "speed_bin", observed=False
    )["average_speed"].transform("mean")
)

print("\nNOISE SMOOTHING COMPLETED")

print(
    cleaned[
        ["average_speed", "speed_bin", "smoothed_speed"]
    ].head()
)


# ==========================================
# 6. MULTI-SOURCE DATA INTEGRATION
# ==========================================

# Rename supporting source columns to preserve
# original observations for conflict auditing.

metadata_source = metadata.rename(
    columns={
        "zone_id": "zone_id_source",
        "road_type": "road_type_source",
        "street_lighting_pct": "lighting_source",
        "crossing_quality": "crossing_quality_source"
    }
)

camera_source = camera.rename(
    columns={
        "camera_type": "camera_type_source",
        "installation_date": "installation_date_source",
        "itms_planned": "itms_planned_source"
    }
)

camera_source["installation_date_source"] = pd.to_datetime(
    camera_source["installation_date_source"],
    errors="coerce"
)

integrated = cleaned.merge(
    metadata_source,
    on="intersection_id",
    how="left",
    validate="many_to_one"
)

integrated = integrated.merge(
    camera_source,
    on="intersection_id",
    how="left",
    validate="many_to_one"
)

print("\nDATA INTEGRATION COMPLETED")
print("Integrated dataset shape:", integrated.shape)


# ==========================================
# 7. CONFLICT RESOLUTION AND VERACITY
# ==========================================

zone_conflicts = (
    integrated["zone_id"] != integrated["zone_id_source"]
).sum()

road_conflicts = (
    integrated["road_type"] != integrated["road_type_source"]
).sum()

installation_conflicts = (
    integrated["itms_installed"]
    != integrated["itms_planned_source"]
).sum()

print("\nSOURCE CONFLICT AUDIT")
print("Zone conflicts:", zone_conflicts)
print("Road type conflicts:", road_conflicts)
print("ITMS installation conflicts:", installation_conflicts)

# Keep the original record values where they are valid.
# Supporting sources are preserved for verification.


# ==========================================
# 8. PEARSON CORRELATION REDUNDANCY TEST
# ==========================================

corr_cols = [
    "pedestrian_volume",
    "vehicle_volume",
    "average_speed",
    "red_light_violations",
    "speeding_violations",
    "pedestrian_accidents",
    "cyclist_accidents",
    "total_accidents",
    "fatalities"
]

corr = integrated[corr_cols].corr()

print("\nPEARSON CORRELATION MATRIX")
display(corr.round(2))

print("\nSTRONGLY CORRELATED VARIABLE PAIRS")

for i in range(len(corr_cols)):
    for j in range(i + 1, len(corr_cols)):

        value = corr.iloc[i, j]

        if abs(value) > 0.8:
            print(
                corr_cols[i],
                "and",
                corr_cols[j],
                "Correlation:",
                round(value, 3)
            )


# ==========================================
# 9. CHI-SQUARE TEST
# ==========================================

integrated["accident_category"] = np.where(
    integrated["total_accidents"] >= 4,
    "Higher",
    "Lower"
)

contingency = pd.crosstab(
    integrated["crossing_quality"],
    integrated["accident_category"]
)

chi2, p_value, dof, expected = chi2_contingency(
    contingency
)

print("\nCHI-SQUARE TEST")
print("Crossing Quality vs Accident Category")
display(contingency)

print("Chi-square value:", round(chi2, 3))
print("P-value:", round(p_value, 4))

if p_value < 0.05:
    print("Result: Significant association")
else:
    print("Result: No significant association")


# ==========================================
# 10. LEAKAGE-FREE MACHINE LEARNING PIPELINE
# ==========================================

# Use original data with missing feature values.
# The pipeline will learn imputation and scaling
# from training data only.

model_data = traffic.copy()

model_data.loc[
    ~model_data["itms_installed"],
    "camera_type"
] = "Not Installed"

# Define a fixed high-accident threshold.
# DO NOT use accident outcome columns as input features.

y = (
    model_data["total_accidents"] >= 4
).astype(int)

numeric_features = [
    "month_index",
    "pedestrian_volume",
    "vehicle_volume",
    "average_speed",
    "red_light_violations",
    "speeding_violations",
    "street_lighting_pct",
    "itms_installed"
]

categorical_features = [
    "zone_id",
    "road_type",
    "crossing_quality",
    "camera_type"
]

X = model_data[
    numeric_features + categorical_features
]

# Group split: keep the same intersection
# out of both training and testing datasets.

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=ROLL_NO
)

train_idx, test_idx = next(
    splitter.split(
        X,
        y,
        groups=model_data["intersection_id"]
    )
)

X_train = X.iloc[train_idx]
X_test = X.iloc[test_idx]

y_train = y.iloc[train_idx]
y_test = y.iloc[test_idx]

# Numerical processing
num_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

# Categorical processing
cat_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("numerical", num_pipeline, numeric_features),
    ("categorical", cat_pipeline, categorical_features)
])

model = Pipeline([
    ("preprocessing", preprocessor),
    ("classifier", LogisticRegression(max_iter=1000))
])

model.fit(X_train, y_train)

accuracy = model.score(X_test, y_test)

print("\nLEAKAGE-FREE PIPELINE")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print(
    "Training intersections:",
    model_data.iloc[train_idx]["intersection_id"].nunique()
)
print(
    "Testing intersections:",
    model_data.iloc[test_idx]["intersection_id"].nunique()
)
print("Model accuracy:", round(accuracy * 100, 2), "%")


# ==========================================
# 11. SAVE PROCESSED DATASETS
# ==========================================

cleaned.to_csv(
    PROCESSED / "cleaned_traffic_records.csv",
    index=False
)

integrated.to_csv(
    PROCESSED / "integrated_traffic_records.csv",
    index=False
)

pd.DataFrame(imputation_results).to_csv(
    PROCESSED / "imputation_comparison.csv",
    index=False
)

print("\n" + "=" * 50)
print("DATA PREPROCESSING COMPLETED SUCCESSFULLY!")
print("=" * 50)

print("Cleaned dataset saved.")
print("Integrated dataset saved.")
print("Imputation comparison saved.")



# -------- Code Cell --------

import pandas as pd
import numpy as np
from pathlib import Path

from sklearn.preprocessing import RobustScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, r2_score

# ==========================================
# 1. LOAD INTEGRATED DATASET
# ==========================================

ROLL_NO = 12413026

BASE = Path("Assignment_2_ITMS_Pedestrian_Safety")
PROCESSED = BASE / "data" / "processed"

df = pd.read_csv(
    PROCESSED / "integrated_traffic_records.csv"
)

print("Dataset Loaded:", df.shape)


# ==========================================
# 2. ROBUST NORMALIZATION
# ==========================================

features = [
    "pedestrian_volume",
    "vehicle_volume",
    "average_speed",
    "red_light_violations",
    "speeding_violations",
    "street_lighting_pct",
    "month_index"
]

scaler = RobustScaler()

scaled_data = scaler.fit_transform(df[features])

print("\n1. ROBUST NORMALIZATION")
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
    "Information retained:",
    round(pca.explained_variance_ratio_.sum() * 100, 2),
    "%"
)


# ==========================================
# 4. K-MEANS CLUSTERING
# ==========================================

kmeans = KMeans(
    n_clusters=3,
    random_state=ROLL_NO,
    n_init=10
)

df["cluster"] = kmeans.fit_predict(scaled_data)

print("\n3. K-MEANS CLUSTERING")
print("Intersection-month records in each cluster:")
print(df["cluster"].value_counts().sort_index())


# ==========================================
# 5. LINEAR REGRESSION
# ==========================================

regression_features = [
    "pedestrian_volume",
    "vehicle_volume",
    "average_speed",
    "red_light_violations",
    "speeding_violations",
    "street_lighting_pct"
]

X = df[regression_features]
y = df["total_accidents"]

# Split by intersection to prevent overlap
# between training and testing intersections.

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.20,
    random_state=ROLL_NO
)

train_idx, test_idx = next(
    splitter.split(
        X, y,
        groups=df["intersection_id"]
    )
)

X_train = X.iloc[train_idx]
X_test = X.iloc[test_idx]

y_train = y.iloc[train_idx]
y_test = y.iloc[test_idx]

regression = LinearRegression()

regression.fit(X_train, y_train)

predictions = regression.predict(X_test)

print("\n4. LINEAR REGRESSION")
print("R2 Score:", round(r2_score(y_test, predictions), 3))
print(
    "Mean Absolute Error:",
    round(mean_absolute_error(y_test, predictions), 2)
)


# ==========================================
# 6. STRATIFIED SAMPLING
# ==========================================

sampled_df = (
    df.groupby("itms_installed", group_keys=False)
      .sample(frac=0.20, random_state=ROLL_NO)
)

print("\n5. STRATIFIED SAMPLING")
print("Original records:", len(df))
print("Sampled records:", len(sampled_df))

print("\nOriginal ITMS distribution:")
print(df["itms_installed"].value_counts(normalize=True).round(3))

print("\nSample ITMS distribution:")
print(sampled_df["itms_installed"].value_counts(normalize=True).round(3))


# ==========================================
# 7. SUPERVISED DISCRETIZATION
# ==========================================

# Convert accident counts into two categories.

df["accident_category"] = np.where(
    df["total_accidents"] >= 4,
    "Higher",
    "Lower"
)

tree = DecisionTreeClassifier(
    max_leaf_nodes=4,
    min_samples_leaf=30,
    random_state=ROLL_NO
)

tree.fit(
    df[["average_speed"]],
    df["accident_category"]
)

thresholds = sorted([
    value for value in tree.tree_.threshold
    if value != -2
])

bins = [-np.inf] + thresholds + [np.inf]

labels = [
    f"Speed_Category_{i+1}"
    for i in range(len(bins) - 1)
]

df["speed_category"] = pd.cut(
    df["average_speed"],
    bins=bins,
    labels=labels
)

print("\n6. SUPERVISED DISCRETIZATION")
print("Decision tree thresholds:", np.round(thresholds, 2))
print(df["speed_category"].value_counts().sort_index())


# ==========================================
# 8. OLAP OPERATIONS
# ==========================================

# ROLL-UP: Zone-level summary
roll_up = df.groupby("zone_id").agg(
    total_accidents=("total_accidents", "sum"),
    pedestrian_accidents=("pedestrian_accidents", "sum"),
    average_speed=("average_speed", "mean")
).round(2)

print("\n7. OLAP - ROLL-UP")
display(roll_up)


# DRILL-DOWN: Zone, road type and ITMS
drill_down = df.groupby(
    ["zone_id", "road_type", "itms_installed"]
).agg(
    total_accidents=("total_accidents", "sum"),
    average_speed=("average_speed", "mean")
).round(2)

print("\n8. OLAP - DRILL-DOWN")
display(drill_down)


# SLICE: Select one zone
slice_data = df[df["zone_id"] == "Z01"]

print("\n9. OLAP - SLICE (Zone Z01)")
display(
    slice_data.groupby("itms_installed")["total_accidents"]
    .sum().to_frame("Total Accidents")
)


# DICE: Select specific zones and road types
dice_data = df[
    (df["zone_id"].isin(["Z01", "Z03"])) &
    (df["road_type"].isin(["Main Road", "Market Road"]))
]

print("\n10. OLAP - DICE")
display(
    dice_data.groupby(["zone_id", "road_type"])[
        "total_accidents"
    ].sum().to_frame("Total Accidents")
)


# PIVOT: Compare ITMS status across zones
pivot_data = pd.pivot_table(
    df,
    index="zone_id",
    columns="itms_installed",
    values="total_accidents",
    aggfunc="sum",
    fill_value=0
)

print("\n11. OLAP - PIVOT")
display(pivot_data)


# ==========================================
# 9. SAVE REDUCED DATASETS
# ==========================================

reduced_df = pd.DataFrame({
    "intersection_id": df["intersection_id"],
    "month": df["month"],
    "PCA_1": pca_data[:, 0],
    "PCA_2": pca_data[:, 1],
    "cluster": df["cluster"],
    "speed_category": df["speed_category"],
    "accident_category": df["accident_category"]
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
# 1. LOAD DATASET
# ==========================================

BASE = Path("Assignment_2_ITMS_Pedestrian_Safety")
PROCESSED = BASE / "data" / "processed"
FIGURES = BASE / "outputs" / "figures"

FIGURES.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    PROCESSED / "integrated_traffic_records.csv"
)

df["month"] = pd.to_datetime(df["month"])

# Calculate pedestrian accident rate
# per 10,000 pedestrians

df["pedestrian_accident_rate"] = (
    df["pedestrian_accidents"]
    / df["pedestrian_volume"].replace(0, np.nan)
    * 10000
)

print("DATASET LOADED:", df.shape)


# ==========================================
# 2. PEARSON CORRELATION TEST
# ==========================================

correlation_data = df[
    ["average_speed", "pedestrian_accident_rate"]
].dropna()

r, p = pearsonr(
    correlation_data["average_speed"],
    correlation_data["pedestrian_accident_rate"]
)

print("\n1. PEARSON CORRELATION TEST")

print("H0: No linear correlation exists.")
print("H1: A linear correlation exists.")

print("Correlation coefficient:", round(r, 3))
print("P-value:", f"{p:.6g}")

if p < 0.05:
    print("Result: Significant correlation")
else:
    print("Result: No statistically significant correlation")


# ==========================================
# 3. ONE-WAY ANOVA
# ==========================================

road_types = sorted(df["road_type"].dropna().unique())

groups = [
    df.loc[
        df["road_type"] == road,
        "pedestrian_accident_rate"
    ].dropna()
    for road in road_types
]

f_stat, anova_p = f_oneway(*groups)

print("\n2. ONE-WAY ANOVA")

print("H0: Average pedestrian accident rate is equal across road types.")
print("H1: At least one road type has a different average rate.")

print("F-statistic:", round(f_stat, 3))
print("P-value:", f"{anova_p:.6g}")

if anova_p < 0.05:
    print("Result: Significant difference exists.")
else:
    print("Result: No significant difference found.")


# ==========================================
# 4. ITMS STATUS COMPARISON
# ==========================================

itms_summary = df.groupby("itms_installed").agg(
    total_accidents=("pedestrian_accidents", "sum"),
    pedestrian_volume=("pedestrian_volume", "sum")
)

itms_summary["rate_per_10000"] = (
    itms_summary["total_accidents"]
    / itms_summary["pedestrian_volume"]
    * 10000
)

print("\n3. ITMS STATUS COMPARISON")
display(itms_summary.round(3))


# ==========================================
# 5. CHART 1 - HISTOGRAM
# ==========================================

plt.figure(figsize=(7, 5))

plt.hist(
    df["pedestrian_accidents"],
    bins=15,
    edgecolor="black"
)

plt.title("Distribution of Pedestrian Accidents")
plt.xlabel("Pedestrian Accidents")
plt.ylabel("Number of Observations")
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()

plt.savefig(FIGURES / "01_histogram.png", dpi=300)
plt.show()


# ==========================================
# 6. CHART 2 - ECDF
# ==========================================

values = np.sort(df["average_speed"].dropna())

ecdf = np.arange(1, len(values) + 1) / len(values)

plt.figure(figsize=(7, 5))

plt.plot(values, ecdf, linewidth=2)

plt.title("ECDF of Average Vehicle Speed")
plt.xlabel("Average Speed")
plt.ylabel("Cumulative Proportion")
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(FIGURES / "02_ecdf.png", dpi=300)
plt.show()


# ==========================================
# 7. CHART 3 - BOX PLOT
# ==========================================

box_data = [
    df.loc[
        df["itms_installed"] == status,
        "pedestrian_accident_rate"
    ].dropna()
    for status in [False, True]
]

plt.figure(figsize=(7, 5))

plt.boxplot(
    box_data,
    tick_labels=["Not Installed", "Installed"]
)

plt.title("Pedestrian Accident Rate by ITMS Status")
plt.xlabel("ITMS Status")
plt.ylabel("Accident Rate per 10,000 Pedestrians")
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()

plt.savefig(FIGURES / "03_boxplot.png", dpi=300)
plt.show()


# ==========================================
# 8. CHART 4 - VIOLIN PLOT
# ==========================================

violin_data = [
    df.loc[
        df["road_type"] == road,
        "pedestrian_accident_rate"
    ].dropna()
    for road in road_types
]

plt.figure(figsize=(9, 5))

plt.violinplot(
    violin_data,
    showmedians=True
)

plt.xticks(
    range(1, len(road_types) + 1),
    road_types,
    rotation=15
)

plt.title("Accident Rate Distribution Across Road Types")
plt.xlabel("Road Type")
plt.ylabel("Accident Rate per 10,000 Pedestrians")
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()

plt.savefig(FIGURES / "04_violinplot.png", dpi=300)
plt.show()


# ==========================================
# 9. CHART 5 - CORRELATION HEATMAP
# ==========================================

corr_cols = [
    "pedestrian_volume",
    "vehicle_volume",
    "average_speed",
    "red_light_violations",
    "speeding_violations",
    "pedestrian_accidents",
    "cyclist_accidents",
    "total_accidents",
    "fatalities"
]

corr = df[corr_cols].corr()

plt.figure(figsize=(10, 7))

plt.imshow(
    corr,
    cmap="coolwarm",
    vmin=-1,
    vmax=1
)

plt.colorbar(label="Correlation")

plt.xticks(
    range(len(corr_cols)),
    corr_cols,
    rotation=65,
    ha="right"
)

plt.yticks(range(len(corr_cols)), corr_cols)

for i in range(len(corr_cols)):
    for j in range(len(corr_cols)):
        plt.text(
            j, i,
            round(corr.iloc[i, j], 2),
            ha="center",
            va="center",
            fontsize=7
        )

plt.title("Traffic Safety Correlation Heatmap")
plt.tight_layout()

plt.savefig(FIGURES / "05_correlation_heatmap.png", dpi=300)
plt.show()


# ==========================================
# 10. CHART 6 - STRATIFICATION
# ==========================================

road_summary = df.groupby(
    ["road_type", "itms_installed"]
).agg(
    accidents=("pedestrian_accidents", "sum"),
    pedestrians=("pedestrian_volume", "sum")
)

road_summary["rate"] = (
    road_summary["accidents"]
    / road_summary["pedestrians"]
    * 10000
)

road_pivot = road_summary["rate"].unstack()

road_pivot.plot(
    kind="bar",
    figsize=(9, 5)
)

plt.title("Accident Rate by Road Type and ITMS Status")
plt.xlabel("Road Type")
plt.ylabel("Accidents per 10,000 Pedestrians")
plt.xticks(rotation=15)
plt.legend(title="ITMS Installed")
plt.tight_layout()

plt.savefig(FIGURES / "06_stratification.png", dpi=300)
plt.show()


# ==========================================
# 11. CHART 7 - MONTHLY ACCIDENT TREND
# ==========================================

monthly = df.groupby(
    ["month", "itms_installed"]
).agg(
    accidents=("pedestrian_accidents", "sum"),
    pedestrians=("pedestrian_volume", "sum")
).reset_index()

monthly["rate"] = (
    monthly["accidents"]
    / monthly["pedestrians"]
    * 10000
)

monthly_pivot = monthly.pivot(
    index="month",
    columns="itms_installed",
    values="rate"
)

monthly_pivot.columns = [
    "Not Installed" if x is False else "Installed"
    for x in monthly_pivot.columns
]

plt.figure(figsize=(11, 5))

for column in monthly_pivot.columns:
    plt.plot(
        monthly_pivot.index,
        monthly_pivot[column],
        label=column
    )

plt.title("Monthly Pedestrian Accident Rate")
plt.xlabel("Month")
plt.ylabel("Accidents per 10,000 Pedestrians")
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(FIGURES / "07_monthly_trend.png", dpi=300)
plt.show()


# ==========================================
# 12. EXECUTIVE DASHBOARD
# ==========================================

fig, axes = plt.subplots(2, 3, figsize=(17, 10))

fig.suptitle(
    "ITMS AND PEDESTRIAN SAFETY ANALYTICS DASHBOARD",
    fontsize=17,
    fontweight="bold"
)

# Panel 1: Accidents by ITMS status
status_counts = df.groupby("itms_installed")[
    "pedestrian_accidents"
].sum()

axes[0, 0].bar(
    ["Not Installed", "Installed"],
    [
        status_counts.get(False, 0),
        status_counts.get(True, 0)
    ]
)

axes[0, 0].set_title("Total Pedestrian Accidents")
axes[0, 0].set_ylabel("Accident Count")

# Panel 2: Average speed distribution
axes[0, 1].hist(
    df["average_speed"],
    bins=20,
    edgecolor="black"
)

axes[0, 1].set_title("Vehicle Speed Distribution")
axes[0, 1].set_xlabel("Average Speed")

# Panel 3: Accident rate by road type
road_rates = (
    df.groupby("road_type").agg(
        accidents=("pedestrian_accidents", "sum"),
        pedestrians=("pedestrian_volume", "sum")
    )
)

road_rates["rate"] = (
    road_rates["accidents"]
    / road_rates["pedestrians"]
    * 10000
)

axes[0, 2].bar(
    road_rates.index,
    road_rates["rate"]
)

axes[0, 2].set_title("Accident Rate by Road Type")
axes[0, 2].tick_params(axis="x", rotation=20)

# Panel 4: Box plot
axes[1, 0].boxplot(
    box_data,
    tick_labels=["Not Installed", "Installed"]
)

axes[1, 0].set_title("Accident Rate by ITMS Status")
axes[1, 0].set_ylabel("Rate per 10,000")

# Panel 5: Monthly trend
for column in monthly_pivot.columns:
    axes[1, 1].plot(
        monthly_pivot.index,
        monthly_pivot[column],
        label=column
    )

axes[1, 1].set_title("Monthly Accident Rate")
axes[1, 1].tick_params(axis="x", rotation=25)
axes[1, 1].legend(fontsize=8)

# Panel 6: Correlation heatmap
axes[1, 2].imshow(
    corr,
    cmap="coolwarm",
    vmin=-1,
    vmax=1
)

axes[1, 2].set_title("Correlation Heatmap")
axes[1, 2].set_xticks(range(len(corr_cols)))
axes[1, 2].set_xticklabels(
    corr_cols,
    rotation=90,
    fontsize=6
)

axes[1, 2].set_yticks(range(len(corr_cols)))
axes[1, 2].set_yticklabels(corr_cols, fontsize=6)

for i in range(len(corr_cols)):
    for j in range(len(corr_cols)):
        axes[1, 2].text(
            j, i,
            round(corr.iloc[i, j], 1),
            ha="center",
            va="center",
            fontsize=6
        )

for ax in axes.flat:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.15)

fig.tight_layout(rect=[0, 0, 1, 0.95])

fig.savefig(
    FIGURES / "08_executive_dashboard.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ==========================================
# 13. SAVE STATISTICAL RESULTS
# ==========================================

results = pd.DataFrame({
    "Test": [
        "Pearson Correlation",
        "One-Way ANOVA"
    ],
    "Statistic": [
        r,
        f_stat
    ],
    "P_Value": [
        p,
        anova_p
    ]
})

results.to_csv(
    PROCESSED / "statistical_results.csv",
    index=False
)

print("\n" + "=" * 55)
print("STATISTICAL ANALYSIS COMPLETED!")
print("=" * 55)

print("Pearson correlation:", round(r, 3))
print("Pearson p-value:", f"{p:.6g}")
print("ANOVA statistic:", round(f_stat, 3))
print("ANOVA p-value:", f"{anova_p:.6g}")

print("\nTotal charts generated:", len(list(FIGURES.glob("*.png"))))
print("Charts saved in:", FIGURES.resolve())
print("Executive dashboard generated successfully!")



# -------- Code Cell --------

import pandas as pd
import numpy as np
from pathlib import Path
from scipy.stats import chi2_contingency
from sklearn.preprocessing import RobustScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import mean_absolute_error, r2_score

BASE = Path("Assignment_2_ITMS_Pedestrian_Safety")
PROCESSED = BASE / "data" / "processed"
FIGURES = BASE / "outputs" / "figures"

df = pd.read_csv(PROCESSED / "integrated_traffic_records.csv")
reduced = pd.read_csv(PROCESSED / "reduced_dataset.csv")
transformed = pd.read_csv(PROCESSED / "transformed_dataset.csv")
stats = pd.read_csv(PROCESSED / "statistical_results.csv")

# 1. Overall summary
print("=" * 55)
print("ASSIGNMENT 2 - FINAL RESULTS")
print("=" * 55)

print("Total records:", len(df))
print("Intersections:", df["intersection_id"].nunique())
print("Zones:", df["zone_id"].nunique())

# 2. Accident rate by ITMS status
status = df.groupby("itms_installed").agg(
    accidents=("pedestrian_accidents", "sum"),
    pedestrians=("pedestrian_volume", "sum")
)

status["rate_per_10000"] = (
    status["accidents"] / status["pedestrians"] * 10000
)

print("\nITMS STATUS COMPARISON")
display(status.round(3))

# 3. Road-wise comparison
road = df.groupby("road_type").agg(
    accidents=("pedestrian_accidents", "sum"),
    pedestrians=("pedestrian_volume", "sum")
)

road["rate_per_10000"] = (
    road["accidents"] / road["pedestrians"] * 10000
)

print("\nROAD TYPE ANALYSIS")
display(road.round(3))

# 4. Statistical results
print("\nSTATISTICAL TESTS")
display(stats.round(6))

# 5. Chi-square test
table = pd.crosstab(
    df["crossing_quality"],
    df["accident_category"]
)

chi2, chi_p, _, _ = chi2_contingency(table)

print("\nCHI-SQUARE TEST")
print("Statistic:", round(chi2, 3))
print("P-value:", f"{chi_p:.6g}")

# 6. PCA explained variance
features = [
    "pedestrian_volume", "vehicle_volume", "average_speed",
    "red_light_violations", "speeding_violations",
    "street_lighting_pct", "month_index"
]

scaled = RobustScaler().fit_transform(df[features])
pca = PCA(n_components=2)
pca.fit_transform(scaled)

pca_variance = pca.explained_variance_ratio_.sum() * 100

print("\nPCA INFORMATION RETAINED:", round(pca_variance, 2), "%")

# 7. K-means cluster counts
print("\nCLUSTER DISTRIBUTION")
display(transformed["cluster"].value_counts().sort_index())

# 8. Regression metrics
reg_features = [
    "pedestrian_volume", "vehicle_volume", "average_speed",
    "red_light_violations", "speeding_violations",
    "street_lighting_pct"
]

X = transformed[reg_features]
y = transformed["total_accidents"]

splitter = GroupShuffleSplit(
    n_splits=1, test_size=0.20, random_state=12413026
)

train_idx, test_idx = next(
    splitter.split(X, y, groups=transformed["intersection_id"])
)

model = LinearRegression()
model.fit(X.iloc[train_idx], y.iloc[train_idx])

predictions = model.predict(X.iloc[test_idx])

print("\nREGRESSION RESULTS")
print("R2:", round(r2_score(y.iloc[test_idx], predictions), 3))
print("MAE:", round(mean_absolute_error(y.iloc[test_idx], predictions), 3))

# 9. Generated charts
charts = sorted(FIGURES.glob("*.png"))

print("\nGENERATED CHARTS")
for chart in charts:
    print("-", chart.name)

print("\nTotal charts:", len(charts))

# 10. Save final results
output = BASE / "final_results.txt"

with open(output, "w") as f:
    f.write("ASSIGNMENT 2: ITMS AND PEDESTRIAN SAFETY\n")
    f.write("Student: Ranveer\nRoll Number: 12413026\n\n")
    f.write(f"Total records: {len(df)}\n")
    f.write(f"Intersections: {df['intersection_id'].nunique()}\n")
    f.write(f"Zones: {df['zone_id'].nunique()}\n\n")

    f.write("ITMS STATUS COMPARISON\n")
    f.write(status.round(3).to_string())
    f.write("\n\nROAD TYPE ANALYSIS\n")
    f.write(road.round(3).to_string())

    f.write("\n\nSTATISTICAL TESTS\n")
    f.write(stats.round(6).to_string(index=False))

    f.write(f"\n\nChi-square statistic: {chi2:.4f}\n")
    f.write(f"Chi-square p-value: {chi_p:.8g}\n")
    f.write(f"PCA variance retained: {pca_variance:.2f}%\n")

    f.write(f"\nRegression R2: {r2_score(y.iloc[test_idx], predictions):.4f}\n")
    f.write(f"Regression MAE: {mean_absolute_error(y.iloc[test_idx], predictions):.4f}\n")

    f.write(f"\nTotal charts: {len(charts)}\n")

print("\nFINAL RESULTS SAVED:", output)
print("ASSIGNMENT 2 ANALYSIS COMPLETED!")



# -------- Code Cell --------


