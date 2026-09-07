import argparse
import json
import os
import sys

from platforms.tidal import TidalPlatform
from platforms.spotify import SpotifyPlatform
from platforms.youtube_music import YouTubeMusicPlatform
from platforms.apple_music import AppleMusicPlatform


def load_config():
    config_path = os.path.join(os.path.dirname(__file__), 'config.json')
    if not os.path.exists(config_path):
        print("Error: config.json tidak ditemukan!")
        sys.exit(1)

    with open(config_path, 'r') as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description='Playlist Downloader - Multi Platform')
    parser.add_argument('--platform', choices=['tidal', 'spotify', 'youtube_music', 'apple_music', 'all'],
                        help='Platform untuk backup')
    parser.add_argument('--playlist', help='Nama playlist spesifik')
    parser.add_argument('--output', default='downloads', help='Output directory')

    args = parser.parse_args()

    if not args.platform:
        parser.print_help()
        sys.exit(1)

    config = load_config()
    platforms_to_sync = []

    if args.platform == 'all':
        for platform_name, platform_config in config.items():
            if platform_config.get('enabled', False):
                platforms_to_sync.append((platform_name, platform_config))
    else:
        if args.platform not in config:
            print(f"Error: Platform '{args.platform}' tidak ada di config.json")
            sys.exit(1)
        platforms_to_sync.append((args.platform, config[args.platform]))

    for platform_name, platform_config in platforms_to_sync:
        print(f"\n{'='*50}")
        print(f"Platform: {platform_name.upper()}")
        print(f"{'='*50}")

        platform = None
        if platform_name == 'tidal':
            platform = TidalPlatform()
        elif platform_name == 'spotify':
            platform = SpotifyPlatform(
                client_id=platform_config.get('client_id', ''),
                client_secret=platform_config.get('client_secret', ''),
                redirect_uri=platform_config.get('redirect_uri', 'http://localhost:8888/callback')
            )
        elif platform_name == 'youtube_music':
            platform = YouTubeMusicPlatform(
                cookies_file=platform_config.get('cookies_file')
            )
        elif platform_name == 'apple_music':
            platform = AppleMusicPlatform(
                team_id=platform_config.get('team_id', ''),
                key_id=platform_config.get('key_id', ''),
                private_key=platform_config.get('private_key', '')
            )

        if platform:
            if platform.login():
                output_dir = os.path.join(args.output, platform_name)
                playlists = platform_config.get('playlists', {})

                if args.playlist:
                    if args.playlist in playlists:
                        platform.sync_playlist(args.playlist, playlists[args.playlist], output_dir)
                    else:
                        print(f"Playlist '{args.playlist}' tidak ditemukan di {platform_name}")
                else:
                    platform.sync_all(playlists, output_dir)
            else:
                print(f"Gagal login ke {platform_name}")

    print(f"\n{'='*50}")
    print("Semua proses selesai!")


if __name__ == "__main__":
    main()
