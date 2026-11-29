import os
from datetime import timezone, timedelta

from dotenv import load_dotenv
from flask import Flask, jsonify

from .db import init_db, get_db

WIB = timezone(timedelta(hours=7))


def create_app(test_config=None):
    load_dotenv()
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "ganti-dengan-string-acak"),
        MONGO_URI=os.getenv("MONGO_URI", "mongodb://localhost:27017/perpustakaan"),
        PER_PAGE=10,
    )
    if test_config:
        app.config.update(test_config)

    init_db(app)

    from .routes import books, api, auth
    app.register_blueprint(books.bp)
    app.register_blueprint(api.bp)
    app.register_blueprint(auth.bp)

    @app.template_filter("wib")
    def wib(dt, fmt="%d %b %Y %H:%M"):
  
        if not dt:
            return "-"
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(WIB).strftime(fmt) + " WIB"

    @app.route("/health")
    def health():
        get_db().command("ping")
        return jsonify({"status": "ok"})

    return app
