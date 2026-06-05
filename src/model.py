import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import joblib
import os
import re

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, ConfusionMatrixDisplay)

os.makedirs('outputs', exist_ok=True)
os.makedirs('models', exist_ok=True)

# load cleaned dataset
df = pd.read_csv('data/processed/emotions_clean.csv')
print(f"Dataset loaded: {len(df)} rows")
print(f"\nClass distribution:")
print(df['sentiment'].value_counts())

# basic text cleaning before vectorising
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'[^a-z\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

df['clean_text'] = df['text'].apply(clean_text)

# split into train and test sets
X_train, X_test, y_train, y_test = train_test_split(
    df['clean_text'], df['sentiment'],
    test_size=0.2, random_state=42, stratify=df['sentiment']
)

print(f"\nTraining set: {len(X_train)} rows")
print(f"Test set: {len(X_test)} rows")

# TF-IDF vectorisation
# ngram_range=(1,2) considers word pairs as well as single words
# min_df=2 ignores words that appear only once
vectorizer = TfidfVectorizer(
    max_features=5000,
    stop_words='english',
    ngram_range=(1, 2),
    min_df=2
)
X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

print(f"\nTF-IDF matrix shape: {X_train_tfidf.shape}")

# train model 1: logistic regression
print("\nTraining Logistic Regression")
lr_model = LogisticRegression(max_iter=1000, random_state=42)
lr_model.fit(X_train_tfidf, y_train)
lr_preds = lr_model.predict(X_test_tfidf)
lr_accuracy = accuracy_score(y_test, lr_preds)
print(f"Logistic Regression Accuracy: {lr_accuracy:.4f}")
print(classification_report(y_test, lr_preds))

# train model 2: random forest
print("\nTraining Random Forest")
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X_train_tfidf, y_train)
rf_preds = rf_model.predict(X_test_tfidf)
rf_accuracy = accuracy_score(y_test, rf_preds)
print(f"Random Forest Accuracy: {rf_accuracy:.4f}")
print(classification_report(y_test, rf_preds))

# confusion matrix for both models
print("\nGenerating confusion matrices...")
classes = ['happy', 'sad', 'angry', 'fearful']
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

for ax, preds, title in zip(axes,
                             [lr_preds, rf_preds],
                             ['Logistic Regression', 'Random Forest']):
    cm = confusion_matrix(y_test, preds, labels=classes)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=classes)
    disp.plot(ax=ax, colorbar=False, cmap='Blues')
    ax.set_title(title, fontsize=13, fontweight='bold')

plt.tight_layout()
plt.savefig('outputs/confusion_matrices.png', dpi=150)
plt.close()
print("Saved: outputs/confusion_matrices.png")

# model comparison bar chart
print("Generating model comparison chart...")
models = ['Logistic Regression', 'Random Forest']
accuracies = [lr_accuracy, rf_accuracy]

plt.figure(figsize=(8, 5))
bars = plt.bar(models, accuracies, color=['#2196F3', '#FF9800'], edgecolor='white')
plt.title('Model Accuracy Comparison', fontsize=14, fontweight='bold')
plt.ylabel('Accuracy')
plt.ylim(0.5, 1.0)
for bar, acc in zip(bars, accuracies):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.005,
             f'{acc:.4f}', ha='center', fontsize=11)
plt.tight_layout()
plt.savefig('outputs/model_comparison.png', dpi=150)
plt.close()
print("Saved: outputs/model_comparison.png")

# save the better performing model and vectorizer
print("\nSaving best model...")
if lr_accuracy >= rf_accuracy:
    best_model = lr_model
    best_name = "Logistic Regression"
else:
    best_model = rf_model
    best_name = "Random Forest"

joblib.dump(best_model, 'models/best_model.pkl')
joblib.dump(vectorizer, 'models/vectorizer.pkl')
print(f"Best model: {best_name} ({max(lr_accuracy, rf_accuracy):.4f} accuracy)")
print("Saved: models/best_model.pkl")
print("Saved: models/vectorizer.pkl")

# quick test on sample sentences
test_sentences = [
     "I felt overjoyed when I opened my birthday presents this morning",
     "I felt heartbroken when my best friend stopped talking to me",
     "I felt furious when someone copied my work and took the credit",
     "I felt terrified walking home alone in the dark",
     "I felt ecstatic when I got picked for the school play",
     "I felt devastated when I failed my test after studying so hard",
     "I felt absolutely furious when I was blamed for something I didn't do",
     "I felt scared and shaky before my big performance",
]


print("\nQuick model test:")
for sentence in test_sentences:
    cleaned = clean_text(sentence)
    vectorised = vectorizer.transform([cleaned])
    prediction = best_model.predict(vectorised)[0]
    confidence = best_model.predict_proba(vectorised).max()
    print(f"  '{sentence}' → {prediction} ({confidence:.0%} confident)")


    