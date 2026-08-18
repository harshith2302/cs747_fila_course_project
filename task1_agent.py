from minichess.chess.fastchess import Chess
from .base_agent import BaseAgent
from minichess.chess.fastchess_utils import piece_matrix_to_legal_moves
import random

PIECE_VALUES = {0: 2, 1: 4, 2: 4, 3: 7, 4: 10, 5: 0}

class Task1Agent(BaseAgent):
    def __init__(self, name="Task1Agent"):
        super().__init__(name)
    
    def move(self, chess_obj: Chess):
        moves, proms = chess_obj.legal_moves()
        legal_moves = piece_matrix_to_legal_moves(moves, proms)
        if not legal_moves:
            return random.choice(legal_moves)

        best_score = -float("inf")
        best_moves = []

        for move in legal_moves:
            (i, j), (dx, dy), promotion = move
            target = (i+dx, j+dy)
            captured = chess_obj.any_piece_at(*target)
            temp = chess_obj.copy() if hasattr(chess_obj, "copy") else chess_obj
            temp.make_move(i, j, dx, dy, promotion)
            result = temp.game_result()
            score = self.evaluate(temp, move, captured, chess_obj.turn, result)
            if score > best_score:
                best_score = score
                best_moves = [move]
            elif score == best_score:
                best_moves.append(move)

        return random.choice(best_moves)

    def evaluate(self, chess_obj, move, captured, my_color, result):
        opp_color = 1 - my_color
        score = 0
        
        if ((my_color == 1 and result == 1) or (my_color == 0 and result == -1)):
            score += 2000
        
        elif ((my_color == 1 and result == -1) or (my_color == 0 and result == 1)):
            score -= 2000
        
        elif result == 0:
            score -= 200  
        
        if captured is not None and captured[0] != -1 and captured[1] == opp_color:
            score += 20 * PIECE_VALUES[captured[0]]
        
        (i, j), (dx, dy), promotion = move
        if promotion != -1:
            score += 100
        
        for row in range(5):
            for col in range(4):
                res = chess_obj.any_piece_at(row, col)
                if res is None or res[0] == -1:
                    continue
                pt, color = res
                value = PIECE_VALUES.get(pt, 0)
                
                if pt == 4:
                    value += 20
                score += value if color == my_color else -value
        return score

    def reset(self):
        pass
