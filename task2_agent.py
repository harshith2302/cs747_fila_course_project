from minichess.chess.fastchess import Chess
from .base_agent import BaseAgent
from minichess.chess.fastchess_utils import piece_matrix_to_legal_moves
import random

PIECE_VALUES = {0: 2, 1: 4, 2: 4, 3: 7, 4: 11, 5: 1000}

class Task2Agent(BaseAgent):
    def __init__(self, name="Task2Agent"):
        super().__init__(name)

    def move(self, chess_obj: Chess):
        moves, proms = chess_obj.legal_moves()
        legal_moves = piece_matrix_to_legal_moves(moves, proms)
        best_score = -float("inf")
        best_moves = []
        player_color = chess_obj.turn

        for move in legal_moves:
            clone = chess_obj.copy()
            (i, j), (dx, dy), promotion = move
            clone.make_move(i, j, dx, dy, promotion)
            score = self.minimax(clone, 2, False, -1e9, 1e9, player_color)

            if score > best_score:
                best_score = score
                best_moves = [move]
            elif score == best_score:
                best_moves.append(move)

        return random.choice(best_moves)

    def minimax(self, chess_obj, depth, maximizing, alpha, beta, player_color):
        winner = chess_obj.game_result()
        if winner is not None:
            if (player_color == 1 and winner == 1) or (player_color == 0 and winner == -1):
                return 10000
            elif (player_color == 1 and winner == -1) or (player_color == 0 and winner == 1):
                return -10000
            return 0

        if depth == 0:
            return self.evaluate(chess_obj, player_color)

        moves, proms = chess_obj.legal_moves()
        legal_moves = piece_matrix_to_legal_moves(moves, proms)
        if not legal_moves:
            return self.evaluate(chess_obj, player_color)

        if maximizing:
            value = -1e9
            for move in legal_moves:
                clone = chess_obj.copy()
                (i, j), (dx, dy), promotion = move
                clone.make_move(i, j, dx, dy, promotion)
                val = self.minimax(clone, depth - 1, False, alpha, beta, player_color)
                value = max(value, val)
                alpha = max(alpha, val)
                if beta <= alpha:
                    break
            return value
        else:
            value = 1e9
            for move in legal_moves:
                clone = chess_obj.copy()
                (i, j), (dx, dy), promotion = move
                clone.make_move(i, j, dx, dy, promotion)
                val = self.minimax(clone, depth - 1, True, alpha, beta, player_color)
                value = min(value, val)
                beta = min(beta, val)
                if beta <= alpha:
                    break
            return value

    def evaluate(self, chess_obj, player_color):
        score = 0
        for i in range(5):
            for j in range(4):
                res = chess_obj.any_piece_at(i, j)
                if res is None or res[0] == -1:
                    continue
                piece_type, color = res
                val = PIECE_VALUES[piece_type]
                if piece_type == 0 and ((color == 1 and i == 0) or (color == 0 and i == 4)):
                    val += 6
                score += val if color == player_color else -val
        return score