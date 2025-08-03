import pytest
from app import create_app
from app.persistence.memory_store import save_graph, save_code
from app.models.code_graph import CodeGraph

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    return app.test_client()

def test_list_files_success(client):
    zip_hash = "abc123"
    save_code(zip_hash, {"file1.py": "print(1)", "file2.py": "print(2)"})

    response = client.get(f"/graph/files/{zip_hash}")
    assert response.status_code == 200
    assert "file1.py" in response.json["files"]

def test_list_files_not_found(client):
    response = client.get("/graph/files/doesnotexist")
    assert response.status_code == 404

def test_download_file_success(client):
    zip_hash = "xyz123"
    save_code(zip_hash, {"main.py": "print('hi')"})
    
    response = client.get(f"/graph/download/{zip_hash}/main.py")
    assert response.status_code == 200
    assert "print('hi')" in response.get_data(as_text=True)

def test_download_file_not_found(client):
    zip_hash = "zzz999"
    save_code(zip_hash, {"main.py": "print(hello)"})
    
    response = client.get(f"/graph/download/{zip_hash}/missing.py")
    assert response.status_code == 404

def test_diff_files(client):
    h1, h2 = "v1", "v2"
    save_code(h1, {"hello.py": "print(1)\nprint(2)"})
    save_code(h2, {"hello.py": "print(1)\nprint(3)"})

    response = client.get(f"/graph/diff/{h1}/{h2}/hello.py")
    assert response.status_code == 200
    diff = "\n".join(response.json["diff"])
    assert "-print(2)" in diff
    assert "+print(3)" in diff
