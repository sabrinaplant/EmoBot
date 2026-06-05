import tkinter as tk
import joblib
import re
import sys
import os
import threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from robot import execute_emotion

# load model and vectorizer
model = joblib.load('models/best_model.pkl')
vectorizer = joblib.load('models/vectorizer.pkl')

# game sentences - one per emotion
sentences = [
    {"text": "I felt ecstatic when I got picked for the school play!", "emotion": "happy"},
    {"text": "I felt devastated when I failed my test after studying so hard.", "emotion": "sad"},
    {"text": "I felt furious when someone copied my work and took the credit.", "emotion": "angry"},
    {"text": "I felt scared and shaky before my big performance.", "emotion": "fearful"},
]

def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'[^a-z\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def predict_emotion(text):
    cleaned = clean_text(text)
    vectorised = vectorizer.transform([cleaned])
    prediction = model.predict(vectorised)[0]
    confidence = model.predict_proba(vectorised).max()
    return prediction, confidence

class EmoBotGame:
    def __init__(self, root):
        self.root = root
        self.root.title("EmoBot")
        self.root.geometry("700x720")
        self.root.configure(bg="#EEEDFE")
        self.root.resizable(False, False)
        self.current = 0
        self.score = 0
        self.answered = False
        self.build_ui()
        self.load_sentence()

    def build_ui(self):
        # title
        tk.Label(self.root, text="EmoBot",
                 font=("Helvetica", 28, "bold"),
                 bg="#EEEDFE", fg="#534AB7").pack(pady=(20, 2))

        tk.Label(self.root, text="Read the sentence and pick the emotion",
                 font=("Helvetica", 13),
                 bg="#EEEDFE", fg="#888780").pack(pady=(0, 10))

        # progress dots
        self.progress_frame = tk.Frame(self.root, bg="#EEEDFE")
        self.progress_frame.pack(pady=(0, 10))
        self.dots = []
        for i in range(len(sentences)):
            dot = tk.Canvas(self.progress_frame, width=12, height=12,
                            bg="#EEEDFE", highlightthickness=0)
            dot.pack(side="left", padx=3)
            self.dots.append(dot)

        # sentence card
        sentence_frame = tk.Frame(self.root, bg="#534AB7", padx=30, pady=20)
        sentence_frame.pack(fill="x", padx=40, pady=(0, 15))
        self.sentence_label = tk.Label(sentence_frame, text="",
                                       font=("Helvetica", 16, "bold"),
                                       bg="#534AB7", fg="white",
                                       wraplength=560, justify="center")
        self.sentence_label.pack()

        # prompt
        tk.Label(self.root, text="How does this sentence make you feel?",
                 font=("Helvetica", 13, "bold"),
                 bg="#EEEDFE", fg="#3C3489").pack(pady=(0, 10))

        # emotion buttons
        btn_frame = tk.Frame(self.root, bg="#EEEDFE")
        btn_frame.pack(padx=40)

        self.buttons = {}
        emotions = [
            ("H", "Happy",   "happy",   "#EAF3DE", "#3B6D11"),
            ("S", "Sad",     "sad",     "#E6F1FB", "#185FA5"),
            ("A", "Angry",   "angry",   "#FCEBEB", "#A32D2D"),
            ("F", "Fearful", "fearful", "#FAEEDA", "#854F0B"),
        ]

        for i, (letter, label, emotion, bg, fg) in enumerate(emotions):
            frame = tk.Frame(btn_frame, bg=bg, padx=20, pady=15, cursor="hand2")
            frame.grid(row=i//2, column=i%2, padx=8, pady=8,
                       ipadx=30, ipady=10, sticky="nsew")
            tk.Label(frame, text=letter, font=("Helvetica", 36, "bold"),
                     bg=bg, fg=fg).pack()
            tk.Label(frame, text=label, font=("Helvetica", 13, "bold"),
                     bg=bg, fg=fg).pack()
            frame.bind("<Button-1>", lambda e, em=emotion: self.guess(em))
            for child in frame.winfo_children():
                child.bind("<Button-1>", lambda e, em=emotion: self.guess(em))
            self.buttons[emotion] = frame

        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)

        # result label
        self.result_label = tk.Label(self.root, text="",
                                      font=("Helvetica", 13),
                                      bg="#EEEDFE", wraplength=560,
                                      justify="center")
        self.result_label.pack(pady=(15, 2))

        # robot status label
        self.robot_label = tk.Label(self.root, text="",
                                     font=("Helvetica", 12),
                                     bg="#EEEDFE", fg="#534AB7")
        self.robot_label.pack(pady=(0, 5))

        # next button - hidden until after a guess
        self.next_btn = tk.Button(self.root, text="Next sentence →",
                                   font=("Helvetica", 14, "bold"),
                                   bg="#534AB7", fg="white",
                                   padx=30, pady=10,
                                   relief="flat", cursor="hand2",
                                   command=self.next_sentence)
        self.next_btn.pack_forget()

    def update_progress(self):
        for i, dot in enumerate(self.dots):
            dot.delete("all")
            if i < self.current:
                dot.create_oval(1, 1, 11, 11, fill="#1D9E75", outline="")
            elif i == self.current:
                dot.create_oval(1, 1, 11, 11, fill="#534AB7", outline="")
            else:
                dot.create_oval(1, 1, 11, 11, fill="#B4B2A9", outline="")

    def load_sentence(self):
        self.answered = False
        self.result_label.config(text="")
        self.robot_label.config(text="")
        self.next_btn.pack_forget()
        for btn in self.buttons.values():
            btn.config(cursor="hand2")
        self.sentence_label.config(
            text=f'"{sentences[self.current]["text"]}"')
        self.update_progress()

    def guess(self, emotion):
        if self.answered:
            return
        self.answered = True

        for btn in self.buttons.values():
            btn.config(cursor="arrow")

        prediction, confidence = predict_emotion(
            sentences[self.current]["text"])
        correct = emotion == prediction

        if correct:
            self.score += 1
            self.result_label.config(
                text=f"Great job! The robot agrees — this feels {prediction}! ({confidence:.0%} confident)",
                fg="#3B6D11")
        else:
            self.result_label.config(
                text=f"Good try! The robot thinks this feels {prediction} ({confidence:.0%} confident)",
                fg="#854F0B")

        self.robot_label.config(text="Robot is drawing...")

        # run robot in separate thread so UI doesnt freeze
        threading.Thread(
            target=self.run_robot,
            args=(prediction, correct),
            daemon=True
        ).start()

    def run_robot(self, prediction, correct):
        try:
            execute_emotion(prediction, correct_guess=correct)
            self.root.after(0, lambda: self.robot_label.config(
                text="Robot finished drawing!"))
        except Exception as e:
            self.root.after(0, lambda: self.robot_label.config(
                text="Robot not connected — skipping drawing"))
        finally:
            def show_next():
                if self.current < len(sentences) - 1:
                    self.next_btn.config(text="Next sentence →")
                else:
                    self.next_btn.config(text="See my score →")
                self.next_btn.pack(pady=10)
            self.root.after(0, show_next)

    def next_sentence(self):
        self.current += 1
        if self.current >= len(sentences):
            self.show_score()
        else:
            self.load_sentence()

    def show_score(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        tk.Label(self.root, text="Well done!",
                 font=("Helvetica", 28, "bold"),
                 bg="#EEEDFE", fg="#534AB7").pack(pady=(80, 10))

        tk.Label(self.root, text=f"{self.score} / {len(sentences)}",
                 font=("Helvetica", 64, "bold"),
                 bg="#EEEDFE", fg="#534AB7").pack(pady=(0, 10))

        if self.score == len(sentences):
            msg = "Perfect score — amazing emotional intelligence!"
        elif self.score >= 3:
            msg = "Great effort — you really understand emotions!"
        elif self.score >= 2:
            msg = "Good try — keep practising!"
        else:
            msg = "Keep going — you are learning!"

        tk.Label(self.root, text=msg,
                 font=("Helvetica", 14),
                 bg="#EEEDFE", fg="#888780").pack()

if __name__ == "__main__":
    root = tk.Tk()
    app = EmoBotGame(root)
    root.mainloop()