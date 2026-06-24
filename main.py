import tidalapi
import pandas as pd
import os

# --- KONFIGURASI ---
# Nama folder untuk menyimpan hasil backup di Mac kamu
BACKUP_FOLDER = 'Tidal_Backups'

# Daftar playlist kamu. Ganti ID di bawah dengan ID dari URL Tidal kamu.
MY_PLAYLISTS = {
    'Rohani_Worship': 'a2738405-f9ac-467f-95ac-12ed802e2b3b',
    'Rohani_Praise': '7874da06-decd-43d5-8ffd-dc1186491e3f',
    'Dunia_Barat': '0ab5c677-23ac-4faa-af0f-12363a1f58d5',
    # 'Rohani_Indonesia': 'ID_PLAYLIST_DISINI',
    # 'Dunia_Indonesia': 'ID_PLAYLIST_DISINI',
    # 'EDM': 'ID_PLAYLIST_DISINI'
}

def login_tidal():
    session = tidalapi.Session()
    # Login via browser (OAuth). Link akan muncul di terminal VSCode.
    session.login_oauth_simple()
    return session

def sync_data():
    session = login_tidal()
    
    # Buat folder backup jika belum ada
    if not os.path.exists(BACKUP_FOLDER):
        os.makedirs(BACKUP_FOLDER)
        print(f"Folder '{BACKUP_FOLDER}' berhasil dibuat.")

    for name, p_id in MY_PLAYLISTS.items():
        print(f"\n[Mengecek Playlist: {name}]")
        
        try:
            # Ambil data dari Tidal
            playlist = session.playlist(p_id)
            tracks = playlist.tracks()
            
            data_list = []
            for t in tracks:
                data_list.append({
                    'track_id': t.id,
                    'title': t.name,
                    'artist': t.artist.name,
                    'album': t.album.name
                })
            
            df_new = pd.DataFrame(data_list)
            file_path = os.path.join(BACKUP_FOLDER, f"{name}.csv")

            # Logika Incremental Update (Hanya tambah yang baru)
            if os.path.exists(file_path):
                df_old = pd.read_csv(file_path)
                
                # Filter lagu yang belum ada di file CSV lama (pastikan tipe data sama-sama string)
                new_songs = df_new[~df_new['track_id'].astype(str).isin(df_old['track_id'].astype(str))]
                
                if not new_songs.empty:
                    # Tambahkan (append) lagu baru ke baris paling bawah
                    new_songs.to_csv(file_path, mode='a', header=False, index=False)
                    print(f" Berhasil menambah {len(new_songs)} lagu baru ke {name}.csv")
                else:
                    print(f" Sudah up-to-date. Tidak ada lagu baru.")
            else:
                # Jika file belum ada, buat baru
                df_new.to_csv(file_path, index=False)
                print(f" File baru {name}.csv berhasil dibuat dengan {len(df_new)} lagu.")
                
        except Exception as e:
            print(f" Gagal memproses {name}: {e}")

    print("\nSemua proses selesai! Cek folder 'Tidal_Backups' di Finder kamu.")

if __name__ == "__main__":
    sync_data()