import os
from flask import Blueprint, request, jsonify, send_file
from app.utils import compute_hash, get_file_path, ensure_storage_dir
from app.database import file_metadata_by_hash, add_file_record, delete_file_record
from app.auth import auth

files_bp = Blueprint('files', __name__, url_prefix='/files')

@files_bp.route('/upload', methods=['POST'])
@auth.login_required
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Empty filename"}), 400

    file_hash = compute_hash(file.stream)

    if file_metadata_by_hash(file_hash) is not None:
        return jsonify({"error": "File with this hash already exists"}), 409

    file_path = ensure_storage_dir(file_hash)
    file.save(file_path)

    username = auth.current_user()
    add_file_record(file_hash, username)

    return jsonify({"hash": file_hash}), 201

@files_bp.route('/<string:file_hash>', methods=['DELETE'])
@auth.login_required
def delete_file(file_hash):
    metadata = file_metadata_by_hash(file_hash)
    if metadata is None:
        return jsonify({"error": "File not found"}), 404

    if metadata['owner'] != auth.current_user():
        return jsonify({"error": "Forbidden: you are not the owner"}), 403

    file_path = get_file_path(file_hash)
    if os.path.exists(file_path):
        os.remove(file_path)

    delete_file_record(file_hash)
    return jsonify({"message": "File deleted"}), 200

@files_bp.route('/<string:file_hash>', methods=['GET'])
def download_file(file_hash):
    metadata = file_metadata_by_hash(file_hash)
    if metadata is None:
        return jsonify({"error": "File not found"}), 404

    file_path = get_file_path(file_hash)
    if not os.path.exists(file_path):
        return jsonify({"error": "File missing on disk"}), 500

    return send_file(file_path, as_attachment=True, download_name=file_hash)