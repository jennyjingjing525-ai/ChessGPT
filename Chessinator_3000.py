#!/usr/bin/env python
import chess
import random
import sys
import graphviz

# get the board
board = chess.Board()
# print("--- Initial Board ---")
# print(board)

# evaluation function
# print("--- Evaluation Function ---")
def evaluate_board(board):
    """
    Evaluates the board state from White's perspective based on material count.
    A positive score is good for White, a negative score is good for Black.
    Handles checkmate and draw conditions.
    """
    # 1. Handle checkmate: the ultimate evaluation
    if board.is_checkmate():
        # If it's White's turn, Black just delivered checkmate. Black wins.
        if board.turn == chess.WHITE:
            return -float('inf')
        # If it's Black's turn, White just delivered checkmate. White wins.
        else:
            return float('inf')

    # 2. Handle draws (stalemate, insufficient material, etc.)
    if board.is_stalemate() or board.is_insufficient_material() or board.is_seventyfive_moves():
        return 0

    # 3. Calculate material score if the game is ongoing
    # Standard piece values
    piece_values = {
        chess.PAWN: 1,
        chess.KNIGHT: 3,
        chess.BISHOP: 3,
        chess.ROOK: 5,
        chess.QUEEN: 9,
        chess.KING: 0  # King has no material value
    }

    total_score = 0
    # Iterate through all 64 squares of the board
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece is not None:
            # Get the piece's value from our dictionary
            value = piece_values.get(piece.piece_type)
            
            # Add value for white pieces, subtract for black pieces
            if piece.color == chess.WHITE:
                total_score += value
            else:
                total_score -= value
                
    return total_score

def find_best_move(board):
    """
    Finds the best move using the alpha-beta algorithm.
    """
    # 1. Determine if we are maximizing or minimizing
    # Your evaluate_board is from White's perspective.
    # So, White is the maximizing player, Black is the minimizing player.
    is_maximizing = (board.turn == chess.WHITE)
    
    # 2. Build the search tree (using depth=4, like in your 'draw' example)
    # Note: Your build_tree randomly samples 3 moves, so it's not a full
    # search, but we will use your function as-is.
    root_node = build_tree(board, depth=4, is_maximizing=is_maximizing)

    # 3. Run the alpha-beta search
    initial_alpha = -float('inf')
    initial_beta = float('inf')
    best_score, best_move_san = alpha_beta(root_node, initial_alpha, initial_beta, is_maximizing)

    # 4. Convert the best move to UCI format
    if best_move_san:
        try:
            # board.parse_san() converts "Nf3" to a Move object
            move_obj = board.parse_san(best_move_san)
            # .uci() converts the Move object to "g1f3"
            return move_obj.uci()
        except Exception:
            # If anything goes wrong (e.g., parsing error), just make a random move
            return make_random_move(board)
    else:
        # Fallback if no move is found (e.g., checkmate/stalemate at root)
        return make_random_move(board)
    
# Build the Tree Recursively
def build_tree(board, depth, is_maximizing):
    # Base case: if we are at the maximum depth, stop and return the node
    if depth == 0:
        return {'board': board.fen(), 'score': evaluate_board(board), 'children': []}

    # --- This is the integrated "fix" ---
    legal_moves = list(board.legal_moves)
    if not legal_moves:
        # If there are no moves, we are also at a leaf node
        return {'board': board.fen(), 'score': evaluate_board(board), 'children': []}

    # Randomly select up to 5 moves to build the next level of the tree
    num_moves_to_sample = min(5, len(legal_moves))
    random_moves_to_explore = random.sample(legal_moves, k=num_moves_to_sample)

    # --- End of the fix ---

    # The rest of the function builds the tree structure using the random moves
    current_node = {'board': board.fen(), 'children': []}
    for move in random_moves_to_explore:
        temp_board = board.copy()
        temp_board.push(move)
        
        # Recursively call build_tree to create the rest of the branch
        child_node = build_tree(temp_board, depth - 1, not is_maximizing)
        child_node['move_san'] = board.san(move)
        current_node['children'].append(child_node)
        
    return current_node

def make_random_move(b: chess.Board):
    '''Returns a random legal move'''
    # Get all legal moves for the current board state
    legal_moves = list(b.legal_moves)
    # If there are legal moves, pick one at random
    if legal_moves:
        return random.choice(list(legal_moves))
    # If there are no legal moves, return None
    return None

#Visulazation
# 1.draw notes and edges
dot = graphviz.Digraph(comment='Minimax Tree')

def draw_tree(dot, node, parent_id=None):
    # Create a unique ID for the current node
    node_id = str(id(node)) 

    # At the leaf, label with the final score
    if not node['children']:
        score = node.get('score', 0)
        dot.node(node_id, label=str(score))
    else:
        # Placeholder label for internal nodes
        dot.node(node_id, label='?')

    # Connect to parent
    if parent_id:
        move_label = node.get('move_san', '')
        dot.edge(parent_id, node_id, label=move_label)

    # Recurse for children
    for child in node['children']:
        draw_tree(dot, child, parent_id=node_id)

