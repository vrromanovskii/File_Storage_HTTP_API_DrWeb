import os # для работы с путями
import hashlib # для хэш-функций
from pathlib import Path # тоже для работы с путями
from flask import current_app # импортируем прокси текущего приложения, чтобы получить доступ к app.config['STORAGE_DIR']

def compute_hash(file_stream, algorithm="sha256"): # функция принимает поток файла
    hasher = hashlib.new(algorithm) # создаём объект хэширования по указанному алгоритм
    while chunk := file_stream.read(8192): # читаем файл потоково блоками по 8 КБ
        hasher.update(chunk) # добавляем очередной блок данных в хэш-сумму
    # После завершения цикла указатель чтения файла находится в конце. Мы сбрасываем его в начало,
    # чтобы последующее сохранение файла (file.save(...)) могло прочитать данные заново
    file_stream.seek(0)
    return hasher.hexdigest() # возвращаем хэш в виде шестнадцатеричной строки

def get_file_path(file_hash): # принимает хэш файла и возвращает полный путь, по которому файл должен храниться на диске
    subdir = file_hash[:2] # берём первые два символа хэша
    storage = current_app.config['STORAGE_DIR'] # получаем корневую папку хранилища из конфигурации
    return os.path.join(storage, subdir, file_hash) # склеиваем путь с помощью os.path.join, гарантирующий правильные разделители для текущей ОС

def ensure_storage_dir(file_hash): # принимает хэш, создаёт все необходимые подкаталоги и возвращает полный путь к файлу
    file_path = get_file_path(file_hash) # получаем полный путь
    Path(file_path).parent.mkdir(parents=True, exist_ok=True) # преобразуем строку в объект Path и берем его родительский каталог.
    # .mkdir(parents=True, exist_ok=True) создает каталог вместе со всеми промежуточными
    return file_path