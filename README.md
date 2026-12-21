# EmoBot — Sentiment-Driven Drawing Robot
 
By Sabrina | BSc Data Science & AI | UAL CCI
 
An educational game that uses NLP sentiment classification to control a Dobot Magician V2 robot arm. Children read short sentences, guess the emotion, and the robot draws the corresponding letter and performs an expressive movement.
 
<p align="center"><img src="outputs/model_comparison.png" alt="Model accuracy comparison" width="600"></p>
<p align="center"><em>Logistic Regression reached 93% accuracy, slightly ahead of Random Forest.</em></p>

## Why this project matters

Recognising and naming emotions is an important early skill for children, but it can be hard to practise in a way that feels like play. EmoBot turns it into a game: a child reads a sentence, guesses the feeling behind it, and a robot arm draws the answer, turning an abstract idea into something they can watch happen. Behind the game is a text classifier trained on around 20,000 labelled sentences, reaching about 93% accuracy across four emotions (happy, sad, angry and fearful), plus child-friendly sentences I wrote so it copes with the kind of language children actually read.

## Tech Stack
 
- Python
- scikit-learn (Logistic Regression, Random Forest)
- pandas, numpy, matplotlib
- HersheyFonts (letter drawing coordinates)
- pydobot (robot control)
- tkinter (game interface)

## EmoBot Project Structure
 
- **emobot/**
  - **data/**
    - **raw/** — Kaggle "Emotions Dataset for NLP" text files (train, val, test), not included, see Data below
    - **processed/** — Cleaned and combined dataset (`emotions_clean.csv`)
    - **custom/** — Custom child-friendly sentences (`custom_sentences.csv`)
  - **src/**
    - `preprocessing.py` — Loads, cleans and combines the dataset
    - `eda.py` — Generates EDA charts (class distribution, log-odds, etc.)
    - `model.py` — Trains and evaluates Logistic Regression and Random Forest
    - `robot.py` — Robot drawing functions and movement logic
    - `calibrate.py` — Reads live robot coordinates for calibration
    - `test_robot.py` — Standalone script to test individual letter drawings
    - `game.py` — Main game interface (run this to play)
    - `test_hershey.py` — script that translates Hershey Font to coordinates
    - `test_smiley.py` — script that tests the smiley face without doing anything else
  - **models/** — Saved trained model and vectorizer (`.pkl` files)
  - **outputs/** — Saved charts and visualisations (`.png` files)
  - `requirements.txt`
  - `README.md`

  ## Setup
 
1. Clone this repository
2. Create a virtual environment:
```
   python -m venv venv
```
3. Activate it:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
4. Install dependencies:
```
   pip install -r requirements.txt
```
 
## Data

The training data is **not included in this repository** (it is too large and is not my own data).

- **Main dataset:** the *Emotions Dataset for NLP* on Kaggle (sentences labelled with six emotions: joy, love, sadness, anger, fear, surprise): https://www.kaggle.com/datasets/praveengovi/emotions-dataset-for-nlp
  Download it and put `train.txt`, `val.txt` and `test.txt` in `data/raw/`.
- **Custom sentences:** `data/custom/custom_sentences.csv` holds short child-friendly sentences I wrote myself, and it is included.

`preprocessing.py` maps the six emotions down to four classes (happy, sad, angry, fearful) and saves the result to `data/processed/emotions_clean.csv`.

The trained model (`models/best_model.pkl`) is included, so you can run the game without retraining.

## Hardware

The game is built for a **Dobot Magician V2** robot arm connected by USB. Without the robot you can still run the data, EDA and model scripts (steps 1–3).

## Run Order
 
Run these in order the first time you set up the project:
 
1. **`python src/preprocessing.py`** — builds the cleaned dataset
2. **`python src/eda.py`** — generates the EDA charts (optional, not required for the game to run)
3. **`python src/model.py`** — trains the model and saves it to `models/`
4. **`python src/calibrate.py`** — connect the Dobot and read its current coordinates, then update `robot.py` with these values
5. **`python src/test_robot.py`** — optional, test that the robot draws correctly before running the full game
6. **`python src/game.py`** — run the full game

Steps 1–3 only need to be run once (or whenever the dataset/model changes). Steps 4–6 should be run every session, since the robot's coordinates need to be recalibrated each time it is powered on or moved.