import tkinter as tk
import joblib
import re
import sys
import os
import threading
import random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from robot import execute_emotion

# load model and vectorizer
model = joblib.load('models/best_model.pkl')
vectorizer = joblib.load('models/vectorizer.pkl')

# game sentences - one per emotion
sentences = {
    "I felt ecstatic when I got picked for the school play!": "happy",
    "I felt devastated when I failed my test after studying so hard.": "sad",
    "I felt furious when someone copied my work and took the credit.": "angry",
    "I felt scared and shaky before my big performance.": "fearful",
}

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
        self.answered = False
        self.selected_sentence = tk.StringVar()
        self.selected_sentence.set(list(sentences.keys())[0])
        self.celebrate_label = None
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

        # dropdown to pick sentence
        dropdown_frame = tk.Frame(self.root, bg="#EEEDFE")
        dropdown_frame.pack(padx=40, pady=(0, 10), fill="x")

        tk.Label(dropdown_frame, text="Choose a sentence:",
                 font=("Helvetica", 12, "bold"),
                 bg="#EEEDFE", fg="#3C3489").pack(side="left", padx=(0, 10))

        dropdown = tk.OptionMenu(dropdown_frame, self.selected_sentence,
                                  *sentences.keys(),
                                  command=self.on_sentence_change)
        dropdown.config(font=("Helvetica", 11), bg="white",
                        fg="#534AB7", relief="flat",
                        highlightthickness=1,
                        highlightbackground="#534AB7")
        dropdown["menu"].config(font=("Helvetica", 11))
        dropdown.pack(side="left", fill="x", expand=True)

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

        # canvas for confetti animation
        self.canvas = tk.Canvas(self.root, width=700, height=60,
                                 bg="#EEEDFE", highlightthickness=0)
        self.canvas.pack()

        # reset button - hidden until after a guess
        self.reset_btn = tk.Button(self.root, text="Try another sentence",
                                    font=("Helvetica", 14, "bold"),
                                    bg="#534AB7", fg="white",
                                    padx=30, pady=10,
                                    relief="flat", cursor="hand2",
                                    command=self.reset)
        self.reset_btn.pack_forget()

    def animate_correct(self):
        # confetti dots fall down canvas
        self.canvas.delete("all")
        colors = ["#534AB7", "#1D9E75", "#E24B4A", "#FF9800", "#185FA5"]
        dots = []
        for _ in range(30):
            x = random.randint(20, 680)
            color = random.choice(colors)
            dot = self.canvas.create_oval(x, -10, x+10, 0,
                                           fill=color, outline="")
            dots.append([dot, x, random.randint(4, 10)])

        def fall(step, dots):
            if step > 150:
                self.canvas.delete("all")
                return
            for dot_data in dots:
                dot, x, speed = dot_data
                self.canvas.move(dot, 0, speed)
            self.root.after(25, lambda: fall(step + 1, dots))

        fall(0, dots)

        # pulsing celebration text
        self.celebrate_label = tk.Label(self.root, text="⭐ Well done! ⭐",
                                         font=("Helvetica", 24, "bold"),
                                         bg="#EEEDFE", fg="#1D9E75")
        self.celebrate_label.place(relx=0.5, rely=0.5, anchor="center")
        self.pulse_text(0)

    def pulse_text(self, step):
        if step > 6:
            if self.celebrate_label:
                self.celebrate_label.destroy()
                self.celebrate_label = None
            return
        size = 24 if step % 2 == 0 else 28
        self.celebrate_label.config(font=("Helvetica", size, "bold"))
        self.root.after(300, lambda: self.pulse_text(step + 1))

    def on_sentence_change(self, value):
        self.reset()

    def load_sentence(self):
        self.answered = False
        self.result_label.config(text="")
        self.robot_label.config(text="")
        self.canvas.delete("all")
        if self.celebrate_label:
            self.celebrate_label.destroy()
            self.celebrate_label = None
        self.reset_btn.pack_forget()
        for btn in self.buttons.values():
            btn.config(cursor="hand2")
        sentence = self.selected_sentence.get()
        self.sentence_label.config(text=f'"{sentence}"')

    def guess(self, emotion):
        if self.answered:
            return
        self.answered = True

        for btn in self.buttons.values():
            btn.config(cursor="arrow")

        sentence = self.selected_sentence.get()
        prediction, confidence = predict_emotion(sentence)
        correct = emotion == prediction

        if correct:
            self.result_label.config(
                text=f"Great job! The robot agrees — this feels {prediction}! ({confidence:.0%} confident)",
                fg="#3B6D11")
            self.animate_correct()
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
            self.root.after(0, lambda: self.reset_btn.pack(pady=10))

    def reset(self):
        self.canvas.delete("all")
        if self.celebrate_label:
            self.celebrate_label.destroy()
            self.celebrate_label = None
        self.load_sentence()

if __name__ == "__main__":
    root = tk.Tk()
    app = EmoBotGame(root)
    root.mainloop()