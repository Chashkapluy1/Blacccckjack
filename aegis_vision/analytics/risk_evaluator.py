from typing import List, Dict, Tuple, Optional
import config

class RiskEvaluator:
    """
    AEGIS DOMINATOR V3.0 Final Audit: Bulletproof Mathematics.
    Integrated I-18 priority and penetration warnings.
    """
    
    # I-18 Thresholds (Catch and Deviate)
    I18 = {
        "INSURANCE": 3.0,
        "16_vs_10": 0.0,
        "15_vs_10": 4.0,
        "TT_vs_6": 4.0,
        "TT_vs_5": 5.0,
        "10_vs_10": 4.0,
        "12_vs_3": 2.0,
        "12_vs_2": 3.0,
        "11_vs_A": 1.0,
        "9_vs_2": 1.0,
        "10_vs_A": 4.0,
        "9_vs_7": 3.0,
        "16_vs_9": 5.0,
        "13_vs_2": -1.0,
        "12_vs_4": 0.0,
        "12_vs_5": -2.0,
        "12_vs_6": -1.0,
        "13_vs_3": -2.0,
    }

    COL_MAP = {'2':0, '3':1, '4':2, '5':3, '6':4, '7':5, '8':6, '9':7, '10':8, 'J':8, 'Q':8, 'K':8, 'A':9}

    # Basic Strategy Matrix
    HARD_STRATEGY = {
        8:  ['H','H','H','H','H', 'H','H','H','H','H'],
        9:  ['H','D','D','D','D', 'H','H','H','H','H'],
        10: ['D','D','D','D','D', 'D','D','D','H','H'],
        11: ['D','D','D','D','D', 'D','D','D','D','H'],
        12: ['H','H','S','S','S', 'H','H','H','H','H'],
        13: ['S','S','S','S','S', 'H','H','H','H','H'],
        14: ['S','S','S','S','S', 'H','H','H','H','H'],
        15: ['S','S','S','S','S', 'H','H','H','H','H'],
        16: ['S','S','S','S','S', 'H','H','H','H','H'],
        17: ['S','S','S','S','S', 'S','S','S','S','S'],
    }

    @staticmethod
    def get_action(player_total: int, dealer_upcard: str, true_count: float, decks_rem: float, is_soft: bool = False, is_pair: bool = False) -> str:
        """
        Final Strategy Engine: I-18 Priority -> Basic Strategy Fallback.
        """
        d_up = dealer_upcard.upper()
        if d_up not in RiskEvaluator.COL_MAP: return "ЖДИТЕ..."
        
        # 1. Penetration Check Warning
        suffix = " (!!!)" if decks_rem < config.PENETRATION_THRESHOLD else ""
        
        # 2. Insurance Deviation (Highest Priority)
        if d_up == 'A' and true_count >= RiskEvaluator.I18["INSURANCE"]:
            return "СТРАХОВКА" + suffix

        # 3. Illustrious 18 Deviations
        if not is_soft:
            if is_pair and player_total == 20:
                if d_up == '6' and true_count >= 4: return "СПЛИТ" + suffix
                if d_up == '5' and true_count >= 5: return "СПЛИТ" + suffix

            if player_total == 16:
                if d_up == '10' and true_count >= 0: return "ХВАТИТ" + suffix
                if d_up == '9' and true_count >= 5: return "ХВАТИТ" + suffix
            
            if player_total == 15 and d_up == '10' and true_count >= 4: return "ХВАТИТ" + suffix

            if player_total == 12:
                if d_up == '2' and true_count >= 3: return "ХВАТИТ" + suffix
                if d_up == '3' and true_count >= 2: return "ХВАТИТ" + suffix
                if d_up == '4' and true_count < 0: return "ЕЩЁ" + suffix
                if d_up == '5' and true_count < -2: return "ЕЩЁ" + suffix
                if d_up == '6' and true_count < -1: return "ЕЩЁ" + suffix

            # 10s and 9s Doubling
            if player_total == 10:
                if d_up == '10' and true_count >= 4: return "УДВОИТЬ" + suffix
                if d_up == 'A' and true_count >= 4: return "УДВОИТЬ" + suffix
            if player_total == 9:
                if d_up == '2' and true_count >= 1: return "УДВОИТЬ" + suffix
                if d_up == '7' and true_count >= 3: return "УДВОИТЬ" + suffix

        # 4. Fallback to Basic Strategy
        col = RiskEvaluator.COL_MAP[d_up]
        
        # H17 adjustments for Basic Strategy (Dealer hits Soft 17)
        if config.GAME_RULES.get("H17", False):
            if is_soft and player_total == 19 and col == 4: # Soft 19 vs 6
                return "УДВОИТЬ" + suffix
            if not is_soft and player_total == 11 and d_up == 'A': # 11 vs A
                return "УДВОИТЬ" + suffix
            
        if is_soft:
            if player_total >= 19: return "ХВАТИТ" + suffix
            if player_total == 18: return "ХВАТИТ" if col <= 6 else "ЕЩЁ"
            return "ЕЩЁ" + suffix
        
        if player_total <= 8: return "ЕЩЁ" + suffix
        if player_total >= 17: return "ХВАТИТ" + suffix
        
        move_map = {'H': 'ЕЩЁ', 'S': 'ХВАТИТ', 'D': 'УДВОИТЬ', 'P': 'СПЛИТ'}
        char = RiskEvaluator.HARD_STRATEGY.get(player_total, ['H']*10)[col]
        return move_map[char] + suffix



    @staticmethod
    def calculate_bust_prob(player_total: int, true_count: float) -> float:
        """ Simplified statistical model: Bust chance increases with TC and Total. """
        if player_total >= 21: return 1.0
        if player_total < 12: return 0.0
        
        base_probs = {12: 0.31, 13: 0.39, 14: 0.46, 15: 0.54, 16: 0.62, 17: 0.69, 18: 0.77, 19: 0.85, 20: 0.92}
        prob = base_probs.get(player_total, 0.5)
        # Higher TC = more high cards = higher bust probability
        # TC +1 increases bust chance by ~2%
        return min(0.99, prob + (true_count * 0.02))

class BettingEngine:
    @staticmethod
    def get_recommended_bet(true_count: float, unit_size: int = 10) -> str:
        # Kelly-lite Spread
        if true_count <= 1: return f"{unit_size}"
        if true_count >= 6: return f"{unit_size * 12}" # High Aggression
        units = int(1 + (true_count * 2))
        return f"{unit_size * units} ({units}u)"



if __name__ == "__main__":
    # Test logic
    print(f"BS (Player 12 vs Dealer 2): {RiskEvaluator.get_basic_strategy(12, '2')}") # HIT
    print(f"BS (Player 16 vs Dealer 6): {RiskEvaluator.get_basic_strategy(16, '6')}") # STAND
