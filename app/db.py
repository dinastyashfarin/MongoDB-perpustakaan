import click
from flask import current_app
from pymongo import MongoClient
from pymongo.errors import PyMongoError


def init_db(app):
    client = MongoClient(app.config["MONGO_URI"], tz_aware=True,
                         serverSelectionTimeoutMS=3000)
    app.extensions["mongo_client"] = client
    app.extensions["mongo_db"] = client.get_default_database()
    app.cli.add_command(init_db_command)


def get_db():
    return current_app.extensions["mongo_db"]


SCHEMA = {"$jsonSchema": {
    "bsonType": "object",
    "required": ["judul", "penulis", "tahun", "stok"],
    "properties": {
        "judul": {"bsonType": "string"},
        "penulis": {"bsonType": "string"},
        "tahun": {"bsonType": "number", "minimum": 1000},
        "stok": {"bsonType": "number", "minimum": 0},
    },
}}


@click.command("init-db")
def init_db_command():
    """Buat index dan validasi skema (jalankan: flask --app run init-db)."""
    db = get_db()

    if "books" not in db.list_collection_names():
        db.create_collection("books")

    try:
        db.command("collMod", "books", validator=SCHEMA)
        click.echo("validasi skema books: terpasang")
    except PyMongoError as e:
        # beberapa server yang kompatibel MongoDB belum mendukung $jsonSchema
        click.echo(f"validasi skema dilewati: {e}")

    db.books.create_index("judul")
    db.users.create_index("username", unique=True)
    click.echo("index books.judul dan users.username (unik): dibuat")
