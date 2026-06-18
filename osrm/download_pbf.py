import os
import sys
import urllib.request

URL = "https://download.geofabrik.de/asia/cambodia-latest.osm.pbf"
OUTPUT_FILE = "cambodia-latest.osm.pbf"


def reporthook(block_num, block_size, total_size):
    downloaded = block_num * block_size
    if total_size > 0:
        percent = min(100, downloaded * 100 / total_size)
        mb_downloaded = downloaded / (1024 * 1024)
        mb_total = total_size / (1024 * 1024)
        sys.stdout.write(
            f"\rDownloading: {percent:5.1f}% ({mb_downloaded:.1f} MB / {mb_total:.1f} MB)"
        )
        sys.stdout.flush()


def main():
    if os.path.exists(OUTPUT_FILE):
        size_mb = os.path.getsize(OUTPUT_FILE) / (1024 * 1024)
        print(f"'{OUTPUT_FILE}' already exists ({size_mb:.1f} MB) — skipping download.")
        print("Delete the file first if you want to force a re-download.")
        return

    print(f"Downloading {URL} ...")
    try:
        urllib.request.urlretrieve(URL, OUTPUT_FILE, reporthook)
        print(f"\nSaved to {OUTPUT_FILE}")
    except Exception as e:
        print(f"\nFailed to download: {e}")
        if os.path.exists(OUTPUT_FILE):
            os.remove(OUTPUT_FILE)
        sys.exit(1)


if __name__ == "__main__":
    main()