
import sqlite3
from pathlib import Path

import pytest

from entities.reference import Article, Book, Inproceedings


SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schema.sql"


@pytest.fixture
def connection():
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    yield conn
    conn.close()


def column_names(connection, table):
    return {
        row[1]
        for row in connection.execute(f"PRAGMA table_info({table})")
    }


def add_book(connection, title="Clean Code"):
    cursor = connection.execute(
        "INSERT INTO refs (type) VALUES ('book')"
    )
    ref_id = cursor.lastrowid

    connection.execute(
        """
        INSERT INTO books (viite_id, title, author, year, publisher)
        VALUES (?, ?, ?, ?, ?)
        """,
        (ref_id, title, "Robert Martin", 2008, "Pearson"),
    )
    return ref_id


def row_count(connection, table):
    return connection.execute(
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
    connection, reference_class, table
):
    columns = column_names(connection, table)
    missing = set(reference_class().get_all_fields()) - columns

    assert not missing


@pytest.mark.parametrize(
    "reference_class, table, optional_required",
    [
        (Book, "books", {"editor"}),
        (Article, "articles", set()),
        (Inproceedings, "inproceedings", set()),
    ],
)
def test_required_fields_are_not_null(
    connection, reference_class, table, optional_required
):
    not_null = {
        row[1]
        for row in connection.execute(f"PRAGMA table_info({table})")
        if row[3] == 1
    }

    required_fields = set(reference_class().fields["required"])
    required_fields -= optional_required

    assert required_fields <= not_null


def test_schema_can_be_executed_twice(connection):
    add_book(connection)

    connection.executescript(
        SCHEMA_PATH.read_text(encoding="utf-8")
    )

    assert row_count(connection, "refs") == 1
    assert row_count(connection, "books") == 1


def test_deleting_reference_cascades_to_book_and_tags(connection):
    ref_id = add_book(connection)

    connection.execute(
        "INSERT INTO tags (viite_id, name) VALUES (?, 'python')",
        (ref_id,),
    )

    connection.execute(
        "DELETE FROM refs WHERE id = ?", (ref_id,)
    )

    assert row_count(connection, "books") == 0
    assert row_count(connection, "tags") == 0


def test_duplicate_tag_for_same_reference_is_rejected(connection):
    ref_id = add_book(connection)

    connection.execute(
        "INSERT INTO tags (viite_id, name) VALUES (?, 'python')",
        (ref_id,),
    )

    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO tags (viite_id, name) VALUES (?, 'python')",
            (ref_id,),
        )


def test_tag_can_be_used_by_different_references(connection):
    first_id = add_book(connection, "First Book")
    second_id = add_book(connection, "Second Book")

    connection.execute(
        "INSERT INTO tags (viite_id, name) VALUES (?, 'python')",
        (first_id,),
    )
    connection.execute(
        "INSERT INTO tags (viite_id, name) VALUES (?, 'python')",
        (second_id,),
    )

    assert row_count(connection, "tags") == 2


def test_tag_requires_an_existing_reference(connection):
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO tags (viite_id, name) VALUES (999, 'python')"
        )


def test_duplicate_citekey_is_rejected(connection):
    connection.execute(
        "INSERT INTO refs (citekey, type) VALUES ('same', 'book')"
    )

    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO refs (citekey, type) VALUES ('same', 'article')"
        )


def test_multiple_null_citekeys_are_allowed(connection):
    connection.execute(
        "INSERT INTO refs (type) VALUES ('book')"
    )
    connection.execute(
        "INSERT INTO refs (type) VALUES ('book')"
    )

    assert row_count(connection, "refs") == 2
