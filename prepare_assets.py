import os
import shutil

src_dir = "playing-cards-assets/png" # путь к репозиторию с GitHub
dst_dir = "assets/cards"

if not os.path.exists(dst_dir): os.makedirs(dst_dir)

mapping = {
    'ace': 'A', '2': '2', '3': '3', '4': '4', '5': '5', '6': '6',
    '7': '7', '8': '8', '9': '9', '10': '10', 'jack': 'J', 'queen': 'Q', 'king': 'K',
    'spades': 'S', 'hearts': 'H', 'diamonds': 'D', 'clubs': 'C'
}

for filename in os.listdir(src_dir):
    if filename.endswith(".png"):
        parts = filename.replace(".png", "").split("_")
        if len(parts) == 3:
            rank = mapping.get(parts[0])
            suit = mapping.get(parts[2])
            if rank and suit:
                shutil.copy(os.path.join(src_dir, filename), os.path.join(dst_dir, f"{rank}{suit}.png"))

print("[OK] Карты подготовлены в assets/cards/")
