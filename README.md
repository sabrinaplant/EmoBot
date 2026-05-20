# EmoBot — Sentiment-Driven Drawing Robot
By Sabrina - BSc Data Science & AI 

## Overview
An educational game using NLP sentiment classification to control 
a Dobot Magician V2 robot arm. Children read short sentences, guess 
the emotion, and the robot draws the corresponding face on paper.

## Tech Stack
- Python
- scikit-learn (Logistic Regression, Random Forest)
- HuggingFace Datasets (GoEmotions)
- Dobot Python API
- pandas, numpy, matplotlib, seaborn

## Project Structure
- data/raw — original GoEmotions dataset
- data/processed — cleaned and vectorised data  
- data/custom — child-friendly custom sentences
- src — all source code
- models — saved trained classifiers
- outputs — evaluation plots and confusion matrices

## Setup
1. Clone this repository
2. Create virtual environment: python -m venv venv
3. Activate: venv\Scripts\activate (Windows) 
4. Install dependencies: pip install -r requirements.txt
5. Run preprocessing: python src/preprocessing.py