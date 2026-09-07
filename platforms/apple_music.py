import requests
import jwt
import time
from typing import List
from core.base import BasePlatform, Track


class AppleMusicPlatform(BasePlatform):
    def __init__(self, team_id: str, key_id: str, private_key: str):
        super().__init__("AppleMusic")
        self.team_id = team_id
        self.key_id = key_id
        self.private_key = private_key
        self.token = None
        self.storefront = "us"

    def login(self) -> bool:
        try:
            now = int(time.time())
            payload = {
                'iss': self.team_id,
                'iat': now,
                'exp': now + (365 * 24 * 60 * 60)
            }
            headers = {
                'alg': 'ES256',
                'kid': self.key_id
            }
            self.token = jwt.encode(payload, self.private_key, algorithm='ES256', headers=headers)
            return True
        except Exception as e:
            print(f"Login Apple Music gagal: {e}")
            return False

    def get_playlists(self) -> dict:
        return {}

    def get_tracks(self, playlist_id: str) -> List[Track]:
        if not self.token:
            raise Exception("Belum login")

        headers = {
            'Authorization': f'Bearer {self.token}',
            'Music-User-Token': ''
        }

        url = f"https://api.music.apple.com/v1/catalog/{self.storefront}/playlists/{playlist_id}"
        response = requests.get(url, headers=headers)

        if response.status_code != 200:
            raise Exception(f"Gagal mengambil playlist: {response.status_code}")

        data = response.json()
        tracks = []

        for item in data.get('data', []):
            if item['type'] == 'songs':
                attrs = item['attributes']
                tracks.append(Track(
                    track_id=item['id'],
                    title=attrs['name'],
                    artist=attrs['artistName'],
                    album=attrs.get('albumName', 'Unknown'),
                    duration_ms=attrs.get('durationInMillis')
                ))

        return tracks
