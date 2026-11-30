from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "menu.csv"

def load_menu():
    return pd.read_csv(DATA_PATH)
