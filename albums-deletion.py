import requests
import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- CONFIGURATION ---
IMMICH_URL = os.getenv("IMMICH_URL")
API_KEY = os.getenv("API_KEY")
# ---------------------

headers = {
    "x-api-key": API_KEY,
    "Accept": "application/json"
}

def get_albums():
    """Fetches all albums from the Immich server."""
    response = requests.get(f"{IMMICH_URL}/albums", headers=headers)
    if response.status_code != 200:
        print(f"Error fetching albums: {response.status_code} - {response.text}")
        sys.exit(1)
    return response.json()

def delete_album(album_id, album_name):
    """Deletes a specific album by ID."""
    response = requests.delete(f"{IMMICH_URL}/albums/{album_id}", headers=headers)
    if response.status_code in [200, 204]:
        print(f"Successfully deleted album: {album_name}")
    else:
        print(f"Failed to delete {album_name}: {response.status_code} - {response.text}")

def main():
    print("Connecting to Immich...")
    albums = get_albums()

    if not albums:
        print("No albums found.")
        return

    print(f"\nFound {len(albums)} albums:")
    for album in albums:
        # Some versions use 'albumName', others might use 'name'
        name = album.get('albumName') or album.get('name') or "Unnamed Album"
        print(f" - [ID: {album['id']}] {name}")

    # Safety Confirmation
    confirmation = input("\nWARNING: Do you want to delete ALL logged albums? (Type 'yes' to confirm): ")

    if confirmation.lower() == 'yes':
        print("\nStarting deletion process...")
        for album in albums:
            name = album.get('albumName') or album.get('name') or "Unnamed Album"
            delete_album(album['id'], name)
        print("\nAll tasks completed.")
    else:
        print("\nDeletion cancelled.")

if __name__ == "__main__":
    main()