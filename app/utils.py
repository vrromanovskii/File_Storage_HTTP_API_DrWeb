import os
import hashlib
from pathlib import Path
from flask import current_app

def compute_hash(file_stream, algorithm="sha256"):
    hasher = hashlib.new(algorithm)
    while chunk := file_stream.read(8192):
        hasher.update(chunk)
    file_stream.seek(0)
    return hasher.hexdigest()

def get_file_path(file_hash):
    subdir = file_hash[:2]
    storage = current_app.config['STORAGE_DIR']
    return os.path.join(storage, subdir, file_hash)

def ensure_storage_dir(file_hash):
    file_path = get_file_path(file_hash)
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    return file_path