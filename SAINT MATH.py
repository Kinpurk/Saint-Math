import tkinter as tk
from tkinter import messagebox
import random
from PIL import Image, ImageTk
import pygame
from fractions import Fraction
import os


class MentalMathGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Mental Math Game")
        self.root.geometry("400x500")  # Increased height for better layout

        # Check if image files exist, use defaults if not
        if os.path.exists("correct.jpg"):
            self.correct_image_path = "correct.jpg"
        else:
            # Create a default correct image placeholder
            self.correct_image_path = None

        if os.path.exists("wrong.jpg"):
            self.wrong_image_path = "wrong.jpg"
        else:
            # Create a default wrong image placeholder
            self.wrong_image_path = None

        self.min_number = 1
        self.max_number = 100
        self.operations = ['+', '-', '*', '/']
        self.points = 0

        # Generate the initial question
        self.generate_question()

        # Question label
        self.question_label = tk.Label(root, text=self.format_question(), font=("Arial", 16))
        self.question_label.pack(pady=20)

        # Answer entry
        self.answer_entry = tk.Entry(root, font=("Arial", 14))
        self.answer_entry.pack(pady=10)

        # Bind Enter key to check_answer
        self.answer_entry.bind("<Return>", lambda event: self.check_answer())

        # Check button
        self.check_button = tk.Button(root, text="Check Answer", command=self.check_answer, font=("Arial", 12))
        self.check_button.pack(pady=10)

        # Image label - create but don't pack it yet
        self.image_label = tk.Label(root)

        # Initialize Pygame mixer for sound
        pygame.mixer.init()

        # Points label in bottom-right corner
        self.points_label = tk.Label(root, text=f"Points: {self.points}", font=("Arial", 12))
        self.points_label.place(relx=1.0, rely=1.0, anchor='se')

        # Initially show no image or a placeholder
        self.show_placeholder_image()

    def generate_question(self):
        self.operation = random.choice(self.operations)
        if self.operation == '/':
            self.num2 = random.randint(self.min_number, self.max_number)
            self.num1 = self.num2 * random.randint(self.min_number, 10)  # Limit to make division reasonable
        else:
            self.num1 = random.randint(self.min_number, self.max_number)
            self.num2 = random.randint(self.min_number, self.max_number)

        if self.operation == '-':
            self.num1, self.num2 = max(self.num1, self.num2), min(self.num1, self.num2)

        if self.operation == '/':
            self.answer = Fraction(self.num1, self.num2)
        else:
            self.answer = eval(f"{self.num1}{self.operation}{self.num2}")

    def check_answer(self):
        user_answer = self.answer_entry.get()
        if user_answer:
            try:
                # Handle fraction input for division
                if self.operation == '/':
                    # Allow fractions or decimal answers
                    if '/' in user_answer:
                        parts = user_answer.split('/')
                        if len(parts) == 2:
                            user_answer = Fraction(int(parts[0]), int(parts[1]))
                        else:
                            user_answer = float(user_answer)
                    else:
                        user_answer = float(user_answer)
                        # Convert to Fraction for comparison
                        user_answer = Fraction(user_answer).limit_denominator()
                else:
                    user_answer = float(user_answer)

                if user_answer == self.answer:
                    messagebox.showinfo("Correct!", "Well done!")
                    self.play_sound("correct.mp3")
                    self.load_image(self.correct_image_path, is_correct=True)
                    self.points += 1
                    self.generate_question()  # Generate new question
                else:
                    messagebox.showerror("Wrong!", f"Correct answer: {self.answer}")
                    self.play_sound("wrong.mp3")
                    self.load_image(self.wrong_image_path, is_correct=False)
                    self.generate_question()

                self.update_question()
                self.update_points()

            except Exception as e:
                messagebox.showerror("Invalid Input", "Please enter a valid answer.")
        else:
            messagebox.showerror("Invalid Input", "Please enter an answer.")

    def update_question(self):
        self.question_label.config(text=self.format_question())
        self.answer_entry.delete(0, tk.END)

    def format_question(self):
        if self.operation == '/':
            return f"{self.num1} ÷ {self.num2} = ?"
        else:
            return f"{self.num1} {self.operation} {self.num2} = ?"

    def update_points(self):
        self.points_label.config(text=f"Points: {self.points}")

    def show_placeholder_image(self):
        # Create a simple colored rectangle as placeholder
        try:
            # Try to create a simple image if PIL is available
            img = Image.new('RGB', (200, 200), color='lightgray')
            photo = ImageTk.PhotoImage(img)
            self.image_label.config(image=photo)
            self.image_label.image = photo
            self.image_label.pack(pady=10)
        except:
            # If PIL fails, just use text
            self.image_label.config(text="Answer to see image", width=25, height=8)
            self.image_label.pack(pady=10)

    def load_image(self, image_path, is_correct=True):
        try:
            if image_path and os.path.exists(image_path):
                img = Image.open(image_path)
                img = img.resize((200, 200))
                photo = ImageTk.PhotoImage(img)
                self.image_label.config(image=photo)
                self.image_label.image = photo
            else:
                # Create a colored image based on correctness
                color = 'green' if is_correct else 'red'
                img = Image.new('RGB', (200, 200), color=color)
                photo = ImageTk.PhotoImage(img)
                self.image_label.config(image=photo)
                self.image_label.image = photo
                # Add text overlay
                text = "CORRECT!" if is_correct else "WRONG!"
                self.image_label.config(text=text, compound='center', fg='white', font=("Arial", 16))
        except Exception as e:
            # If image loading fails, show colored box with text
            color = 'green' if is_correct else 'red'
            text = "CORRECT!" if is_correct else "WRONG!"
            self.image_label.config(bg=color, text=text, width=25, height=8,
                                    font=("Arial", 16), fg='white')

    def play_sound(self, sound_file):
        try:
            if os.path.exists(sound_file):
                pygame.mixer.music.load(sound_file)
                pygame.mixer.music.play()
        except:
            pass  # Silently fail if sound file doesn't exist


if __name__ == "__main__":
    # Initialize Pygame
    pygame.init()
    root = tk.Tk()
    game = MentalMathGame(root)
    root.mainloop()