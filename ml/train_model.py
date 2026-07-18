"""
Trains a classical ML pipeline (TF-IDF + ensemble classifier) to detect
fraudulent job postings -- deliberately NOT a transformer/deep learning model,
so this is architecturally distinct from BERT-based approaches.

Run this once: python ml/train_model.py
Produces: ml/model.joblib  (a few hundred KB -- tiny compared to a 418MB BERT model)
"""
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.pipeline import Pipeline
import joblib

df = pd.read_csv("data/job_postings.csv")
X_train, X_test, y_train, y_test = train_test_split(
    df["text"], df["label"], test_size=0.2, random_state=42, stratify=df["label"]
)

vectorizer = TfidfVectorizer(
    max_features=3000,
    ngram_range=(1, 2),      # unigrams + bigrams capture phrases like "urgent hiring"
    stop_words="english",
    sublinear_tf=True,
)

# Ensemble of 3 distinct classical algorithms -- gives you a genuine
# "model comparison" story for your evaluation/viva.
clf = VotingClassifier(
    estimators=[
        ("logreg", LogisticRegression(max_iter=1000)),
        ("rf", RandomForestClassifier(n_estimators=200, random_state=42)),
        ("nb", MultinomialNB()),
    ],
    voting="soft",   # averages predicted probabilities -> smoother confidence scores
)

pipeline = Pipeline([
    ("tfidf", vectorizer),
    ("clf", clf),
])

pipeline.fit(X_train, y_train)

preds = pipeline.predict(X_test)
print("=== Classification Report ===")
print(classification_report(y_test, preds, target_names=["Real", "Fake"]))
print("=== Confusion Matrix ===")
print(confusion_matrix(y_test, preds))

joblib.dump(pipeline, "ml/model.joblib")
print("\nSaved trained pipeline -> ml/model.joblib")
