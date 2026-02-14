import cv2
import os

# Список твоих классов (из detector.py)
CLASSES = [
    '10C', '10D', '10H', '10S', '2C', '2D', '2H', '2S', '3C', '3D', '3H', '3S',
    '4C', '4D', '4H', '4S', '5C', '5D', '5H', '5S', '6C', '6D', '6H', '6S',
    '7C', '7D', '7H', '7S', '8C', '8D', '8H', '8S', '9C', '9D', '9H', '9S',
    'AC', 'AD', 'AH', 'AS', 'JC', 'JD', 'JH', 'JS', 'KC', 'KD', 'KH', 'KS',
    'QC', 'QD', 'QH', 'QS'
]

IMG_DIR = "new_data"
ix, iy = -1, -1
drawing = False
current_boxes = []

def draw_rect(event, x, y, flags, param):
    global ix, iy, drawing, img_draw
    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        ix, iy = x, y
    elif event == cv2.EVENT_MOUSEMOVE:
        if drawing:
            img_draw = img.copy()
            cv2.rectangle(img_draw, (ix, iy), (x, y), (0, 255, 0), 2)
    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        cv2.rectangle(img_draw, (ix, iy), (x, y), (0, 255, 0), 2)
        label = input("Введите название карты (напр. AH, 10S): ").upper()
        if label in CLASSES:
            current_boxes.append((label, ix, iy, x, y))
            print(f"[+] Добавлено: {label}")
        else:
            print(f"[!] Ошибка: Класс {label} не найден!")

cv2.namedWindow("Annotator")
cv2.setMouseCallback("Annotator", draw_rect)

for file in os.listdir(IMG_DIR):
    if not file.endswith(".jpg"): continue
    img_path = os.path.join(IMG_DIR, file)
    img = cv2.imread(img_path)
    img_draw = img.copy()
    current_boxes = []
    
    print(f"\n---> Разметка файла: {file}")
    print("Инструкция: Выдели карту мышкой, введи имя в консоли. Нажми 'N' для следующего фото.")
    
    while True:
        cv2.imshow("Annotator", img_draw)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('n'): # Next image
            # Сохраняем разметку в формате YOLO (.txt)
            h, w, _ = img.shape
            with open(img_path.replace(".jpg", ".txt"), "w") as f:
                for label, x1, y1, x2, y2 in current_boxes:
                    cls_id = CLASSES.index(label)
                    # Нормализация для YOLO
                    x_center = ((x1 + x2) / 2) / w
                    y_center = ((y1 + y2) / 2) / h
                    width = abs(x2 - x1) / w
                    height = abs(y2 - y1) / h
                    f.write(f"{cls_id} {x_center} {y_center} {width} {height}\n")
            break
        elif key == 27: # ESC to quit
            exit()

cv2.destroyAllWindows()
