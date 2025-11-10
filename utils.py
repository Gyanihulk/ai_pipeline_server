# utils.py
import json
import os

def save_json(data, filename):
    os.makedirs("data/days", exist_ok=True)
    with open(f"data/{filename}", "w") as f:
        json.dump(data, f, indent=4)
