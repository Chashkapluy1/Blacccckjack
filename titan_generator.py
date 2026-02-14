import os, random
from PIL import Image

CLASSES = ['10C', '10D', '10H', '10S', '2C', '2D', '2H', '2S', '3C', '3D', '3H', '3S', '4C', '4D', '4H', '4S', '5C', '5D', '5H', '5S', '6C', '6D', '6H', '6S', '7C', '7D', '7H', '7S', '8C', '8D', '8H', '8S', '9C', '9D', '9H', '9S', 'AC', 'AD', 'AH', 'AS', 'JC', 'JD', 'JH', 'JS', 'KC', 'KD', 'KH', 'KS', 'QC', 'QD', 'QH', 'QS']

ZONES = {
    'dealer': (960, 70),   
    'seat_1': (350, 280), 'seat_2': (550, 330), 'seat_3': (750, 360),
    'seat_4': (960, 370), 'seat_5': (1170, 360), 'seat_6': (1370, 330), 'seat_7': (1570, 280)
}

def generate_dataset(count=5000):
    bg_path = 'assets/empty_table.jpg'
    cards_dir = 'assets/cards'
    bg = Image.open(bg_path).convert('RGBA')
    card_files = [f for f in os.listdir(cards_dir) if f.endswith('.png')]
    W, H = bg.size

    os.makedirs('dataset/images', exist_ok=True)
    os.makedirs('dataset/labels', exist_ok=True)

    print(f"[*] Генерирую ГРАНУЛЯРНОГО Титана (размер объектов уменьшен)...")
    
    for i in range(count):
        img = bg.copy()
        labels = []
        active_zones = random.sample(list(ZONES.keys()), random.randint(3, 6))

        for zone in active_zones:
            # Имитируем стопку карт (от 1 до 3 карт в одном боксе)
            num_cards_in_pile = random.randint(1, 3)
            for stack_idx in range(num_cards_in_pile):
                c_file = random.choice(card_files)
                class_name = c_file.replace('.png', '').upper()
                cls_id = CLASSES.index(class_name)
                card = Image.open(os.path.join(cards_dir, c_file)).convert('RGBA')

                # РЕАЛЬНЫЙ МАСШТАБ (0.03 - 0.04 от ширины стола)
                s = random.uniform(0.035, 0.045) 
                nw = int(W * s)
                nh = int(nw * 1.45)
                
                card = card.resize((nw, nh), Image.LANCZOS)
                card = card.rotate(random.randint(-5, 5), expand=True)

                zx, zy = ZONES[zone]
                # Смещение для стопки (карты ложатся друг на друга со сдвигом)
                px = int(zx - card.size[0]//2 + (stack_idx * 15))
                py = int(zy - card.size[1]//2 - (stack_idx * 10))

                img.paste(card, (px, py), card)

                cw, ch = card.size
                cx, cy = (px + cw/2) / W, (py + ch/2) / H
                # Нормализация размеров для YOLO
                label_line = (f"{cls_id} {cx:.6f} {cy:.6f} {(cw/W):.6f} {(ch/H):.6f}")
                labels.append(label_line)

        img.convert('RGB').save(f'dataset/images/titan_{i}.jpg')
        with open(f'dataset/labels/titan_{i}.txt', 'w') as f: f.write('\n'.join(labels))
    print("[ГОТОВО]")

if __name__ == "__main__": generate_dataset(5000)
