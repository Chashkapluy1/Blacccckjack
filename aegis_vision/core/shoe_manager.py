import threading
from typing import List, Dict
import config

class ShoeManager:
    """
    AEGIS DOMINATOR V3.0: High-accuracy deck tracking and Hi-Lo counting.
    """
    def __init__(self, num_decks: int = config.NUM_DECKS):
        self.num_decks = num_decks
        self.cards_per_deck = 52
        self.total_cards = num_decks * self.cards_per_deck
        self._lock = threading.Lock()
        self.reset_shoe()

    def reset_shoe(self):
        """Resets the shoe state to 0."""
        with self._lock:
            self.burned_cards: List[str] = []
            self.running_count = 0
            self.last_update_time = 0
            self.cards_in_last_sec = 0
            print(f"[ShoeManager] Shoe Reset: {self.num_decks} decks.")

    def add_card(self, rank: str):
        """
        Updates running count securely with Burst Protection.
        """
        import time
        val = config.HI_LO_VALUES.get(rank, 0)
        
        with self._lock:
            now = time.time()
            if now - self.last_update_time > 1.0:
                self.cards_in_last_sec = 0
                self.last_update_time = now
            
            self.cards_in_last_sec += 1
            
            # BURST PROTECTION: Не даем сжечь больше 10 карт в секунду (глюк детектора)
            if self.cards_in_last_sec > 10:
                print(f"[ShoeManager] ⚠️ ANOMALY DETECTED: Ignored burst update for {rank}")
                return

            self.burned_cards.append(rank)
            self.running_count += val

    def get_decks_remaining(self) -> float:
        """Approximates the number of decks remaining in the shoe."""
        rem_cards = self.total_cards - len(self.burned_cards)
        return max(0.5, rem_cards / self.cards_per_deck)

    def get_true_count(self) -> float:
        """Calculates True Count = Running Count / Decks Remaining."""
        with self._lock:
            decks_rem = self.get_decks_remaining()
            return self.running_count / decks_rem

    def get_stats(self) -> Dict:
        """Returns the complete audit state."""
        with self._lock:
            tc = self.get_true_count()
            return {
                "running_count": self.running_count,
                "true_count": round(tc, 2),
                "decks_remaining": round(self.get_decks_remaining(), 2),
                "penetration": round((len(self.burned_cards) / self.total_cards) * 100, 1)
            }

