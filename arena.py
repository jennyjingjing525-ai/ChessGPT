import chess
import time

# Import your bots
import random_chess_bot
import Chessinator_3000
import llm_chess_bot

# --- 1. Define Wrappers to Standardize Bots ---
# These wrappers ensure every bot takes a Board and returns a chess.Move object

def player_random(board):
    return random_chess_bot.make_random_move(board)

def player_minimax(board):
    # Chessinator returns a string ("e2e4"), we must convert to Object
    uci_str = Chessinator_3000.find_best_move(board)
    return chess.Move.from_uci(uci_str)

def player_llm(board):
    # The updated function now handles retries and fallbacks internally
    return llm_chess_bot.get_llm_move_for_tournament(board)

# --- 2. The Game Engine ---

def play_match(white_player, white_name, black_player, black_name):
    board = chess.Board()
    moves_history = []
    
    print(f"\n⚔️  STARTING MATCH: {white_name} (White) vs {black_name} (Black) ⚔️")
    print("-" * 60)

    while not board.is_game_over():
        # Determine who's turn it is
        if board.turn == chess.WHITE:
            player_func = white_player
            player_name = white_name
        else:
            player_func = black_player
            player_name = black_name

        # Get move
        print(f"{player_name} is thinking...", end="\r")
        try:
            start_time = time.time()
            move = player_func(board)
            duration = time.time() - start_time
        except Exception as e:
            print(f"\nCRITICAL ERROR: {player_name} crashed: {e}")
            break

        # Execute move
        if move in board.legal_moves:
            board.push(move)
            moves_history.append(move.uci())
            print(f"{'White' if board.turn == chess.BLACK else 'Black'} ({player_name}): {move.uci()} ({duration:.2f}s)")
        else:
            print(f"\n❌ ILLEGAL MOVE attempted by {player_name}: {move}")
            break

    # --- Game Over Results ---
    print("-" * 60)
    print("GAME OVER")
    print(f"Result: {board.result()}")
    print(f"Winner: {get_winner(board, white_name, black_name)}")
    print(f"Final FEN: {board.fen()}")
    print("-" * 60)

def get_winner(board, white_name, black_name):
    res = board.result()
    if res == "1-0": return white_name
    if res == "0-1": return black_name
    return "Draw"

# --- 3. The Tournament Schedule ---

if __name__ == "__main__":
    print("🏆 WELCOME TO THE AI CHESS SHOWCASE 🏆")
    print("Demonstrating the Evolution of Game AI")
    
    # Match 1: The Baseline (Random vs Random)
    input("\nPress Enter to start Match 1: Random vs Random...")
    play_match(player_random, "RandomBot_1", player_random, "RandomBot_2")
    
    # Match 2: Symbolic AI (Minimax vs Random)
    input("\nPress Enter to start Match 2: Minimax (The Pro) vs Random...")
    play_match(player_minimax, "Chessinator-3000", player_random, "RandomBot")

    # Match 3: Generative AI (LLM vs Minimax)
    input("\nPress Enter to start Match 3: LLM (The Newcomer) vs Minimax...")
    # Note: LLM is slower, so patience is required!
    play_match(player_llm, "ChessGPT", player_minimax, "Chessinator-3000")