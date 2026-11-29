import re
from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from flask import (Blueprint, abort, current_app, flash, redirect,
                   render_template, request, url_for)
from pymongo.errors import OperationFailure

from ..db import get_db
from ..validators import validate_book
from .auth import login_required

bp = Blueprint("books", __name__)


def get_book_or_404(book_id):
    try:
        oid = ObjectId(book_id)
    except InvalidId:
        abort(404)
    book = get_db().books.find_one({"_id": oid})
    if book is None:
        abort(404)
    return book


def render_form(data, judul_halaman, status=200, book_id=None):
    return render_template("form.html", data=data, judul_halaman=judul_halaman,
                           book_id=book_id), status


@bp.route("/")
def index():
    q = request.args.get("q", "").strip()
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = current_app.config["PER_PAGE"]

    filter_ = {}
    if q:
        pola = {"$regex": re.escape(q), "$options": "i"}
        filter_["$or"] = [{"judul": pola}, {"penulis": pola}]

    col = get_db().books
    total = col.count_documents(filter_)
    pages = max((total + per_page - 1) // per_page, 1)
    books = (col.find(filter_).sort("judul", 1)
             .skip((page - 1) * per_page)
             .limit(per_page))

    return render_template("index.html", books=list(books), q=q, page=page,
                           pages=pages, total=total)


@bp.route("/buku/<book_id>")
def detail(book_id):
    return render_template("detail.html", book=get_book_or_404(book_id))


@bp.route("/buku/tambah", methods=["GET", "POST"])
@login_required
def create():
    if request.method == "POST":
        doc, errors = validate_book(request.form)
        if errors:
            for e in errors:
                flash(e, "danger")
            return render_form(request.form, "Tambah Buku", 400)
        doc["created_at"] = datetime.now(timezone.utc)
        get_db().books.insert_one(doc)
        flash("Buku berhasil ditambahkan.", "success")
        return redirect(url_for("books.index"))
    return render_form({}, "Tambah Buku")


@bp.route("/buku/<book_id>/ubah", methods=["GET", "POST"])
@login_required
def edit(book_id):
    book = get_book_or_404(book_id)
    if request.method == "POST":
        doc, errors = validate_book(request.form)
        if errors:
            for e in errors:
                flash(e, "danger")
            return render_form(request.form, "Ubah Buku", 400, book_id)
        doc["updated_at"] = datetime.now(timezone.utc)
        # $set: hanya field ini yang berubah, created_at tetap
        get_db().books.update_one({"_id": book["_id"]}, {"$set": doc})
        flash("Data buku diperbarui.", "success")
        return redirect(url_for("books.detail", book_id=book_id))

    data = dict(book)
    data["tag"] = ", ".join(book.get("tag", []))
    return render_form(data, "Ubah Buku", book_id=book_id)


@bp.route("/buku/<book_id>/hapus", methods=["POST"])
@login_required
def delete(book_id):
    book = get_book_or_404(book_id)
    get_db().books.delete_one({"_id": book["_id"]})
    flash(f"Buku \"{book['judul']}\" dihapus.", "success")
    return redirect(url_for("books.index"))


@bp.route("/statistik")
def statistik():
    pipeline = [
        {"$group": {"_id": "$kategori",
                    "jumlah_judul": {"$sum": 1},
                    "total_stok": {"$sum": "$stok"},
                    "rata_tahun": {"$avg": "$tahun"}}},
        {"$sort": {"jumlah_judul": -1, "_id": 1}},
    ]
    col = get_db().books
    try:
        hasil = list(col.aggregate(pipeline))
    except OperationFailure:
        rekap = {}
        for b in col.find({}, {"kategori": 1, "stok": 1, "tahun": 1}):
            r = rekap.setdefault(b.get("kategori", "Umum"),
                                 {"jumlah_judul": 0, "total_stok": 0, "total_tahun": 0})
            r["jumlah_judul"] += 1
            r["total_stok"] += b.get("stok") or 0
            r["total_tahun"] += b.get("tahun") or 0
        hasil = [{"_id": k, "jumlah_judul": v["jumlah_judul"],
                  "total_stok": v["total_stok"],
                  "rata_tahun": v["total_tahun"] / v["jumlah_judul"]}
                 for k, v in rekap.items()]
        hasil.sort(key=lambda r: (-r["jumlah_judul"], r["_id"]))
    return render_template("statistik.html", hasil=hasil)
