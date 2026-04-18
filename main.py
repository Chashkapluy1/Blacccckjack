import sys, time, threading, random, queue, keyboard, torch, cv2
import numpy as np
from PyQt6.QtWidgets import QApplication

import config
from aegis_vision.core.capture import ScreenCapturer
from aegis_vision.core.detector import CardDetector
from aegis_vision.core.shoe_manager import ShoeManager
from aegis_vision.analytics.risk_evaluator import RiskEvaluator, BettingEngine
from aegis_vision.ui.overlay import AegisOverlay

# Патч Torch
original_load = torch.load
torch.load = lambda *args, **kwargs: original_load(*args, weights_only=False, **kwargs)

class AegisDominatorV4:
    def __init__(self):
        print(f"[*] Инициализация AEGIS V4.2 TITAN")
        self.capturer = ScreenCapturer()
        self.detector = CardDetector(config.YOLO_MODEL_PATH)
        self.shoe = ShoeManager(config.NUM_DECKS)
        
        self.app = QApplication(sys.argv)
        self.hud = AegisOverlay()
        self.hud.signals.reset_hotkey.connect(self.handle_reset)
        
        self.frame_queue = queue.Queue(maxsize=1)
        self.is_running = False
        self.target_seat = config.DEFAULT_TARGET_SEAT
        
        self.burned_card_keys = set()
        self.card_history = [] # НОВОЕ: История для журнала
        
        self._setup_hotkeys()

    def _setup_hotkeys(self):
        for i in range(1, 8):
            keyboard.add_hotkey(f'alt+{i}', self._set_target_seat, args=[i])
        keyboard.add_hotkey('alt+s', self._save_dataset_frame)
        print("[*] Система готова. Alt+1-7 выбор места. Ctrl+R сброс. Alt+S сохранить кадр.")

    def _save_dataset_frame(self):
        """ Сохраняет текущий кадр для обучения нейросети """
        frame = self.capturer.get_frame()
        if frame is not None:
            filename = f"d:/Dev/Blasckjack/dataset_collector/images/frame_{int(time.time()*1000)}.jpg"
            cv2.imwrite(filename, frame)
            print(f"[DATASET] Сохранен кадр: {filename}")
        else:
            print("[DATASET] Ошибка: нет кадра для сохранения")

    def _set_target_seat(self, seat_id):
        self.target_seat = seat_id
        print(f"[!] Фокус на место: {seat_id}")

    def start(self):
        self.is_running = True
        self.capturer.start()
        threading.Thread(target=self._capture_worker, daemon=True).start()
        threading.Thread(target=self._processing_worker, daemon=True).start()
        self.hud.show()
        sys.exit(self.app.exec())

    def _capture_worker(self):
        while self.is_running:
            frame = self.capturer.get_frame()
            if frame is not None:
                if self.frame_queue.full():
                    try: self.frame_queue.get_nowait()
                    except: pass
                self.frame_queue.put(frame)
            time.sleep(0.01)

    def _processing_worker(self):
        print("[Vision] Анализ запущен...")
        last_debug_save = 0
        while self.is_running:
            try:
                frame = self.frame_queue.get(timeout=1)
            except: continue

            cards = self.detector.detect(frame)
            
            # РЕНТГЕН-ДИАГНОСТИКА В РЕАЛЬНОМ ВРЕМЕНИ
            if time.time() - last_debug_save > 3:
                debug_frame = frame.copy()
                for c in cards:
                    b = c['box']
                    # Рисуем рамку и подпись
                    cv2.rectangle(debug_frame, (int(b[0]), int(b[1])), (int(b[2]), int(b[3])), (0, 255, 0), 2)
                    cv2.putText(debug_frame, f"{c['label']}", (int(b[0]), int(b[1])-5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
                cv2.imwrite("vision_check.jpg", debug_frame)
                print(f"[Status] Вижу карт: {len(cards)}")
                last_debug_save = time.time()

            # ЛОГИКА СЖИГАНИЯ И ЖУРНАЛА
            for card in cards:
                card_id = f"{card['label']}_{card['owner']}_{card['seat_id']}"
                if card_id not in self.burned_card_keys:
                    self.shoe.add_card(card['rank'])
                    self.burned_card_keys.add(card_id)
                    
                    # ДОБАВЛЯЕМ В ЖУРНАЛ
                    self.card_history.append(card['label'])
                    print(f" 🔥 СЖЕЧЬ: {card['label']} (Сектор {card['seat_id']}) | ИС: {self.shoe.get_true_count():.2f}")

            stats = self.shoe.get_stats()
            dealer_cards = [c for c in cards if c['owner'] == 'dealer']
            my_cards = [c for c in cards if c['owner'] == 'player' and c['seat_id'] == self.target_seat]
            
            p_total, is_soft, is_pair = self._calculate_hand(my_cards)
            d_up = dealer_cards[0]['rank'] if dealer_cards else "2"
            
            # Passing all required arguments to RiskEvaluator
            if p_total > 0:
                raw_advice = RiskEvaluator.get_action(
                    player_total=p_total, 
                    dealer_upcard=d_up, 
                    true_count=stats["true_count"], 
                    decks_rem=stats["decks_remaining"], 
                    is_soft=is_soft, 
                    is_pair=is_pair
                )
            else:
                raw_advice = "ЖДУ КАРТ..."

            hud_data = {
                "true_count": stats["true_count"], 
                "running_count": stats["running_count"],
                "advice": raw_advice, 
                "bet": BettingEngine.get_recommended_bet(stats["true_count"]),
                "bust": RiskEvaluator.calculate_bust_prob(p_total, stats["true_count"]),
                "target_seat": self.target_seat,
                "history": self.card_history # ПЕРЕДАЕМ В HUD
            }
            self.hud.signals.update_data.emit(hud_data)
            time.sleep(0.01)

    def handle_reset(self):
        self.shoe.reset_shoe()
        self.burned_card_keys.clear()
        self.card_history = [] # ОЧИЩАЕМ ЖУРНАЛ ПРИ СБРОСЕ
        print("[!] ТУФЛЯ ЗАМЕНЕНА. СЧЕТ ОБНУЛЕН.")

    def _calculate_hand(self, cards) -> tuple:
        """
        Правильный расчет руки с учетом Soft Ace (Туз = 1 или 11).
        Возвращает: (total, is_soft, is_pair)
        """
        if not cards: return 0, False, False
        
        ranks = [c['rank'] for c in cards]
        total = 0
        aces = 0
        
        for r in ranks:
            if r in ['J', 'Q', 'K']: total += 10
            elif r == 'A': 
                total += 11
                aces += 1
            else:
                try: total += int(r)
                except: pass
                
        # Коррекция тузов
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
            
        is_soft = (aces > 0)
        is_pair = (len(cards) == 2 and self._val(cards[0]['rank']) == self._val(cards[1]['rank']))
        
        return total, is_soft, is_pair

    def _val(self, rank: str) -> int:
        if rank in ['J', 'Q', 'K', '10']: return 10
        if rank == 'A': return 11 # Базовое значение для проверки пар
        try: return int(rank)
        except: return 0

if __name__ == "__main__":
    system = AegisDominatorV4()
    system.start()
