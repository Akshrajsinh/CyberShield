"""
CyberShield data layer.

No ORM is used -- the project relies only on Python's built-in `sqlite3`
module (plus Flask + reportlab) so the whole game can be installed with a
single `pip install -r requirements.txt`, even on a lab PC with no internet
access. Each request gets one sqlite3 connection, stored on flask.g and
closed automatically at teardown.

`row_factory = sqlite3.Row` means every query result behaves like a dict
AND supports attribute-style access in templates (e.g. `user.username`).
"""
import os
import sqlite3
from flask import g, current_app


def get_db():
    """Return a sqlite3 connection for the current request (cached on `g`)."""
    if "db" not in g:
        db_path = current_app.config["DATABASE_PATH"]
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        conn = sqlite3.connect(db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        g.db = conn
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    """Create tables (if needed) and seed static lookup data."""
    with app.app_context():
        db = get_db()
        schema_path = os.path.join(app.config["BASE_DIR"], "database", "schema.sql")
        seed_path = os.path.join(app.config["BASE_DIR"], "database", "seed_data.sql")
        with open(schema_path, "r", encoding="utf-8") as f:
            db.executescript(f.read())
        with open(seed_path, "r", encoding="utf-8") as f:
            db.executescript(f.read())
        db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(_init_db_command())


def _init_db_command():
    import click

    @click.command("init-db")
    def init_db_command():
        """Flask CLI command: `flask init-db` -- (re)creates all tables."""
        from flask import current_app as capp
        init_db(capp)
        click.echo("CyberShield database initialised.")

    return init_db_command


def query_all(sql, params=()):
    return get_db().execute(sql, params).fetchall()


def query_one(sql, params=()):
    return get_db().execute(sql, params).fetchone()


def execute(sql, params=()):
    db = get_db()
    cur = db.execute(sql, params)
    db.commit()
    return cur
