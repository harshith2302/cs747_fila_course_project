from minichess.chess.fastchess import Chess
from .base_agent import BaseAgent
import random
from minichess.chess.fastchess_utils import piece_matrix_to_legal_moves

PIECE_VALUES = {0: 100, 1: 320, 2: 330, 3: 500, 4: 900, 5: 20000}

class Task4Agent(BaseAgent):
    def __init__(self, name="Task4Agent"):
        super().__init__(name)
        self.my_color = None
        self.pst = {
            
        }
        self.pst = {
            0: [  # Pawn
                [0, 0, 0, 0],
                [200, 200, 200, 200],  
                [100, 100, 110, 110],
                [40, 40, 50, 50],
                [15, 15, 20, 20]
            ],
            1: [  # Knight
                [-50, -40, -30, -50],
                [-40, 5, 20, -40],
                [-30, 20, 30, -30],
                [-40, 5, 20, -40],
                [-50, -40, -30, -50]
            ],
            2: [  # Bishop
                [-20, -10, -10, -20],
                [-10, 15, 15, -10],
                [-10, 20, 20, -10],
                [-10, 15, 15, -10],
                [-20, -10, -10, -20]
            ],
            3: [  # Rook
                [0, 10, 15, 0],
                [20, 25, 25, 20],
                [10, 15, 15, 10],
                [5, 10, 10, 5],
                [10, 10, 10, 10]
            ],
            4: [  # Queen
                [-20, -10, -10, -20],
                [-10, 10, 15, -10],
                [-10, 15, 25, -10],
                [-10, 10, 15, -10],
                [-20, -10, -10, -20]
            ],
            5: [  # King
                [-40, -50, -50, -40],
                [-40, -50, -50, -40],
                [-40, -50, -50, -40],
                [-30, -40, -40, -30],
                [30, 20, 10, 20]
            ]
        }

    def move(self, chess_obj: Chess):
        
        moves, proms = chess_obj.legal_moves()
        legal_moves = piece_matrix_to_legal_moves(moves, proms)
        
        if not legal_moves:
            return None
        
        self.my_color = chess_obj.turn
        
        
        num_moves = len(legal_moves)
        piece_count = self.count_pieces(chess_obj)
        
        
        if piece_count <= 6:  
            depth = 5
        elif piece_count <= 8:
            depth = 4
        elif num_moves <= 10:
            depth = 4
        elif num_moves <= 18:
            depth = 4
        else:
            depth = 3
        
        
        legal_moves = self.order_moves(chess_obj, legal_moves)
        
        best_move = None
        best_value = float('-inf')
        alpha = float('-inf')
        beta = float('inf')
        
       
        search_limit = min(35, len(legal_moves))
        
        for move in legal_moves[:search_limit]:
            chess_copy = chess_obj.copy()
            (i, j), (dx, dy), promotion = move
            chess_copy.make_move(i, j, dx, dy, promotion)
            
            value = self.minimax(chess_copy, depth - 1, alpha, beta, False)
            
            if value > best_value:
                best_value = value
                best_move = move
            
            alpha = max(alpha, value)
            
            
            if best_value > 60000:
                break
        
        return best_move if best_move else random.choice(legal_moves)

    def count_pieces(self, chess_obj: Chess):
        
        count = 0
        for i in range(5):
            for j in range(4):
                if chess_obj.any_piece_at(i, j) != (-1, -1):
                    count += 1
        return count

    def order_moves(self, chess_obj: Chess, legal_moves):
        
        scored_moves = []
        
        for move in legal_moves:
            (i, j), (dx, dy), promotion = move
            score = 0
            
            
            if promotion != -1:
                score = 200000
                if promotion == 4:  
                    score += 100000
                scored_moves.append((score, move))
                continue
            
            piece_info = chess_obj.any_piece_at(i, j)
            if piece_info != (-1, -1):
                attacker_type, _ = piece_info
                target_i, target_j = i + dx, j + dy
                target_info = chess_obj.any_piece_at(target_i, target_j)
                
                
                if target_info != (-1, -1):
                    victim_type, victim_color = target_info
                    if victim_color != chess_obj.turn:
                        victim_value = PIECE_VALUES.get(victim_type, 0)
                        attacker_value = PIECE_VALUES.get(attacker_type, 0)
                        score = 50000 + 10 * victim_value - attacker_value // 10
                
               
                if attacker_type == 0:
                    advancement = abs(dx)
                    score += 200 * advancement
                   
                    if (chess_obj.turn == 1 and target_i <= 1) or (chess_obj.turn == 0 and target_i >= 3):
                        score += 10000
                
                
                score += self.get_pst_value(target_i, target_j, attacker_type, chess_obj.turn)
            
            scored_moves.append((score, move))
        
        scored_moves.sort(reverse=True, key=lambda x: x[0])
        return [move for _, move in scored_moves]

    def minimax(self, chess_obj: Chess, depth: int, alpha: float, beta: float, maximizing: bool):
        
        game_result = chess_obj.game_result()
        if game_result is not None:
            if game_result == 1:
                return 100000 if self.my_color == 1 else -100000
            elif game_result == -1:
                return 100000 if self.my_color == 0 else -100000
            else:
                return 0
        
        if depth == 0:
            return self.evaluate_position(chess_obj)
        
        moves, proms = chess_obj.legal_moves()
        legal_moves = piece_matrix_to_legal_moves(moves, proms)
        
        if not legal_moves:
            return 0
        
        
        if depth >= 3 and len(legal_moves) > 30:
            legal_moves = self.quick_order_moves(chess_obj, legal_moves)[:30]
        elif depth == 2 and len(legal_moves) > 35:
            legal_moves = self.quick_order_moves(chess_obj, legal_moves)[:35]
        elif depth >= 2:
            legal_moves = self.quick_order_moves(chess_obj, legal_moves)
        
        if maximizing:
            max_eval = float('-inf')
            for move in legal_moves:
                chess_copy = chess_obj.copy()
                (i, j), (dx, dy), promotion = move
                chess_copy.make_move(i, j, dx, dy, promotion)
                
                eval_score = self.minimax(chess_copy, depth - 1, alpha, beta, False)
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for move in legal_moves:
                chess_copy = chess_obj.copy()
                (i, j), (dx, dy), promotion = move
                chess_copy.make_move(i, j, dx, dy, promotion)
                
                eval_score = self.minimax(chess_copy, depth - 1, alpha, beta, True)
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                
                if beta <= alpha:
                    break
            return min_eval

    def quick_order_moves(self, chess_obj: Chess, legal_moves):
        
        promotions = []
        good_captures = []
        pawn_advances = []
        others = []
        
        for move in legal_moves:
            (i, j), (dx, dy), promotion = move
            
            if promotion != -1:
                promotions.append(move)
                continue
            
            target_i, target_j = i + dx, j + dy
            target_info = chess_obj.any_piece_at(target_i, target_j)
            
            
            if target_info != (-1, -1):
                _, victim_color = target_info
                if victim_color != chess_obj.turn:
                    good_captures.append(move)
                    continue
            
            
            piece_info = chess_obj.any_piece_at(i, j)
            if piece_info != (-1, -1):
                piece_type, _ = piece_info
                if piece_type == 0 and abs(dx) > 0:
                    pawn_advances.append(move)
                    continue
            
            others.append(move)
        
        return promotions + good_captures + pawn_advances + others

    def evaluate_position(self, chess_obj: Chess):
        
        score = 0
        my_material = 0
        opp_material = 0
        my_pieces = 0
        opp_pieces = 0
        
        
        for i in range(5):
            for j in range(4):
                piece_info = chess_obj.any_piece_at(i, j)
                if piece_info != (-1, -1):
                    piece_type, color = piece_info
                    if piece_type not in PIECE_VALUES:
                        continue
                    
                    mat_val = PIECE_VALUES[piece_type]
                    pos_val = self.get_pst_value(i, j, piece_type, color)
                    
                    if color == self.my_color:
                        score += mat_val + pos_val
                        my_material += mat_val
                        my_pieces += 1
                        
                        
                        if piece_type == 0:
                            if (color == 1 and i <= 2) or (color == 0 and i >= 2):
                                score += 120
                            if (color == 1 and i == 0) or (color == 0 and i == 4):
                                score += 300  
                    else:
                        score -= mat_val + pos_val
                        opp_material += mat_val
                        opp_pieces += 1
                        
                        
                        if piece_type == 0:
                            if (self.my_color == 1 and i >= 2) or (self.my_color == 0 and i <= 2):
                                score -= 100
        
        material_diff = my_material - opp_material
        if material_diff > 0:
            score += material_diff * 3  
        elif material_diff < 0:
            score += material_diff * 2

        if my_pieces > opp_pieces:
            score += 100 * (my_pieces - opp_pieces)
        
        moves, proms = chess_obj.legal_moves()
        mobility = len(piece_matrix_to_legal_moves(moves, proms))
        
        if chess_obj.turn == self.my_color:
            score += mobility * 8
        else:
            score -= mobility * 8
        
        return score
    
    def get_pst_value(self, i: int, j: int, piece_type: int, color: int):
        if piece_type not in self.pst:
            return 0
        row = i if color == 1 else 4 - i
        return self.pst[piece_type][row][j]

    def reset(self):
        self.my_color = None