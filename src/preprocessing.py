import pandas as pd
from sklearn.model_selection import train_test_split

# Load dataset
print("Loading dataset")

def load_txt(path):
    texts, labels = [], []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if ';' in line:
                text, label = line.rsplit(';', 1)
                texts.append(text)
                labels.append(label)
    return pd.DataFrame({'text': texts, 'label': labels})

train_df = load_txt('data/raw/train.txt')
val_df   = load_txt('data/raw/val.txt')
test_df  = load_txt('data/raw/test.txt')

# Combine all splits
df = pd.concat([train_df, val_df, test_df], ignore_index=True)

print(f"Total rows: {len(df)}")
print(f"\nRaw label distribution:")
print(df['label'].value_counts())

# Map to 3 sentiment classes
sentiment_map = {
    'joy':      'positive',
    'love':     'positive',
    'surprise': 'positive',
    'sadness':  'negative',
    'anger':    'negative',
    'fear':     'negative'
}

df['sentiment'] = df['label'].map(sentiment_map)

print(f"\nSentiment distribution:")
print(df['sentiment'].value_counts())

print(f"\nSample rows:")
print(df[['text', 'sentiment']].sample(10, random_state=42).to_string())

# Save cleaned version
df[['text', 'sentiment']].to_csv('data/processed/emotions_clean.csv', index=False)
print("\nSaved to data/processed/emotions_clean.csv")