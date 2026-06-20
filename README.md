# EmoBot — Sentiment-Driven Drawing Robot
 
By Sabrina | BSc Data Science & AI | UAL CCI
 
An educational game that uses NLP sentiment classification to control a Dobot Magician V2 robot arm. Children read short sentences, guess the emotion, and the robot draws the corresponding letter and performs an expressive movement.
 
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
    - **raw/** — GoEmotions/Kaggle dataset text files (train, val, test)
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
 
## Run Order
 
Run these in order the first time you set up the project:
 
1. **`python src/preprocessing.py`** — builds the cleaned dataset
2. **`python src/eda.py`** — generates the EDA charts (optional, not required for the game to run)
3. **`python src/model.py`** — trains the model and saves it to `models/`
4. **`python src/calibrate.py`** — connect the Dobot and read its current coordinates, then update `robot.py` with these values
5. **`python src/test_robot.py`** — optional, test that the robot draws correctly before running the full game
6. **`python src/game.py`** — run the full game

Steps 1–3 only need to be run once (or whenever the dataset/model changes). Steps 4–6 should be run every session, since the robot's coordinates need to be recalibrated each time it is powered on or moved.