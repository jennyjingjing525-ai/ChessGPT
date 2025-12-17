#!/usr/bin/env python3
from typing import Optional
import ollama
import chess # Assuming standard Python chess library

# --- Configuration ---
OLLAMA_MODEL = 'mistral' # Or your chosen LLM (e.g., 'llama3')

def get_llm_move(board: chess.Board) -> str:
    # 1. Generate the prompt using the current board state
    prompt = generate_chess_prompt(board)
    
    # 2. Call the Ollama API
    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[
                {
                    'role': 'user',
                    'content': prompt,
                },
            ],
        )
        llm_output = response['message']['content']
        
        # 3. Parse the output to get the move
        move = parse_llm_output(llm_output, board)
        
        # If parsing fails, you will need a recovery method (see section 3)
        if move:
            return move
        else:
            # Fallback (e.g., retry or choose a random legal move)
            print(f"LLM produced invalid move: {llm_output}. Retrying or selecting fallback...")
            return None # Handle this in your main game loop
            
    except Exception as e:
        print(f"Error communicating with Ollama: {e}")
        return None # Handle connection errors

def get_llm_move_for_tournament(board: chess.Board) -> Optional[chess.Move]:
    """
    Robust version: Tries 3 times to get a valid move. 
    If all fail, falls back to a random move to keep the tournament going.
    """
    max_retries = 3
    
    for attempt in range(max_retries):
        print(f"LLM Thinking... (Attempt {attempt+1}/{max_retries})")
        uci_move = get_llm_move(board) # Calls your prompt logic
        
        if uci_move:
            try:
                move = chess.Move.from_uci(uci_move)
                if move in board.legal_moves:
                    return move
            except ValueError:
                pass
        
        print(f"LLM produced invalid or illegal move: {uci_move}")
    
    # Fallback: If LLM fails 3 times, pick a random move so the game doesn't crash
    print("LLM Failed. Falling back to Random Move.")
    import random
    return random.choice(list(board.legal_moves))


# 2. Prompting the LLM: The generate_chess_prompt Function
def generate_chess_prompt(board: chess.Board) -> str:
    # Example using a combination of FEN and required output format:
    fen = board.fen()
    
    # SYSTEM PROMPT: Use a strong instruction to enforce the output format.
    system_instruction = (
        "You are an expert chess engine. Your only job is to provide the single best move "
        "in **UCI (Universal Chess Interface) format** (e.g., 'e2e4' or 'a7a8q'). "
        "Do not include any other text, explanation, or commentary. Your output must be a single UCI string."
    )
    
    user_query = f"The current FEN is: {fen}. It is {'White' if board.turn == chess.WHITE else 'Black'}'s turn. What is the next move?"

    return system_instruction + "\n\n" + user_query

## 3. Parsing and Recovery: The parse_llm_output Function
def parse_llm_output(llm_output: str, board: chess.Board) -> Optional[str]:
    # 1. Clean the output: Look for text that might be a move, then strip whitespace/punctuation.
    
    # Try to extract the move based on common formats (e.g., UCT, algebraic, or just the word itself)
    # The assignment encourages you to get the output that you want in a format that you'll be able to parse
    
    potential_move_string = llm_output.strip().split()[0] # Simplistic: grabs the first word/token
    
    # 2. Validate the move against the board's legal moves
    try:
        # First, try to convert the string to a valid chess move object.
        # It's safest to try parsing it as UCI first, then maybe algebraic.
        
        # a. Try UCI (e.g., 'e2e4')
        move = chess.Move.from_uci(potential_move_string)
        
        # b. Check if it's a legal move
        if move in board.legal_moves:
            return move.uci() # Return the valid UCI string
        
    except ValueError:
        # The string was not valid UCI. You could add logic here to try parsing as algebraic (e.g., 'Nf3')
        # However, enforcing UCI in the prompt is generally easier for programmatic parsing.
        pass
    
    # If the move is not found or is illegal, return None to trigger recovery.
    return None

## 4. Implementing the Recovery Method
def main_game_loop():
    board = chess.Board()
    
    while not board.is_game_over():
        # ... logic for who's turn it is ...
        
        move_result = None
        # Try up to 3 times for a valid move
        for attempt in range(3):
            move_result = get_llm_move(board)
            if move_result:
                break
            
            # --- Recovery Strategy ---
            # Re-prompting with an explanation:
            # You can adjust the prompt with what went wrong.
            # e.g., prompt += "The last move 'xyz' was illegal. Please try again with a legal move."
            
        if move_result:
            # Apply the valid move
            board.push_uci(move_result)
        else:
            # Critical failure: Fallback to an unprompted move (e.g., random bot)
            print("LLM failed to produce a valid move after all retries. Falling back to random move.")
            # Example fallback:
            import random
            random_move = random.choice(list(board.legal_moves)).uci()
            board.push_uci(random_move)
            # You must log this event for step 2 of the refinement stage!
            
        # ... continue game loop
# Add this at the very end of llm_chess_bot.py
if __name__ == "__main__":
    import sys
    
    board = chess.Board()
    
    # UCI protocol loop
    while True:
        try:
            command = input().strip()
            
            if command == "uci":
                print("id name LLM Chess Bot")
                print("id author Your Name")
                print("uciok")
                
            elif command == "isready":
                print("readyok")
                
            elif command.startswith("position"):
                parts = command.split()
                if "startpos" in parts:
                    board = chess.Board()
                    # Apply moves if any
                    if "moves" in parts:
                        moves_index = parts.index("moves") + 1
                        for move_str in parts[moves_index:]:
                            board.push_uci(move_str)
                elif "fen" in parts:
                    fen_index = parts.index("fen") + 1
                    fen_parts = parts[fen_index:fen_index+6]
                    fen = " ".join(fen_parts)
                    board = chess.Board(fen)
                    
            elif command.startswith("go"):
                # Get the best move from your LLM
                move = get_llm_move_for_tournament(board)
                if move:
                    print(f"bestmove {move.uci()}")
                else:
                    # Fallback to random move
                    import random
                    legal_moves = list(board.legal_moves)
                    if legal_moves:
                        random_move = random.choice(legal_moves)
                        print(f"bestmove {random_move.uci()}")
                    
            elif command == "quit":
                break
                
        except EOFError:
            break
        except Exception as e:
            print(f"info string Error: {e}", file=sys.stderr)
            continue