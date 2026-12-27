import pandas as pd
from pathlib import Path

p = Path(r"backend/research/claim_verification/fever_original_200_results.csv")
df = pd.read_csv(p)

print("TOTAL ROWS:", len(df))
print("\nCOLUMNS:")
print(df.columns.tolist())

print("\nMISSING VALUES:")
print(df.isna().sum().to_string())

print("\nPREDICTION / LABEL DISTRIBUTIONS:")
for c in df.columns:
    if any(x in c.lower() for x in ["label", "verdict", "predict", "status"]):
        print(f"\n{c}")
        print(df[c].value_counts(dropna=False).to_string())

print("\nLAST 5 ROWS:")
print(df.tail(5).to_string(index=False))
