import pandas as pd
from sklearn.linear_model import LogisticRegression
import pickle

# Sample dataset
data = {
    "income": [25000, 40000, 60000, 20000, 80000, 50000],
    "credit_score": [550, 650, 720, 500, 780, 690],
    "loan_amount": [100000, 200000, 150000, 80000, 300000, 180000],
    "approved": [0, 1, 1, 0, 1, 1]
}

df = pd.DataFrame(data)

X = df[["income", "credit_score", "loan_amount"]]
y = df["approved"]

model = LogisticRegression()
model.fit(X, y)

pickle.dump(model, open("loan_model.pkl", "wb"))

print("Model trained and saved successfully")
