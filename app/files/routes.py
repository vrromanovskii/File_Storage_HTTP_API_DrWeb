import os
# Blueprint для группировки связанных маршрутов, request для данных текущего HTTP-запроса
# jsonify создает HTTP-ответ с JSON телом и зоголовком Content-Type
# send_file для отправки файла клиенту
from flask import Blueprint, request, jsonify, send_file
# вспомогательные функции для вычисления хэша и работы с путями
from app.utils import compute_hash, get_file_path, ensure_storage_dir
# функции для чтения, записи, удаления метаданных в БД
from app.database import file_metadata_by_hash, add_file_record, delete_file_record
# объект аутентификации, с помощью которого защищаем маршруты
from app.auth import auth

# создаем blueprint с именем 'files'
files_bp = Blueprint('files', __name__, url_prefix='/files')

@files_bp.route('/upload', methods=['POST']) # задаем функцию как обработчик POST-запроса по адресу /files/upload
@auth.login_required # защищаем маршрут авторизацией
def upload_file():
    if 'file' not in request.files: # проверяем, есть ли в запросе поле с именем file
        return jsonify({"error": "No file part"}), 400 # если файла нет, возвращаем JSON с ошибкой
    file = request.files['file'] # получаем объект загруженного файла
    if file.filename == '': # проверяем, не пусто ли имя файла
        return jsonify({"error": "Empty filename"}), 400

    #вызываем нашу утилиту, которая читает поток файла блоками по 8 КБ,
    # вычисляет SHA-256 хэш и возвращает 64-символьную строку
    file_hash = compute_hash(file.stream)

    if file_metadata_by_hash(file_hash) is not None: # ищем в БД запись с таким хэшем
        return jsonify({"error": "File with this hash already exists"}), 409

    file_path = ensure_storage_dir(file_hash) # создаем необходимые подкаталоги и возвращаем путь к файлу
    file.save(file_path) # сохраняем содержимое загруженного файла на диск по указанному пути

    username = auth.current_user() # получаем имя пользователя, прошедшего аутентификацию
    add_file_record(file_hash, username) # вставляем запись в таблицу files

    return jsonify({"hash": file_hash}), 201 # возвращаем JSON с хэшем загруженного файла и HTTP-кодом

@files_bp.route('/<string:file_hash>', methods=['DELETE']) # динамический маршрут
@auth.login_required # защищенный авторизацией
def delete_file(file_hash):
    metadata = file_metadata_by_hash(file_hash)
    if metadata is None: # ищем запись в БД по хэшу
        return jsonify({"error": "File not found"}), 404

    if metadata['owner'] != auth.current_user(): # сравниваем владельца файла (metadata['owner']) с именем текущего пользователя
        return jsonify({"error": "Forbidden: you are not the owner"}), 403

    file_path = get_file_path(file_hash) # получаем путь к файлу
    if os.path.exists(file_path): # проверяем, существует ли файл физически, и удаляем его
        os.remove(file_path)

    delete_file_record(file_hash) # удаляем запись из БД
    return jsonify({"message": "File deleted"}), 200

# скачивание файла. маршрут не защищен, любой может скачивать
@files_bp.route('/<string:file_hash>', methods=['GET']) # обрабатываем GET-запросы
def download_file(file_hash):
    metadata = file_metadata_by_hash(file_hash)
    if metadata is None: # проверяем, есть ли запись в БД
        return jsonify({"error": "File not found"}), 404

    # получаем путь к файлу и проверяем существование файла
    file_path = get_file_path(file_hash)
    if not os.path.exists(file_path):
        return jsonify({"error": "File missing on disk"}), 500

    return send_file(file_path, as_attachment=True, download_name=file_hash) # отправляем файл клиенту