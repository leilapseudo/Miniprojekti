import sqlite3
from pathlib import Path
# pylint: disable=redefined-outer-name

import pytest

from entities.reference import Article, Book, Inproceedings


SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schema.sql"

@pytest.fixture
def db_connection():
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    yield conn
    conn.close()


def column_names(db_connection, table):
    return {
        row[1]
        for row in db_connection.execute(f"PRAGMA table_info({table})")
    }


def add_book(db_connection, title="Clean Code"):
    cursor = db_connection.execute(
        "INSERT INTO refs (type) VALUES ('book')"
    )
    ref_id = cursor.lastrowid

    db_connection.execute(
        """
        INSERT INTO books (viite_id, title, author, year, publisher)
        VALUES (?, ?, ?, ?, ?)
        """,
        (ref_id, title, "Robert Martin", 2008, "Pearson"),
    )
    return ref_id


def row_count(db_connection, table):
    return db_connection.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]


@pytest.mark.parametrize(
    "reference_class, table",
    [
        (Book, "books"),
        (Article, "articles"),
        (Inproceedings, "inproceedings"),
    ],
)
def test_all_reference_fields_have_database_columns(
    db_connection, reference_class, table
):
    columns = column_names(db_connection, table)
    missing = set(reference_class().get_all_fields()) - columns

    assert not missing


@pytest.mark.parametrize(
    "reference_class, table",
    [
        (Book, "books"),
        (Article, "articles"),
        (Inproceedings, "inproceedings"),
    ],
)
def test_required_fields_are_not_null(db_connection, reference_class, table):
    not_null = {
        row[1]
        for row in db_connection.execute(f"PRAGMA table_info({table})")
        if row[3] == 1
    }

    # Editor is a required form field, but may be empty in the database.
    required_fields = set(reference_class().fields["required"]) - {"editor"}

    assert required_fields <= not_null


def test_schema_can_be_executed_twice(db_connection):
    add_book(db_connection)

    db_connection.executescript(
        SCHEMA_PATH.read_text(encoding="utf-8")
    )

    assert row_count(db_connection, "refs") == 1
    assert row_count(db_connection, "books") == 1


def test_deleting_reference_cascades_to_book_and_tags(db_connection):
    ref_id = add_book(db_connection)

    db_connection.execute(
        "INSERT INTO tags (viite_id, name) VALUES (?, 'python'), (?, 'testing')",
        (ref_id, ref_id),
    )
    db_connection.execute(
        "DELETE FROM refs WHERE id = ?",
        (ref_id,),
    )

    assert row_count(db_connection, "books") == 0
    assert row_count(db_connection, "tags") == 0


def test_duplicate_tag_for_same_reference_is_rejected(db_connection):
    ref_id = add_book(db_connection)

    db_connection.execute(
        "INSERT INTO tags (viite_id, name) VALUES (?, 'python')",
        (ref_id,),
    )

    with pytest.raises(sqlite3.IntegrityError):
        db_connection.execute(
            "INSERT INTO tags (viite_id, name) VALUES (?, 'python')",
            (ref_id,),
        )


def test_tag_can_be_used_by_different_references(db_connection):
    first_id = add_book(db_connection, "First Book")
    second_id = add_book(db_connection, "Second Book")

    db_connection.execute(
        "INSERT INTO tags (viite_id, name) VALUES (?, 'python')",
        (first_id,),
    )
    db_connection.execute(
        "INSERT INTO tags (viite_id, name) VALUES (?, 'python')",
        (second_id,),
    )

    assert row_count(db_connection, "tags") == 2
