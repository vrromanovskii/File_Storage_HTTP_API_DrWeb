import io # для создания файлов в памяти (BytesIO)
import json # для разбора JSON ответов

def test_upload_requires_auth(client): # отправляем POST-запрос без заголовка авторизации
    """Без авторизации загрузка должна вернуть 401."""
    resp = client.post('/files/upload', data={'file': (io.BytesIO(b"data"), 'test.txt')})
    assert resp.status_code == 401

def test_upload_and_download(client, auth_headers):
    """Успешная загрузка и скачивание файла."""
    # Загружаем файл авторизованно и проверяем, что вернулся 201 и хэш длиной 64 символа
    file_content = b"Hello, test!"
    data = {'file': (io.BytesIO(file_content), 'test.txt')}
    resp = client.post('/files/upload', data=data, headers=auth_headers)
    assert resp.status_code == 201
    file_hash = json.loads(resp.data)['hash']
    assert len(file_hash) == 64  # SHA-256

    # Скачиваем по хэшу файла сам файл без авторизации
    resp = client.get(f'/files/{file_hash}')
    assert resp.status_code == 200
    assert resp.data == file_content

def test_delete_by_owner(client, auth_headers): # загружаем файл и удаляем его тем же пользователем
    """Владелец может удалить файл."""
    # Загрузка
    file_content = b"Temporary file"
    data = {'file': (io.BytesIO(file_content), 'file.bin')}
    resp = client.post('/files/upload', data=data, headers=auth_headers)
    file_hash = json.loads(resp.data)['hash']

    # Удаление владельцем
    resp = client.delete(f'/files/{file_hash}', headers=auth_headers)
    assert resp.status_code == 200
    assert json.loads(resp.data)['message'] == 'File deleted'

    # Проверяем, что файл больше не доступен
    resp = client.get(f'/files/{file_hash}')
    assert resp.status_code == 404

def test_delete_by_non_owner(client, auth_headers, auth_headers_bob): # загружаем от alice, пытаемся удалить от bob, получаем 403
    """Чужой пользователь не может удалить файл."""
    # Загрузка от alice
    data = {'file': (io.BytesIO(b"Secret"), 'secret.txt')}
    resp = client.post('/files/upload', data=data, headers=auth_headers)
    file_hash = json.loads(resp.data)['hash']

    # Попытка удаления bob-ом
    resp = client.delete(f'/files/{file_hash}', headers=auth_headers_bob)
    assert resp.status_code == 403

    # Файл всё ещё доступен
    resp = client.get(f'/files/{file_hash}')
    assert resp.status_code == 200

def test_duplicate_upload(client, auth_headers):
    """Повторная загрузка того же файла запрещена."""
    file_content = b"Unique content" # создаем байтовую строку
    data = {'file': (io.BytesIO(file_content), 'unique.txt')} #готовим данные
    resp = client.post('/files/upload', data=data, headers=auth_headers) # отправляем POST-запрос на /files/upload от имени alice
    assert resp.status_code == 201

    # Пытаемся загрузить тот же файл снова
    data = {'file': (io.BytesIO(file_content), 'unique_copy.txt')}
    resp = client.post('/files/upload', data=data, headers=auth_headers)
    assert resp.status_code == 409
    assert 'already exists' in json.loads(resp.data)['error']

def test_download_nonexistent(client):
    """Попытка скачать несуществующий файл."""
    resp = client.get('/files/ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff')
    assert resp.status_code == 404