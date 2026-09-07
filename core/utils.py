import os
import pandas as pd


def ensure_directory(path: str):
    if not os.path.exists(path):
        os.makedirs(path)
        print(f"Folder '{path}' berhasil dibuat.")


def save_to_csv(df: pd.DataFrame, file_path: str, mode: str = 'w', header: bool = True):
    df.to_csv(file_path, mode=mode, header=header, index=False)


def load_existing_csv(file_path: str) -> pd.DataFrame:
    return pd.read_csv(file_path)


def get_new_tracks(df_new: pd.DataFrame, df_old: pd.DataFrame) -> pd.DataFrame:
    return df_new[~df_new['track_id'].astype(str).isin(df_old['track_id'].astype(str))]