# 2.Implement and Apply Minimax:After building the tree, call draw_tree(dot, root_node)
def minimax(node, dot, is_maximizing):
    if not node['children']:
        return node['score'] # Return score from leaf

    node_id = str(id(node))

    if is_maximizing:
        max_eval = -float('inf')
        for child in node['children']:
            eval = minimax(child, dot, False)
            max_eval = max(max_eval, eval)
        dot.node(node_id, label=str(max_eval)) # Update the node's label
        return max_eval
    else:
        min_eval = float('inf')
        for child in node['children']:
            eval = minimax(child, dot, True)
            min_eval = min(min_eval, eval)
        dot.node(node_id, label=str(min_eval)) # Update the node's label
        return min_eval

# 3. Visualizing Alpha-Beta Pruning
pruned_nodes = set()
def add_subtree_to_pruned(node, pruned_set):
    """Recursively add a node and all its descendants to the pruned set"""
    node_id = str(id(node))
    pruned_set.add(node_id)
    for child in node['children']:
        add_subtree_to_pruned(child, pruned_set)

def alpha_beta(node, alpha, beta, is_maximizing):
    if not node['children']: # Base case: if it's a leaf node
        # At a leaf, there's no move, just a score
        return node['score'], None 

    best_move = None # Keep track of the best move found so far

    if is_maximizing:
        max_eval = -float('inf')
        children = node['children']
        for i, child in enumerate(children):
            # The recursive call now returns a tuple (score, move)
            eval, move = alpha_beta(child, alpha, beta, False) 
            if eval > max_eval:
                max_eval = eval
                # This child's move is currently the best one
                best_move = child.get('move_san') 
            
            alpha = max(alpha, eval)
            if beta <= alpha:
                for remaining_child in children[i+1:]:
                    add_subtree_to_pruned(remaining_child, pruned_nodes)
                break 
        return max_eval, best_move # Return both the score and the best move
    
    else: # Minimizing player
        min_eval = float('inf')
        children = node['children']
        for i, child in enumerate(children):
            eval, move = alpha_beta(child, alpha, beta, True)
            if eval < min_eval:
                min_eval = eval
                best_move = child.get('move_san')

            beta = min(beta, eval)
            if beta <= alpha:
                for remaining_child in children[i+1:]:
                    add_subtree_to_pruned(remaining_child, pruned_nodes)
                break
        return min_eval, best_move # Return both

def color_pruned_branches(dot, node, parent_id=None):
    node_id = str(id(node))
    # Check if this node was pruned
    if node_id in pruned_nodes:
        dot.node(node_id, color='gray', fontcolor='gray')
        if parent_id:
            dot.edge(parent_id, node_id, color='gray')

    # Recurse for children
    for child in node['children']:
        color_pruned_branches(dot, child, parent_id=node_id)

def uci(msg: str):
    '''Returns result of UCI protocol given passed message'''
    if msg == "uci":
        print("id name Chessinator_3000")
        print("id author Zhaoyu Li")
        print("uciok")
    elif msg == "isready":
        print("readyok")
    elif msg.startswith("position startpos moves"):
        board.clear()
        board.set_fen(chess.STARTING_FEN)
        moves = msg.split()[3:]
        for move in moves:
            board.push(chess.Move.from_uci(move))
    elif msg.startswith("position fen"):
        fen = msg.removeprefix("position fen ")
        board.set_fen(fen)
    elif msg.startswith("go"):
        move = find_best_move(board) # This now calls your AI!
        print(f"bestmove {move}")
    elif msg == "quit":
        sys.exit(0)
    return
    
def main():
    '''Expects to forever be passed UCI messages'''
    try:
        while True:
            uci(input())
    except Exception:
        print("Fatal Error")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == 'draw':
        print("Starting alpha-beta visualization process...")
        
         # FIX #1: Set the board to the Ruy Lopez opening with White to move.
        board = chess.Board("r1bqkbnr/pppp1ppp/2n5/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 3 3")
        
        # FIX #2: Ensure all initial calls start with the maximizing player (White).
        root_node = build_tree(board, depth=4, is_maximizing=True)

        dot = graphviz.Digraph(comment='Alpha-Beta Tree')
        draw_tree(dot, root_node)
        
        # FIX #3: Run alpha-beta and capture the best move.
        initial_alpha = -float('inf')
        initial_beta = float('inf')
        final_value, best_move = alpha_beta(root_node, initial_alpha, initial_beta, True)
  
        # 4. Color the pruned branches gray
        color_pruned_branches(dot, root_node)
        
        # 5. Update node labels with the final scores
        # And finally, update the minimax call to is_maximizing=True
        minimax(root_node, dot, True)

        # 6. Add the new, more specific title
        opening_name = "Ruy Lopez"
        title_string = f'{opening_name} Opening: Alpha-Beta Pruning Result\\n'
        title_string += f'Final Evaluation: {final_value} | Recommended Move: {best_move}'
        dot.attr(label=title_string, fontsize='20')
        
        dot.render('alpha_beta_tree', view=True, cleanup=True, format='png')
        # print("Visualization saved to alpha_beta_tree.png")

    else:
        # If no "draw" argument, run the UCI engine
        main()