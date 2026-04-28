import os
from pathlib import Path

def list_files(path):
    try:
        return os.listdir(path)
    except OSError:
        return None

def create_file(path, filename):
    file_path = Path(path) / filename
    try:
        file_path.touch(exist_ok=True)
        return file_path
    except OSError:
        return None

def delete_file(path):
    try:
        Path(path).unlink()
        return path
    except OSError:
        return None

def rename_file(path, new_name):
    p = Path(path)
    dest = p.parent / new_name
    try:
        p.rename(dest)
        return dest
    except OSError:
        return None

def move_file(src, dest_dir):
    src_path = Path(src)
    dest_path = Path(dest_dir) / src_path.name
    try:
        src_path.rename(dest_path)
        return dest_path
    except OSError:
        return None
