import json
import os
import pandas as pd
from src.features import extract_features



browse_matches = os.listdir("data/raw/")

rows = []
for name in browse_matches:
    with open(f"data/raw/{name}") as b:
        data = json.load(b)

    features = extract_features(data["match"], data["timeline"])
    features["match_id"] = name [:-5]
    features["patch"] = data["match"]["info"]["gameVersion"]
    features["played_at"] = data["match"]["info"]["gameCreation"]
    rows.append(features)

df = pd.DataFrame(rows)
df.to_csv("data/features.csv", index=False)
print(df.shape)
print(df["blue_win"].mean())
