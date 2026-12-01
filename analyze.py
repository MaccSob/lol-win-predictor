import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


df = pd.read_csv("data/features.csv")

features = ["gold_diff", "xp_diff", "level_diff", "cs_diff", "kills_diff", "first_blood"]


print(df.head())
print(df.shape)
print(df.isna().sum())
print(df["patch"].value_counts())
pd.set_option("display.max_columns", None)
df["patch_short"] = df["patch"].str.split(".").str[:2].str.join(".")
print(df["patch_short"].value_counts())
print(df.describe())

df = df.sort_values("played_at")
split = int(len(df)* 0.8)
train = df.iloc[:split]
test = df.iloc[split:]

print(len(train), len(test))
print(train["blue_win"].mean(), test["blue_win"].mean())
print(pd.to_datetime(df["played_at"], unit="ms").agg(["min", "max"]))



X_train = train[features]
y_train = train["blue_win"]
X_test = test[features]
y_test = test["blue_win"]

print("zawsze niebiescy:", accuracy_score(y_test, [1]* len(y_test)))

model = make_pipeline(StandardScaler(), LogisticRegression())
model.fit(X_train, y_train)

pred = model.predict(X_test)
proba = model.predict_proba(X_test)[:, 1]


print("accuracy:", accuracy_score(y_test, pred))
print("roc_auc:", roc_auc_score(y_test, proba))
print(dict(zip(features, model[-1].coef_[0].round(2))))
print(train[features].corr().round(2))
