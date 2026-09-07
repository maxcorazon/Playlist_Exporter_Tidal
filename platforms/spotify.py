import spotipy
from spotipy.oauth2 import SpotifyOAuth
from typing import List
from core.base import BasePlatform, Track


class SpotifyPlatform(BasePlatform):
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str = "http://localhost:8888/callback"):
        super().__init__("Spotify")
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.sp = None

    def login(self) -> bool:
        try:
            self.sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
                client_id=self.client_id,
                client_secret=self.client_secret,
                redirect_uri=self.redirect_uri,
                scope="playlist-read-private"
            ))
            return True
        except Exception as e:
            print(f"Login Spotify gagal: {e}")
            return False

    def get_playlists(self) -> dict:
        if not self.sp:
            raise Exception("Belum login")

        playlists = {}
        results = self.sp.current_user_playlists()
        for playlist in results['items']:
            playlists[playlist['name']] = playlist['id']
        return playlists

    def get_tracks(self, playlist_id: str) -> List[Track]:
        if not self.sp:
            raise Exception("Belum login")

        tracks = []
        results = self.sp.playlist_tracks(playlist_id)

        while results:
            for item in results['items']:
                if item['track']:
                    t = item['track']
                    artists = ', '.join([a['name'] for a in t['artists']])
                    tracks.append(Track(
                        track_id=t['id'],
                        title=t['name'],
                        artist=artists,
                        album=t['album']['name'],
                        duration_ms=t['duration_ms']
                    ))
            if results['next']:
                results = self.sp.next(results)
            else:
                break

        return tracks
