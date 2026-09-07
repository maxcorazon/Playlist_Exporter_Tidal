import tidalapi
from typing import List
from core.base import BasePlatform, Track


class TidalPlatform(BasePlatform):
    def __init__(self):
        super().__init__("TIDAL")
        self.session = None

    def login(self) -> bool:
        try:
            self.session = tidalapi.Session()
            self.session.login_oauth_simple()
            return True
        except Exception as e:
            print(f"Login TIDAL gagal: {e}")
            return False

    def get_playlists(self) -> dict:
        return {}

    def get_tracks(self, playlist_id: str) -> List[Track]:
        if not self.session:
            raise Exception("Belum login")

        playlist = self.session.playlist(playlist_id)
        tracks = playlist.tracks()

        return [
            Track(
                track_id=str(t.id),
                title=t.name,
                artist=t.artist.name,
                album=t.album.name
            )
            for t in tracks
        ]
