# ♟️ Chess AI Evolution Showcase

## 🤖 Chaos vs. Logic vs. Creativity

This project demonstrates the evolution of Artificial Intelligence in game playing by pitting three distinct generations of AI approaches against each other in a chess arena. 

From simple randomization to the strict logic of symbolic AI, and finally to the modern era of Generative Large Language Models (LLMs), this showcase explores how different computational strategies handle the complexity of chess.

---

## 🥊 The Competitors

### 1. The Baseline: Random Bot (Chaos)
* **Strategy:** Pure chaos. It selects any legal move from the current board state at random.
* **Purpose:** Serves as a control group to ensure other bots are actually "intelligent."
* **File:** `random_chess_bot.py`

### 2. The Symbolic AI: Chessinator-3000 (Logic)
* **Type:** Good Old-Fashioned AI (GOFAI) / Symbolic AI.
* **Strategy:** Uses **Minimax** algorithm with **Alpha-Beta Pruning**.
* **Mechanism:** It builds a decision tree, calculates material value (Search), and mathematically proves which move leads to the best outcome up to a certain depth.
* **File:** `Chessinator_3000.py`

### 3. The Generative AI: ChessGPT (Creativity)
* **Type:** Large Language Model (LLM) via Ollama (Mistral/Llama).
* **Strategy:** Next-token prediction.
* **Mechanism:** It views the chess board as a text prompt (FEN string) and "talks" its way through a game. It relies on pattern matching from its training data rather than calculation.
* **File:** `llm_chess_bot.py`

---

## 🧠 The Critical Lesson: Why Minimax Crushes LLMs

One of the key findings of this experiment is a fundamental lesson in Computer Science: **Symbolic AI is currently superior to Generative AI for strict logic games.**

### The Result
In our tournament, **Chessinator-3000 (Minimax)** consistently defeats **ChessGPT (LLM)**.

### The "Why"
1.  **Calculation vs. Hallucination:**
    * **Minimax** uses *search*. It looks ahead 3-4 moves and calculates exact values. It cannot be "tricked" unless the search depth is too shallow.
    * **LLMs** use *probabilistic pattern matching*. They do not have an internal representation of the board logic. They predict the next likely move based on millions of text games they have read.
    
2.  **Precision vs. Creativity:**
    * Chess requires 100% precision. One illegal move or one missed tactical trap loses the game.
    * LLMs are designed for creativity and fluency, not strict adherence to rigid logical rules. While the LLM plays a strong opening (which it has memorized), it often "hallucinates" or loses track of the board state in complex mid-game tactical positions.

---

## 🛠️ Installation & Setup

### Prerequisites
1.  **Python 3.8+**
2.  **Ollama**: You must have the Ollama application installed to run the LLM locally.

### Step 1: Install Ollama
Download and install Ollama from [ollama.com](https://ollama.com).

Once installed, pull the model used by the bot (e.g., `mistral`) by running this command in your terminal:
```bash
ollama run mistral
```

### Step 2: Install Python Dependencies

Install the required libraries for chess logic and the Ollama client:

Bash
pip install -r requirements.txt


🚀 How to Run the Showcase
The project includes a central manager script called arena.py that handles the match-ups and standardizes the different bot formats.

Run the arena in your terminal:

Bash
python arena.py

The Schedule

The script will guide you through three matches demonstrating the evolution of intelligence:

Match 1: Random vs. Random (Watching pure chaos)

Match 2: Minimax vs. Random (Watching logic punish chaos)

Match 3: LLM vs. Minimax (The ultimate test: Creativity vs. Logic)

📂 File Structure
arena.py: The main executable. Manages the game loop, handles errors, and displays results.

Chessinator_3000.py: Implementation of the Minimax algorithm with evaluation functions.

llm_chess_bot.py: Interface for communicating with the local Ollama LLM, including retry logic for hallucinations.

random_chess_bot.py: Basic random move generator.

🤝 Contributing
Feel free to fork this project and experiment! Try refining the Prompt Engineering in llm_chess_bot.py to see if you can help the LLM beat the strict logic of Minimax.