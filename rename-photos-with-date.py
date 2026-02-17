#!/usr/bin/env python3
"""
Rename photos in schema: {photo-date}_{original-filename}
Extracts date from EXIF data and prepends it to the filename.
"""

import os
import sys
from datetime import datetime
from pathlib import Path
from PIL import Image
from PIL.ExifTags import TAGS
import pillow_heif

# Register HEIF opener with PIL
pillow_heif.register_heif_opener()


def get_photo_date(file_path):
    """
    Extract photo date from EXIF data.
    Returns datetime object or None if not found.
    """
    try:
        image = Image.open(file_path)
        
        # Get EXIF data
        exif_data = image._getexif()
        
        if exif_data is None:
            return None
        
        # Look for date taken tags
        for tag_id, value in exif_data.items():
            tag_name = TAGS.get(tag_id, tag_id)
            
            # Try DateTimeOriginal first (when photo was taken)
            if tag_name == 'DateTimeOriginal':
                return datetime.strptime(value, '%Y:%m:%d %H:%M:%S')
            
            # Fallback to DateTime
            if tag_name == 'DateTime':
                date_time = datetime.strptime(value, '%Y:%m:%d %H:%M:%S')
                return date_time
                
        return None
        
    except Exception as e:
        print(f"  Warning: Could not read EXIF data from {file_path.name}: {e}")
        return None


def get_file_modification_date(file_path):
    """
    Get file modification date as fallback.
    """
    try:
        timestamp = os.path.getmtime(file_path)
        return datetime.fromtimestamp(timestamp)
    except Exception as e:
        print(f"  Warning: Could not read modification date from {file_path.name}: {e}")
        return None


def rename_photos_with_date(folder_path, date_format='%Y%m%d', dry_run=False):
    """
    Rename all photos in the folder with date prefix.
    
    Args:
        folder_path: Path to the folder containing photos
        date_format: Format string for the date (default: YYYYMMDD)
        dry_run: If True, only show what would be renamed without actually renaming
    """
    folder = Path(folder_path)
    
    if not folder.exists() or not folder.is_dir():
        print(f"Error: Folder '{folder_path}' does not exist or is not a directory.")
        return
    
    # Get all image files (common extensions)
    image_extensions = {'.jpg', '.jpeg', '.png', '.heic', '.heif', '.gif', '.bmp', '.tiff', '.mov', '.mp4'}
    files = [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in image_extensions]
    
    if not files:
        print(f"No image files found in '{folder_path}'.")
        return
    
    print(f"Found {len(files)} image files to process.")
    if dry_run:
        print("DRY RUN MODE - No files will be renamed\n")
    else:
        print()
    
    renamed_count = 0
    skipped_count = 0
    error_count = 0
    
    for file_path in sorted(files):
        original_name = file_path.name
        
        # Skip if already renamed (starts with date pattern)
        if len(original_name) > 8 and original_name[:8].isdigit() and original_name[8] == '_':
            print(f"⊘ Skipping (already renamed): {original_name}")
            skipped_count += 1
            continue
        
        # Try to get date from EXIF
        photo_date = get_photo_date(file_path)
        
        # Fallback to file modification date
        if photo_date is None:
            print(f"  No EXIF date found for {original_name}, using file modification date")
            photo_date = get_file_modification_date(file_path)
        
        if photo_date is None:
            print(f"✗ Error: Could not determine date for {original_name}")
            error_count += 1
            continue
        
        # Format date and create new name
        date_str = photo_date.strftime(date_format)
        new_name = f"{date_str}_{original_name}"
        new_path = file_path.parent / new_name
        
        # Check if target file already exists
        if new_path.exists():
            print(f"✗ Error: Target file already exists: {new_name}")
            error_count += 1
            continue
        
        # Rename the file
        try:
            if not dry_run:
                file_path.rename(new_path)
            print(f"✓ {original_name} → {new_name}")
            renamed_count += 1
        except Exception as e:
            print(f"✗ Error renaming {original_name}: {e}")
            error_count += 1
    
    # Summary
    print(f"\n{'DRY RUN ' if dry_run else ''}Summary:")
    print(f"  Renamed: {renamed_count}")
    print(f"  Skipped: {skipped_count}")
    print(f"  Errors:  {error_count}")
    print(f"  Total:   {len(files)}")


if __name__ == "__main__":
    # Configuration
    FOLDER_PATH = "Folder-XYZ"  # Change this to your folder path
    DATE_FORMAT = '%Y-%m-%d'     # Format: YYYY-MM-DD (e.g., 2025-02-14)
    # Alternative formats:
    # '%Y%m%d'  -> Format: YYYYMMDD (e.g., 20250214)
    # '%Y%m%d_%H%M%S' -> 20250214_143022
    
    # Parse command line arguments
    dry_run = '--dry-run' in sys.argv or '-d' in sys.argv
    
    if '--help' in sys.argv or '-h' in sys.argv:
        print("Usage: python rename-photos-with-date.py [--dry-run] [--help]")
        print()
        print("Options:")
        print("  --dry-run, -d    Show what would be renamed without actually renaming")
        print("  --help, -h       Show this help message")
        sys.exit(0)
    
    rename_photos_with_date(FOLDER_PATH, DATE_FORMAT, dry_run=dry_run)
