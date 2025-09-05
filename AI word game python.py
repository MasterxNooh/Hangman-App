import tkinter as tk
from tkinter import ttk, messagebox, font
import random
import json
import os
from collections import Counter
import time
from datetime import datetime

class AIWordGameApp:
    """
    Modern AI-powered Word Guessing Game with GUI
    Features: Adaptive difficulty, player analytics, smart hints, beautiful interface
    """
    
    def __init__(self):
        # Initialize main window
        self.root = tk.Tk()
        self.root.title("🤖 AI Smart Word Game")
        self.root.geometry("1000x700")
        self.root.configure(bg='#2C3E50')
        
        # Game data
        self.word_categories = {
            'easy': ['CAT', 'DOG', 'SUN', 'CAR', 'BOOK', 'TREE', 'FISH', 'BIRD', 'MOON', 'STAR'],
            'medium': ['PYTHON', 'COMPUTER', 'RAINBOW', 'ELEPHANT', 'BUTTERFLY', 'MOUNTAIN', 'OCEAN', 'GALAXY'],
            'hard': ['ALGORITHM', 'ARTIFICIAL', 'INTELLIGENCE', 'PROGRAMMING', 'TECHNOLOGY', 'CREATIVITY', 'PHILOSOPHY']
        }
        
        # AI learning system
        self.player_stats = {
            'games_played': 0,
            'games_won': 0,
            'total_guesses': 0,
            'correct_guesses': 0,
            'letter_frequency': Counter(),
            'difficulty_performance': {'easy': 0, 'medium': 0, 'hard': 0},
            'average_time': 0,
            'total_hints_used': 0
        }
        
        # Game state
        self.current_word = ""
        self.guessed_letters = set()
        self.wrong_letters = []
        self.correct_letters = []
        self.max_wrong = 6
        self.difficulty = 'easy'
        self.game_active = True
        self.start_time = 0
        self.hints_used = 0
        
        # Hangman drawings
        self.hangman_stages = [
            "  +---+\n      |\n      |\n      |\n      |\n=========",
            "  +---+\n  |   |\n      |\n      |\n      |\n=========",
            "  +---+\n  |   |\n  O   |\n      |\n      |\n=========",
            "  +---+\n  |   |\n  O   |\n  |   |\n      |\n=========",
            "  +---+\n  |   |\n  O   |\n /|   |\n      |\n=========",
            "  +---+\n  |   |\n  O   |\n /|\\  |\n      |\n=========",
            "  +---+\n  |   |\n  O   |\n /|\\  |\n /    |\n=========",
            "  +---+\n  |   |\n  O   |\n /|\\  |\n / \\  |\n========="
        ]
        
        # Load saved stats
        self.load_stats()
        
        # Setup GUI
        self.setup_styles()
        self.create_widgets()
        self.new_game()
        
        # Start game loop
        self.update_display()
    
    def setup_styles(self):
        """Setup modern styling for the application"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure styles
        style.configure('Title.TLabel', 
                       font=('Arial', 24, 'bold'), 
                       background='#2C3E50', 
                       foreground='#ECF0F1')
        
        style.configure('Header.TLabel', 
                       font=('Arial', 14, 'bold'), 
                       background='#2C3E50', 
                       foreground='#3498DB')
        
        style.configure('Game.TLabel', 
                       font=('Courier New', 16), 
                       background='#2C3E50', 
                       foreground='#ECF0F1')
        
        style.configure('Stats.TLabel', 
                       font=('Arial', 10), 
                       background='#34495E', 
                       foreground='#ECF0F1')
        
        style.configure('Modern.TButton', 
                       font=('Arial', 12, 'bold'),
                       padding=10)
    
    def create_widgets(self):
        """Create and arrange all GUI widgets"""
        # Main container
        main_frame = tk.Frame(self.root, bg='#2C3E50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title_label = ttk.Label(main_frame, text="🤖 AI Smart Word Game", style='Title.TLabel')
        title_label.pack(pady=(0, 10))
        
        subtitle_label = ttk.Label(main_frame, text="The AI learns from your playing style and adapts!", style='Header.TLabel')
        subtitle_label.pack(pady=(0, 20))
        
        # Game area container
        game_container = tk.Frame(main_frame, bg='#2C3E50')
        game_container.pack(fill=tk.BOTH, expand=True)
        
        # Left side - Game area
        left_frame = tk.Frame(game_container, bg='#34495E', relief=tk.RAISED, bd=2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Difficulty indicator
        difficulty_frame = tk.Frame(left_frame, bg='#34495E')
        difficulty_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(difficulty_frame, text="Difficulty:", bg='#34495E', fg='#ECF0F1', font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        self.difficulty_label = tk.Label(difficulty_frame, text="EASY", bg='#27AE60', fg='white', 
                                        font=('Arial', 10, 'bold'), padx=10, pady=2)
        self.difficulty_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Hangman display
        hangman_frame = tk.Frame(left_frame, bg='#2C3E50', relief=tk.SUNKEN, bd=2)
        hangman_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.hangman_display = tk.Text(hangman_frame, font=('Courier New', 12), 
                                      bg='#2C3E50', fg='#ECF0F1', height=8, width=20,
                                      state=tk.DISABLED, cursor="arrow")
        self.hangman_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Word display
        self.word_label = tk.Label(left_frame, text="_ _ _ _ _", font=('Courier New', 24, 'bold'), 
                                  bg='#34495E', fg='#E74C3C', pady=20)
        self.word_label.pack(fill=tk.X, padx=20)
        
        # Input area
        input_frame = tk.Frame(left_frame, bg='#34495E')
        input_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(input_frame, text="Guess a letter:", bg='#34495E', fg='#ECF0F1', 
                font=('Arial', 12)).pack(side=tk.LEFT)
        
        self.letter_entry = tk.Entry(input_frame, font=('Arial', 16, 'bold'), width=5, 
                                    justify=tk.CENTER, bg='#ECF0F1', fg='#2C3E50')
        self.letter_entry.pack(side=tk.LEFT, padx=10)
        self.letter_entry.bind('<Return>', lambda e: self.guess_letter())
        self.letter_entry.bind('<KeyRelease>', self.on_key_release)
        
        # Buttons frame
        button_frame = tk.Frame(left_frame, bg='#34495E')
        button_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.guess_btn = tk.Button(button_frame, text="🎯 Guess", font=('Arial', 12, 'bold'),
                                  bg='#3498DB', fg='white', command=self.guess_letter,
                                  cursor='hand2', relief=tk.RAISED, bd=3)
        self.guess_btn.pack(side=tk.LEFT, padx=5)
        
        self.hint_btn = tk.Button(button_frame, text="💡 Hint", font=('Arial', 12, 'bold'),
                                 bg='#F39C12', fg='white', command=self.get_hint,
                                 cursor='hand2', relief=tk.RAISED, bd=3)
        self.hint_btn.pack(side=tk.LEFT, padx=5)
        
        self.new_game_btn = tk.Button(button_frame, text="🎮 New Game", font=('Arial', 12, 'bold'),
                                     bg='#27AE60', fg='white', command=self.new_game,
                                     cursor='hand2', relief=tk.RAISED, bd=3)
        self.new_game_btn.pack(side=tk.LEFT, padx=5)
        
        # Guessed letters display
        letters_frame = tk.Frame(left_frame, bg='#34495E')
        letters_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(letters_frame, text="Correct Letters:", bg='#34495E', fg='#27AE60', 
                font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        self.correct_letters_label = tk.Label(letters_frame, text="None", bg='#34495E', fg='#ECF0F1')
        self.correct_letters_label.pack(anchor=tk.W, pady=(0, 5))
        
        tk.Label(letters_frame, text="Wrong Letters:", bg='#34495E', fg='#E74C3C', 
                font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        self.wrong_letters_label = tk.Label(letters_frame, text="None", bg='#34495E', fg='#ECF0F1')
        self.wrong_letters_label.pack(anchor=tk.W)
        
        # Hint display
        self.hint_label = tk.Label(left_frame, text="", bg='#8E44AD', fg='white', 
                                  font=('Arial', 11), wraplength=400, pady=10)
        self.hint_label.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        # Right side - AI Analytics panel
        right_frame = tk.Frame(game_container, bg='#34495E', relief=tk.RAISED, bd=2, width=300)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        right_frame.pack_propagate(False)
        
        # Analytics title
        tk.Label(right_frame, text="🧠 AI Analytics", font=('Arial', 16, 'bold'), 
                bg='#34495E', fg='#3498DB', pady=10).pack()
        
        # Stats container
        stats_container = tk.Frame(right_frame, bg='#34495E')
        stats_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Individual stats
        self.create_stat_widget(stats_container, "Games Played:", "games_played_var")
        self.create_stat_widget(stats_container, "Games Won:", "games_won_var")
        self.create_stat_widget(stats_container, "Success Rate:", "success_rate_var")
        self.create_stat_widget(stats_container, "Avg. Guesses:", "avg_guesses_var")
        self.create_stat_widget(stats_container, "Favorite Letters:", "fav_letters_var")
        
        # Progress bars
        self.create_progress_widget(stats_container, "Success Rate", "success_progress")
        self.create_progress_widget(stats_container, "AI Adaptation", "ai_progress")
        
        # AI status
        ai_status_frame = tk.Frame(stats_container, bg='#2C3E50', relief=tk.RAISED, bd=2)
        ai_status_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(ai_status_frame, text="AI Status:", font=('Arial', 10, 'bold'), 
                bg='#2C3E50', fg='#F39C12').pack(pady=(5, 0))
        self.ai_status_label = tk.Label(ai_status_frame, text="🤖 Learning your patterns...", 
                                       font=('Arial', 9), bg='#2C3E50', fg='#ECF0F1',
                                       wraplength=250, justify=tk.CENTER)
        self.ai_status_label.pack(pady=5)
        
        # Focus on entry
        self.letter_entry.focus()
    
    def create_stat_widget(self, parent, label_text, var_name):
        """Create a stat display widget"""
        frame = tk.Frame(parent, bg='#2C3E50', relief=tk.RAISED, bd=1)
        frame.pack(fill=tk.X, pady=2)
        
        tk.Label(frame, text=label_text, font=('Arial', 9, 'bold'), 
                bg='#2C3E50', fg='#F39C12').pack(side=tk.LEFT, padx=5)
        
        var = tk.StringVar(value="0")
        setattr(self, var_name, var)
        tk.Label(frame, textvariable=var, font=('Arial', 9), 
                bg='#2C3E50', fg='#ECF0F1').pack(side=tk.RIGHT, padx=5)
    
    def create_progress_widget(self, parent, label_text, var_name):
        """Create a progress bar widget"""
        frame = tk.Frame(parent, bg='#34495E')
        frame.pack(fill=tk.X, pady=5)
        
        tk.Label(frame, text=label_text, font=('Arial', 9, 'bold'), 
                bg='#34495E', fg='#3498DB').pack()
        
        progress = ttk.Progressbar(frame, length=200, mode='determinate')
        progress.pack(pady=2)
        setattr(self, var_name, progress)
    
    def on_key_release(self, event):
        """Handle key release in entry widget"""
        text = self.letter_entry.get().upper()
        if len(text) > 1:
            self.letter_entry.delete(1, tk.END)
        elif text and not text.isalpha():
            self.letter_entry.delete(0, tk.END)
        else:
            self.letter_entry.delete(0, tk.END)
            self.letter_entry.insert(0, text)
    
    def analyze_performance(self):
        """AI function to analyze player performance and adapt difficulty"""
        if self.player_stats['games_played'] < 2:
            return 'easy'
        
        success_rate = self.player_stats['games_won'] / self.player_stats['games_played']
        avg_guesses = self.player_stats['total_guesses'] / self.player_stats['games_played']
        
        # AI decision making
        if success_rate > 0.75 and avg_guesses < 8:
            if self.difficulty == 'easy':
                return 'medium'
            elif self.difficulty == 'medium':
                return 'hard'
        elif success_rate < 0.35:
            if self.difficulty == 'hard':
                return 'medium'
            elif self.difficulty == 'medium':
                return 'easy'
        
        return self.difficulty
    
    def smart_word_selection(self):
        """AI selects words based on player performance"""
        new_difficulty = self.analyze_performance()
        self.difficulty = new_difficulty
        
        available_words = self.word_categories[self.difficulty].copy()
        
        # AI word selection based on player patterns
        if len(self.player_stats['letter_frequency']) > 5:
            word_scores = {}
            for word in available_words:
                score = sum(self.player_stats['letter_frequency'][letter.lower()] 
                          for letter in word.lower())
                word_scores[word] = score
            
            # Select from top-scored words with randomness
            sorted_words = sorted(word_scores.items(), key=lambda x: x[1], reverse=True)
            top_words = sorted_words[:min(3, len(sorted_words))]
            selected_word = random.choice([word for word, _ in top_words])
        else:
            selected_word = random.choice(available_words)
        
        self.current_word = selected_word
    
    def generate_smart_hint(self):
        """AI-powered hint system"""
        if not self.current_word:
            return "Start guessing letters!"
        
        hints = []
        
        # Basic hints
        if len(self.current_word) <= 4:
            hints.append(f"Short word with {len(self.current_word)} letters")
        elif len(self.current_word) >= 8:
            hints.append(f"Long word with {len(self.current_word)} letters")
        else:
            hints.append(f"This word has {len(self.current_word)} letters")
        
        # Vowel/consonant hints
        vowels = sum(1 for c in self.current_word.lower() if c in 'aeiou')
        consonants = len(self.current_word) - vowels
        
        if vowels > consonants:
            hints.append("This word has more vowels than consonants")
        else:
            hints.append("This word has more consonants than vowels")
        
        # AI learning-based hints
        if len(self.player_stats['letter_frequency']) > 3:
            common_letters = [letter for letter, _ in 
                            self.player_stats['letter_frequency'].most_common(5)]
            word_letters = set(self.current_word.lower())
            overlap = set(common_letters) & word_letters
            
            if overlap:
                hints.append(f"Contains letters you often use: {', '.join(list(overlap)[:2]).upper()}")
        
        # Category-based hints
        if self.difficulty == 'easy':
            hints.append("Think of simple, everyday things")
        elif self.difficulty == 'medium':
            hints.append("Think of nature, animals, or objects")
        else:
            hints.append("Think of technology or abstract concepts")
        
        return random.choice(hints)
    
    def display_word(self):
        """Update word display"""
        display = ' '.join(letter if letter in self.guessed_letters else '_' 
                          for letter in self.current_word)
        self.word_label.config(text=display)
    
    def display_hangman(self):
        """Update hangman display"""
        stage = min(len(self.wrong_letters), len(self.hangman_stages) - 1)
        
        self.hangman_display.config(state=tk.NORMAL)
        self.hangman_display.delete(1.0, tk.END)
        self.hangman_display.insert(1.0, self.hangman_stages[stage])
        self.hangman_display.config(state=tk.DISABLED)
    
    def update_difficulty_display(self):
        """Update difficulty indicator"""
        colors = {'easy': '#27AE60', 'medium': '#F39C12', 'hard': '#E74C3C'}
        self.difficulty_label.config(text=self.difficulty.upper(), 
                                   bg=colors[self.difficulty])
    
    def update_letters_display(self):
        """Update guessed letters display"""
        correct_text = ', '.join(self.correct_letters) if self.correct_letters else "None"
        wrong_text = ', '.join(self.wrong_letters) if self.wrong_letters else "None"
        
        self.correct_letters_label.config(text=correct_text)
        self.wrong_letters_label.config(text=wrong_text)
    
    def update_stats_display(self):
        """Update AI analytics display"""
        stats = self.player_stats
        
        self.games_played_var.set(str(stats['games_played']))
        self.games_won_var.set(str(stats['games_won']))
        
        if stats['games_played'] > 0:
            success_rate = (stats['games_won'] / stats['games_played']) * 100
            avg_guesses = stats['total_guesses'] / stats['games_played']
            
            self.success_rate_var.set(f"{success_rate:.1f}%")
            self.avg_guesses_var.set(f"{avg_guesses:.1f}")
            
            # Update progress bars
            self.success_progress['value'] = success_rate
            
            # AI adaptation progress based on games played
            ai_progress = min(100, (stats['games_played'] / 10) * 100)
            self.ai_progress['value'] = ai_progress
        
        # Favorite letters
        if stats['letter_frequency']:
            top_letters = [letter.upper() for letter, _ in 
                          stats['letter_frequency'].most_common(5)]
            self.fav_letters_var.set(', '.join(top_letters))
        else:
            self.fav_letters_var.set("None yet")
        
        # AI Status
        if stats['games_played'] > 8:
            status = f"🧠 Mastered your style!\nDifficulty: {self.difficulty.upper()}"
        elif stats['games_played'] > 4:
            status = f"📊 Adapting difficulty...\nCurrent: {self.difficulty.upper()}"
        elif stats['games_played'] > 1:
            status = "🤖 Learning your patterns..."
        else:
            status = "🎯 Ready to learn!"
        
        self.ai_status_label.config(text=status)
    
    def guess_letter(self):
        """Process letter guess"""
        if not self.game_active:
            return
        
        letter = self.letter_entry.get().upper().strip()
        
        if not letter or len(letter) != 1 or not letter.isalpha():
            messagebox.showwarning("Invalid Input", "Please enter a single letter!")
            return
        
        if letter in self.guessed_letters:
            messagebox.showinfo("Already Guessed", f"You already guessed '{letter}'!")
            return
        
        self.guessed_letters.add(letter)
        self.letter_entry.delete(0, tk.END)
        
        # Update AI learning
        self.player_stats['letter_frequency'][letter.lower()] += 1
        self.player_stats['total_guesses'] += 1
        
        if letter in self.current_word:
            self.correct_letters.append(letter)
            self.player_stats['correct_guesses'] += 1
            
            # Check win condition
            if all(l in self.guessed_letters for l in self.current_word):
                self.game_won()
                return
        else:
            self.wrong_letters.append(letter)
            
            # Check lose condition
            if len(self.wrong_letters) >= self.max_wrong:
                self.game_over()
                return
        
        self.update_display()
    
    def get_hint(self):
        """Show AI-generated hint"""
        hint = self.generate_smart_hint()
        self.hint_label.config(text=f"💡 AI Hint: {hint}")
        self.hints_used += 1
        self.player_stats['total_hints_used'] += 1
        
        # Clear hint after 5 seconds
        self.root.after(5000, lambda: self.hint_label.config(text=""))
    
    def game_won(self):
        """Handle game won"""
        self.game_active = False
        game_time = time.time() - self.start_time
        
        # Update stats
        self.player_stats['games_won'] += 1
        self.player_stats['games_played'] += 1
        self.player_stats['difficulty_performance'][self.difficulty] += 1
        
        if self.player_stats['games_played'] == 1:
            self.player_stats['average_time'] = game_time
        else:
            self.player_stats['average_time'] = (self.player_stats['average_time'] + game_time) / 2
        
        self.save_stats()
        
        # Show success message
        score = len(self.guessed_letters)
        bonus = max(0, 10 - score - self.hints_used)
        
        message = f"🎉 Congratulations!\n\n"
        message += f"Word: {self.current_word}\n"
        message += f"Guesses: {score}\n"
        message += f"Time: {game_time:.1f} seconds\n"
        message += f"Hints used: {self.hints_used}\n"
        message += f"Bonus points: {bonus}\n\n"
        message += "The AI is learning from your success!"
        
        messagebox.showinfo("Game Won!", message)
        self.update_display()
    
    def game_over(self):
        """Handle game over"""
        self.game_active = False
        
        # Update stats
        self.player_stats['games_played'] += 1
        self.save_stats()
        
        # Show failure message
        message = f"💀 Game Over!\n\n"
        message += f"The word was: {self.current_word}\n"
        message += f"You guessed: {len(self.guessed_letters)} letters\n"
        message += f"Don't worry, the AI will adjust the difficulty!"
        
        messagebox.showinfo("Game Over", message)
        self.update_display()
    
    def new_game(self):
        """Start a new game"""
        self.smart_word_selection()
        self.guessed_letters = set()
        self.wrong_letters = []
        self.correct_letters = []
        self.game_active = True
        self.start_time = time.time()
        self.hints_used = 0
        
        self.hint_label.config(text="")
        self.letter_entry.focus()
        self.update_display()
    
    def update_display(self):
        """Update all display elements"""
        self.display_word()
        self.display_hangman()
        self.update_difficulty_display()
        self.update_letters_display()
        self.update_stats_display()
    
    def save_stats(self):
        """Save player statistics to file"""
        try:
            # Convert Counter to dict for JSON serialization
            stats_to_save = self.player_stats.copy()
            stats_to_save['letter_frequency'] = dict(stats_to_save['letter_frequency'])
            
            with open('ai_word_game_stats.json', 'w') as f:
                json.dump(stats_to_save, f, indent=2)
        except Exception as e:
            print(f"Error saving stats: {e}")
    
    def load_stats(self):
        """Load player statistics from file"""
        try:
            if os.path.exists('ai_word_game_stats.json'):
                with open('ai_word_game_stats.json', 'r') as f:
                    loaded_stats = json.load(f)
                
                # Convert dict back to Counter
                if 'letter_frequency' in loaded_stats:
                    loaded_stats['letter_frequency'] = Counter(loaded_stats['letter_frequency'])
                
                self.player_stats.update(loaded_stats)
        except Exception as e:
            print(f"Error loading stats: {e}")
    
    def run(self):
        """Start the application"""
        self.root.mainloop()

# Create and run the application
if __name__ == "__main__":
    print("🚀 Starting AI Smart Word Game...")
    print("📊 The AI will learn from your playing patterns!")
    print("🎯 Features: Adaptive difficulty, smart hints, performance analytics")
    print("-" * 60)
    
    app = AIWordGameApp()
    app.run()