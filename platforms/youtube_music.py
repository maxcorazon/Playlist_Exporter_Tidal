from ytmusicapi import YTMusic
from typing import List
from core.base import BasePlatform, Track


class YouTubeMusicPlatform(BasePlatform):
    def __init__(self, cookies_file: str = None):
        super().__init__("YouTubeMusic")
        self.cookies_file = cookies_file
        self.ytm = None

    def login(self) -> bool:
        try:
            if self.cookies_file:
                self.ytm = YTMusic(self.cookies_file)
            else:
                self.ytm = YTMusic()
            return True
        except Exception as e:
            print(f"Login YouTube Music gagal: {e}")
            return False

    def get_playlists(self) -> dict:
        if not self.ytm:
            raise Exception("Belum login")

        playlists = {}
        library = self.ytm.get_library_playlists()
        for playlist in library:
            playlists[playlist['title']] = playlist['playlistId']
        return playlists

    def get_tracks(self, playlist_id: str) -> List[Track]:
        if not self.ytm:
            raise Exception("Belum login")

        playlist = self.ytm.get_playlist(playlist_id)
        tracks = []

        for t in playlist['tracks']:
            if t:
                artists = ', '.join([a['name'] for a in t['artists']])
                tracks.append(Track(
                    track_id=t['videoId'],
                    title=t['title'],
                    artist=artists,
                    album=t.get('album', {}).get('name', 'Unknown'),
                    duration_ms=t.get('lengthSeconds', 0) * 1000
                ))

        return tracks
