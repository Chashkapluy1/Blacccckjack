from enum import Enum, auto
from typing import List, Optional
from .shoe_manager import ShoeManager

class GameState(Enum):
    WAITING_FOR_DEAL = auto()
    DEALING = auto()
    PLAYER_TURN = auto()
    DEALER_TURN = auto()
    ROUND_OVER = auto()

class BlackjackEngine:
    """
    Finite State Machine (FSM) for Blackjack logic and hand management.
    Handles score calculation and state transitions.
    """
    def __init__(self, shoe_manager: ShoeManager):
        self.shoe = shoe_manager
        self.state = GameState.WAITING_FOR_DEAL
        self.player_hands: List[List[str]] = [[]] # Support for splits later
        self.dealer_hand: List[str] = []
        
    def reset_round(self):
        """Prepares for a new round."""
        self.player_hands = [[]]
        self.dealer_hand = []
        self.state = GameState.WAITING_FOR_DEAL
        print("[Engine] Round reset. Waiting for new deal.")

    def add_card_to_player(self, rank: str, hand_idx: int = 0):
        """Adds a card to player's hand and informs shoe manager."""
        self.player_hands[hand_idx].append(rank)
        self.shoe.burn_card(rank)

    def add_card_to_dealer(self, rank: str):
        """Adds a card to dealer's hand and informs shoe manager."""
        self.dealer_hand.append(rank)
        self.shoe.burn_card(rank)

    def calculate_score(self, hand: List[str]) -> int:
        """Calculates hand total, handling Aces as 1 or 11."""
        score = 0
        aces = 0
        
        values = {
            '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9,
            '10': 10, 'J': 10, 'Q': 10, 'K': 10, 'A': 11
        }
        
        for rank in hand:
            if rank == 'A':
                aces += 1
            score += values.get(rank, 0)
            
        # Adjust for Aces
        while score > 21 and aces > 0:
            score -= 10
            aces -= 1
            
        return score

    def update_state(self, new_state: GameState):
        """Transitions the FSM."""
        if self.state != new_state:
            print(f"[Engine] State transition: {self.state.name} -> {new_state.name}")
            self.state = new_state

if __name__ == "__main__":
    from .shoe_manager import ShoeManager
    sm = ShoeManager()
    engine = BlackjackEngine(sm)
    
    # Test Hand: A + 5 + 7
    engine.add_card_to_player('A')
    engine.add_card_to_player('5')
    print(f"Score (A, 5): {engine.calculate_score(engine.player_hands[0])}") # 16
    
    engine.add_card_to_player('7')
    print(f"Score (A, 5, 7): {engine.calculate_score(engine.player_hands[0])}") # 13
