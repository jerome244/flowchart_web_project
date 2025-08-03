import io
import zipfile
import pytest
from app import create_app
from app.utils.backend.zip_parser import hash_bytes

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def create_test_zip(file_structure):
    mem_zip = io.BytesIO()
    with zipfile.ZipFile(mem_zip, 'w') as zf:
        for filename, content in file_structure.items():
            zf.writestr(filename, content)
    mem_zip.seek(0)
    return mem_zip

def test_upload_and_graph_response(client):
    zip_bytes = create_test_zip({
        "main.py": "def hello():\n    print('Hello')\nhello()"
    })

    response = client.post('/api/graph/upload', data={
        'file': (zip_bytes, 'code.zip')
    }, content_type='multipart/form-data')

    assert response.status_code == 200
    data = response.get_json()
    assert "nodes" in data
    assert "links" in data
    assert isinstance(data["nodes"], list)

def test_list_files(client):
    zip_bytes = create_test_zip({
        "main.py": "print('Hello')",
        "utils/helper.py": "def help(): pass"
    })
    zip_content = zip_bytes.getvalue()
    zip_bytes.seek(0)
    zip_hash = hash_bytes(zip_content)

    response = client.post('/api/graph/upload', data={
        'file': (zip_bytes, 'multi.zip')
    }, content_type='multipart/form-data')

    assert response.status_code == 200

    list_response = client.get(f'/api/graph/files/{zip_hash}')
    assert list_response.status_code == 200
    assert "files" in list_response.get_json()

def test_file_diff(client):
    zip1 = create_test_zip({"file.py": "print('v1')"})
    zip2 = create_test_zip({"file.py": "print('v2')"})

    zip1_content = zip1.getvalue()
    zip1.seek(0)
    zip2_content = zip2.getvalue()
    zip2.seek(0)
    zip_hash1 = hash_bytes(zip1_content)
    zip_hash2 = hash_bytes(zip2_content)

    r1 = client.post('/api/graph/upload', data={'file': (zip1, 'v1.zip')}, content_type='multipart/form-data')
    r2 = client.post('/api/graph/upload', data={'file': (zip2, 'v2.zip')}, content_type='multipart/form-data')

    assert r1.status_code == 200 and r2.status_code == 200

    diff_response = client.get(f'/api/graph/diff/{zip_hash1}/{zip_hash2}/file.py')
    assert diff_response.status_code == 200
    assert "diff" in diff_response.get_json()