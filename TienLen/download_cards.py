import urllib.request
import os

os.makedirs('assets/cards', exist_ok=True)

suits = ['spades', 'clubs', 'diamonds', 'hearts']
values_map = {
    '2': '2', '3': '3', '4': '4', '5': '5', '6': '6', '7': '7', '8': '8', '9': '9', '10': '10',
    'J': 'jack', 'Q': 'queen', 'K': 'king', 'A': 'ace'
}

base_url = "https://raw.githubusercontent.com/hayeah/playing-cards-assets/master/png/"

for val_id, val_name in values_map.items():
    for suit in suits:
        filename = f"{val_name}_of_{suit}.png"
        url = base_url + filename
        save_path = f"assets/cards/{suit}_{val_id}.png"
        try:
            urllib.request.urlretrieve(url, save_path)
            print(f"Downloaded {save_path}")
        except Exception as e:
            print(f"Failed to download {filename}: {e}")

# Try to download a back image
try:
    urllib.request.urlretrieve(
        "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d4/Card_back_01.svg/512px-Card_back_01.svg.png", 
        "assets/cards/back_dark.png"
    )
    print("Downloaded back_dark.png")
except Exception as e:
    print(f"Failed to download back card: {e}")
