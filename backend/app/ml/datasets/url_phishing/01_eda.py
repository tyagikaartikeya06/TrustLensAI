
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# =====================================
# 1. LOAD DATASET
# =====================================

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "PhiUSIIL_Phishing_URL_Dataset.csv"

df = pd.read_csv(DATA_PATH)

print("Original Dataset Shape:", df.shape)

# =====================================
# 2. REMOVE DUPLICATE URLS
# =====================================

df_clean = df.drop_duplicates(
    subset=["URL"],
    keep="first"
).copy()

print("Cleaned Dataset Shape:", df_clean.shape)
print("Removed Records:", len(df) - len(df_clean))

# =====================================
# 3. LABEL DISTRIBUTION
# =====================================

print("\nLabel Distribution:")
print(df_clean["label"].value_counts())

print("\nLabel Percentages:")
print(
    (df_clean["label"].value_counts(normalize=True) * 100)
    .round(2)
)

# =====================================
# 4. FEATURE INFORMATION
# =====================================

print("\nDataset Information:")
print(df_clean.info())

print("\nMissing Values:")
print(df_clean.isnull().sum().sum())

print("\nDuplicate URLs Remaining:")
print(df_clean["URL"].duplicated().sum())

# =====================================
# 5. LABEL DISTRIBUTION GRAPH
# =====================================

plt.figure(figsize=(8, 5))

sns.countplot(
    data=df_clean,
    x="label"
)

plt.title("Phishing vs Legitimate URL Distribution")
plt.xlabel("Label (0 = Phishing, 1 = Legitimate)")
plt.ylabel("Number of URLs")

plt.tight_layout()
plt.show()

# =====================================
# 6. URL LENGTH DISTRIBUTION
# =====================================

plt.figure(figsize=(9, 5))

sns.histplot(
    data=df_clean,
    x="URLLength",
    hue="label",
    bins=50,
    kde=True
)

plt.title("URL Length Distribution")
plt.xlabel("URL Length")
plt.ylabel("Frequency")

plt.tight_layout()
plt.show()

# =====================================
# 7. CORRELATION ANALYSIS
# =====================================

numeric_df = df_clean.select_dtypes(
    include=np.number
)

plt.figure(figsize=(20, 16))

sns.heatmap(
    numeric_df.corr(),
    cmap="coolwarm",
    center=0
)

plt.title("Feature Correlation Heatmap")

plt.tight_layout()
plt.show()

print("\nEDA COMPLETED SUCCESSFULLY!")
