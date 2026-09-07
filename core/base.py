from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional
import os
import pandas as pd


@dataclass
class Track:
    track_id: str
    title: str
    artist: str
    album: str
    duration_ms: Optional[int] = None


class BasePlatform(ABC):
    def __init__(self, platform_name: str):
        self.platform_name = platform_name

    @abstractmethod
    def login(self) -> bool:
        pass

    @abstractmethod
    def get_playlists(self) -> dict:
        pass

    @abstractmethod
    def get_tracks(self, playlist_id: str) -> List[Track]:
        pass

    def sync_playlist(self, playlist_name: str, playlist_id: str, output_dir: str) -> str:
        from core.utils import ensure_directory, save_to_csv, load_existing_csv, get_new_tracks

        ensure_directory(output_dir)
        file_path = f"{output_dir}/{playlist_name}.csv"

        print(f"\n[{self.platform_name}] Mengecek playlist: {playlist_name}")

        try:
            tracks = self.get_tracks(playlist_id)
            if not tracks:
                return "Tidak ada lagu ditemukan"

            df_new = pd.DataFrame([{
                'track_id': t.track_id,
                'title': t.title,
                'artist': t.artist,
                'album': t.album,
                'duration_ms': t.duration_ms,
                'platform': self.platform_name
            } for t in tracks])

            if os.path.exists(file_path):
                df_old = load_existing_csv(file_path)
                new_songs = get_new_tracks(df_new, df_old)

                if not new_songs.empty:
                    save_to_csv(new_songs, file_path, mode='a', header=False)
                    return f"Berhasil menambah {len(new_songs)} lagu baru"
                else:
                    return "Sudah up-to-date"
            else:
                save_to_csv(df_new, file_path, mode='w', header=True)
                return f"File baru dibuat dengan {len(df_new)} lagu"

        except Exception as e:
            return f"Gagal: {e}"

    def sync_all(self, playlists: dict, output_dir: str):
        ensure_directory(output_dir)

        for name, playlist_id in playlists.items():
            result = self.sync_playlist(name, playlist_id, output_dir)
            print(f"  {result}")
