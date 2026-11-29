def _teks(data, key):
    """Ambil nilai field sebagai string yang sudah di-strip.
    Bisa dipakai untuk request.form maupun dict dari JSON."""
    nilai = data.get(key)
    if nilai is None:
        return ""
    return str(nilai).strip()


def _angka(data, key, nama, minimal, errors):
    mentah = _teks(data, key)
    try:
        nilai = int(mentah)
    except ValueError:
        errors.append(f"{nama} harus berupa angka.")
        return None
    if nilai < minimal:
        errors.append(f"{nama} minimal {minimal}.")
    return nilai


def validate_book(data):
    """Mengembalikan (doc, errors). Simpan ke database hanya kalau errors kosong."""
    errors = []

    judul = _teks(data, "judul")
    if not judul:
        errors.append("Judul wajib diisi.")

    penulis = _teks(data, "penulis")
    if not penulis:
        errors.append("Penulis wajib diisi.")

    kategori = _teks(data, "kategori") or "Umum"


    tahun = _angka(data, "tahun", "Tahun", 1000, errors)
    stok = _angka(data, "stok", "Stok", 0, errors)

    tag = data.get("tag", [])
    if isinstance(tag, str):
        tag = tag.split(",")
    tag = [t.strip() for t in tag if str(t).strip()]

    doc = {
        "judul": judul,
        "penulis": penulis,
        "tahun": tahun,
        "kategori": kategori,
        "stok": stok,
        "tag": tag,
    }
    return doc, errors
