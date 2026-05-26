import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
from collections import Counter
import re
import os
import numpy as np

# load the cleaned dataset saved from preprocessing.py
df = pd.read_csv('data/processed/emotions_clean.csv')
print(f"Dataset loaded: {len(df)} rows")

# make sure outputs folder exists
os.makedirs('outputs', exist_ok=True)

# class distribution bar chart
# shows how many examples we have per emotion class

print("Generating class distribution chart")
sentiment_counts = df['sentiment'].value_counts()

colors = ['#4CAF50' if s == 'happy' else '#F44336' if s == 'sad' else '#FF9800' if s == 'angry' else '#9C27B0' for s in sentiment_counts.index]

plt.figure(figsize=(8, 5))
bars = plt.bar(sentiment_counts.index, sentiment_counts.values, color=colors, edgecolor='white', linewidth=0.5)
plt.title('Sentiment Class Distribution', fontsize=14, fontweight='bold')
plt.xlabel('Sentiment')
plt.ylabel('Number of Sentences')
for bar, count in zip(bars, sentiment_counts.values):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50, str(count), ha='center', fontsize=11)
plt.tight_layout()
plt.savefig('outputs/class_distribution.png', dpi=150)
plt.close()
print("Saved: outputs/class_distribution.png")

# sentence length distribution
# if one class has much longer sentences it could bias the model
print("Generating sentence length chart")
df['length'] = df['text'].apply(lambda x: len(str(x).split()))

plt.figure(figsize=(10, 5))
colors_map = {'happy': '#4CAF50', 'sad': '#F44336', 'angry': '#FF9800', 'scared': '#9C27B0'}
for sentiment, color in colors_map.items():
    subset = df[df['sentiment'] == sentiment]['length']
    plt.hist(subset, bins=40, alpha=0.5, color=color, label=sentiment.capitalize())
plt.title('Sentence Length Distribution', fontsize=14, fontweight='bold')
plt.xlabel('Number of Words')
plt.ylabel('Frequency')
plt.legend()
plt.tight_layout()
plt.savefig('outputs/sentence_length.png', dpi=150)
plt.close()
print("Saved: outputs/sentence_length.png")

# stopwords to filter out when counting words
# these are common words that appear across all classes equally

stopwords = {'i', 'the', 'a', 'and', 'to', 'of', 'in', 'is', 'it', 'that',
             'was', 'for', 'on', 'are', 'with', 'as', 'at', 'be', 'this',
             'have', 'from', 'or', 'an', 'but', 'not', 'my', 'so', 'if',
             'me', 'do', 'its', 'by', 'more', 'had', 'he', 'she', 'we',
             'they', 'you', 'what', 'when', 'his', 'her', 'been', 'just',
             'feel', 'feeling', 'felt', 'im', 'about', 'like', 'up', 'out',
             'all', 'there', 'their', 'which', 'who', 'would', 'could', 'get'}

def get_top_words(texts, n=15):
    # tokenise each sentence and count word frequencies
    # filtering out stopwords and very short words
    words = []
    for text in texts:
        tokens = re.findall(r'\b[a-z]+\b', str(text).lower())
        words.extend([w for w in tokens if w not in stopwords and len(w) > 2])
    return Counter(words).most_common(n)

# top words per emotion class
# shows which words appear most frequently in each class
print("Generating top words charts")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes = axes.flatten()

for ax, sentiment, color in zip(axes, ['happy', 'sad', 'angry', 'scared'], ['#4CAF50', '#F44336', '#FF9800', '#9C27B0']):
    subset = df[df['sentiment'] == sentiment]['text']
    top_words = get_top_words(subset)
    words, counts = zip(*top_words)
    ax.barh(words[::-1], counts[::-1], color=color, edgecolor='white')
    ax.set_title(f'Top Words — {sentiment.capitalize()}', fontsize=13, fontweight='bold')
    ax.set_xlabel('Frequency')

plt.tight_layout()
plt.savefig('outputs/top_words.png', dpi=150)
plt.close()
print("Saved: outputs/top_words.png")

# print summary stats about the dataset
print("\nEDA complete. Check the outputs/ folder for your charts.")
print("\nSummary statistics:")
print(f"Average sentence length: {df['length'].mean():.1f} words")
print(f"Shortest sentence: {df['length'].min()} words")
print(f"Longest sentence: {df['length'].max()} words")
print(f"\nClass balance:")
print(df['sentiment'].value_counts(normalize=True).map(lambda x: f"{x:.1%}"))

# log-odds chart
# shows words that are distinctively more common in happy vs sad
# filters out neutral words that appear in both classes

print("Generating log-odds distinctive words chart")

def get_word_counts(texts):
    # count every word across all texts in a given class
    counts = Counter()
    for text in texts:
        tokens = re.findall(r'\b[a-z]+\b', str(text).lower())
        counts.update([w for w in tokens if w not in stopwords and len(w) > 2])
    return counts

pos_counts = get_word_counts(df[df['sentiment'] == 'happy']['text'])
neg_counts = get_word_counts(df[df['sentiment'] == 'sad']['text'])

all_words = set(pos_counts.keys()) | set(neg_counts.keys())

# calculate log-odds ratio for each word
# positive log-odds = word leans happy
# negative log-odds = word leans sad
# adding 1 to avoid division by zero 
log_odds = {}
for word in all_words:
    pos = pos_counts.get(word, 0) + 1
    neg = neg_counts.get(word, 0) + 1
    log_odds[word] = np.log(pos / neg)

log_odds_df = pd.DataFrame(list(log_odds.items()), columns=['word', 'log_odds'])

# filter out rare words that appear fewer than 50 times total
# rare words produce extreme log-odds scores that arent meaningful
log_odds_df = log_odds_df[
    (log_odds_df['word'].map(lambda w: pos_counts.get(w, 0) + neg_counts.get(w, 0)) > 50)
]

# take top 15 most happy and top 15 most sad words
top_pos = log_odds_df.nlargest(15, 'log_odds')
top_neg = log_odds_df.nsmallest(15, 'log_odds')
plot_df = pd.concat([top_pos, top_neg]).sort_values('log_odds')

colors = ['#F44336' if x < 0 else '#4CAF50' for x in plot_df['log_odds']]

plt.figure(figsize=(10, 8))
plt.barh(plot_df['word'], plot_df['log_odds'], color=colors, edgecolor='white')
plt.axvline(x=0, color='black', linewidth=0.8, linestyle='--')
plt.title('Most Distinctive Words by Sentiment (Log-Odds)', fontsize=14, fontweight='bold')
plt.xlabel('Log-Odds Ratio (happy → | ← sad)')
plt.tight_layout()
plt.savefig('outputs/log_odds.png', dpi=150)
plt.close()
print("Saved: outputs/log_odds.png")