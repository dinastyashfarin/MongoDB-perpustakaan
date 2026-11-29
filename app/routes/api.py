from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, jsonify, request

from ..db import get_db
from ..validators import validate_book

bp = Blueprint("api", __name__, url_prefix="/api")


def serialize(doc):
    # ObjectId dan datetime tidak bisa langsung di-jsonify
    doc = dict(doc)
    doc["_id"] = str(doc["_id"])
    for key in ("created_at", "updated_at"):
        if doc.get(key):
            doc[key] = doc[key].isoformat()
    return doc


def galat(pesan, kode, detail=None):
    isi = {"error": pesan}
    if detail:
        isi["detail"] = detail
    return jsonify(isi), kode


def cari_buku(book_id):
    try:
        oid = ObjectId(book_id)
    except InvalidId:
        return None
    return get_db().books.find_one({"_id": oid})


@bp.get("/books")
def list_books():
    books = get_db().books.find().sort("judul", 1)
    return jsonify([serialize(b) for b in books])


@bp.get("/books/<book_id>")
def get_book(book_id):
    book = cari_buku(book_id)
    if book is None:
        return galat("Buku tidak ditemukan", 404)
    return jsonify(serialize(book))


@bp.post("/books")
def create_book():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return galat("Body harus berupa JSON", 400)

    doc, errors = validate_book(data)
    if errors:
        return galat("Validasi gagal", 422, errors)

    doc["created_at"] = datetime.now(timezone.utc)
    get_db().books.insert_one(doc)  # insert_one menambahkan _id ke doc
    return jsonify(serialize(doc)), 201


@bp.put("/books/<book_id>")
def replace_book(book_id):
    book = cari_buku(book_id)
    if book is None:
        return galat("Buku tidak ditemukan", 404)

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return galat("Body harus berupa JSON", 400)

    doc, errors = validate_book(data)
    if errors:
        return galat("Validasi gagal", 422, errors)

    doc["updated_at"] = datetime.now(timezone.utc)
    get_db().books.update_one({"_id": book["_id"]}, {"$set": doc})
    return jsonify(serialize(cari_buku(book_id)))


@bp.delete("/books/<book_id>")
def delete_book(book_id):
    book = cari_buku(book_id)
    if book is None:
        return galat("Buku tidak ditemukan", 404)
    get_db().books.delete_one({"_id": book["_id"]})
    return "", 204
