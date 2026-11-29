import pytest

from app import create_app
from app.db import get_db


@pytest.fixture()
def client():
    app = create_app({"TESTING": True,
                      "SECRET_KEY": "tes",
                      "MONGO_URI": "mongodb://localhost:27017/perpustakaan_test"})
    with app.app_context():
        db = get_db()
        db.books.delete_many({})
        db.users.delete_many({})
        db.users.create_index("username", unique=True)
    yield app.test_client()
    with app.app_context():
        app.extensions["mongo_client"].drop_database("perpustakaan_test")


BUKU = {"judul": "Sapiens", "penulis": "Y. N. Harari", "tahun": 2011, "stok": 2}


def test_health(client):
    r = client.get("/health")
    assert r.get_json() == {"status": "ok"}


def test_api_buat_dan_ambil(client):
    r = client.post("/api/books", json=BUKU)
    assert r.status_code == 201
    book_id = r.get_json()["_id"]
    assert isinstance(book_id, str)

    r = client.get(f"/api/books/{book_id}")
    assert r.status_code == 200
    assert r.get_json()["judul"] == "Sapiens"


def test_api_validasi_422(client):
    r = client.post("/api/books", json={"judul": "", "tahun": "abc", "stok": 1})
    assert r.status_code == 422


def test_api_bukan_json_400(client):
    r = client.post("/api/books", data="bukan json", content_type="text/plain")
    assert r.status_code == 400


def test_api_id_ngawur_404(client):
    assert client.get("/api/books/123").status_code == 404
    assert client.get("/buku/123").status_code == 404


def test_api_hapus_204(client):
    book_id = client.post("/api/books", json=BUKU).get_json()["_id"]
    assert client.delete(f"/api/books/{book_id}").status_code == 204
    assert client.get(f"/api/books/{book_id}").status_code == 404


def test_tambah_buku_wajib_login(client):
    r = client.get("/buku/tambah")
    assert r.status_code == 302
    assert "/auth/login" in r.headers["Location"]


def test_registrasi_login_dan_username_ganda(client):
    data = {"username": "ani", "password": "rahasia123"}
    assert client.post("/auth/register", data=data).status_code == 302
    assert client.post("/auth/register", data=data).status_code == 400  # username ganda
    assert client.post("/auth/login", data=data).status_code == 302


def test_next_tidak_boleh_ke_situs_lain(client):
    data = {"username": "ani", "password": "rahasia123"}
    client.post("/auth/register", data=data)
    r = client.post("/auth/login?next=//evil.example", data=data)
    assert "evil.example" not in r.headers["Location"]
