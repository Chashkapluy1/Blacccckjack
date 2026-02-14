import mss
import numpy as np
import cv2
import threading
import time
from typing import Optional, Dict

class ScreenCapturer:
    """
    AEGIS DOMINATOR V4.0: Исправленный модуль захвата (Thread-safe для Windows).
    """
    def __init__(self, roi: Dict[str, int], fps_limit: int = 60):
        self.roi = roi
        self.fps_limit = fps_limit
        self.frame: Optional[np.ndarray] = None
        self.is_running = False
        self._lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None
        self.frame_delay = 1.0 / fps_limit

    def start(self):
        if self.is_running:
            return
        self.is_running = True
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self.is_running = False
        if self._thread:
            self._thread.join()

    def _capture_loop(self):
        """
        Основной цикл захвата. 
        Объект mss инициализируется ВНУТРИ потока.
        """
        print(f"[Capture] Поток захвата запущен для ROI: {self.roi}")
        
        # Инициализируем mss строго внутри потока, где он будет использоваться
        with mss.mss() as sct:
            while self.is_running:
                loop_start = time.time()
                
                try:
                    # Захват кадра через локальный объект sct
                    img = sct.grab(self.roi)
                    
                    # Быстрая конвертация (BGR для OpenCV)
                    # Используем срез [:, :, :3], чтобы убрать альфа-канал
                    frame = np.array(img)[:, :, :3]
                    
                    # Безопасно обновляем текущий кадр для других модулей
                    with self._lock:
                        self.frame = frame
                        
                except Exception as e:
                    print(f"[Capture Error] Ошибка захвата: {e}")
                    time.sleep(0.5) # Пауза при ошибке
                
                # Поддержание стабильного FPS захвата
                elapsed = time.time() - loop_start
                wait = self.frame_delay - elapsed
                if wait > 0:
                    time.sleep(wait)

    def get_frame(self) -> Optional[np.ndarray]:
        """
        Возвращает копию последнего захваченного кадра.
        """
        with self._lock:
            if self.frame is not None:
                return self.frame.copy()
            return None

if __name__ == "__main__":
    # Тестовый запуск модуля
    import config
    print("[Test] Запуск калибровки...")
    capturer = ScreenCapturer(config.CARD_ZONE_ROI)
    capturer.start()
    
    try:
        while True:
            frame = capturer.get_frame()
            if frame is not None:
                # Рисуем сетку секторов для проверки
                h, w = frame.shape[:2]
                for i in range(1, 7):
                    x = int(w * (i / 7))
                    cv2.line(frame, (x, 0), (x, h), (0, 255, 0), 1)
                
                cv2.imshow("Aegis Capture Debug", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        capturer.stop()
        cv2.destroyAllWindows()
