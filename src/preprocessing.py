import pandas as pd
import os
from sklearn.model_selection import train_test_split

# load dataset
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

# combine all splits into one dataframe
df = pd.concat([train_df, val_df, test_df], ignore_index=True)

print(f"Total rows: {len(df)}")
print(f"\nRaw label distribution:")
print(df['label'].value_counts())

# map the 6 original emotion labels down to 2 sentiment classes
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

# save cleaned version before adding custom sentences
df[['text', 'sentiment']].to_csv('data/processed/emotions_clean.csv', index=False)
print("\nSaved to data/processed/emotions_clean.csv")

# load custom sentences and append to cleaned dataset
# these are purpose-written child-friendly sentences to improve
# model performance on varied phrasing not in the main dataset
custom_path = 'data/custom/custom_sentences.csv'
if os.path.exists(custom_path):
    custom_df = pd.read_csv(custom_path)
    print(f"\nCustom sentences loaded: {len(custom_df)} rows")
    print(custom_df['sentiment'].value_counts())
    combined_df = pd.concat([df[['text', 'sentiment']], custom_df], ignore_index=True)
    print(f"\nCombined dataset: {len(combined_df)} rows")
else:
    combined_df = df[['text', 'sentiment']]
    print("\nNo custom sentences found, using main dataset only")

# overwrite with combined dataset
combined_df.to_csv('data/processed/emotions_clean.csv', index=False)
print("Saved updated dataset to data/processed/emotions_clean.csv")