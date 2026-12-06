from importlib import import_module
import re

from flask import Flask
import pytest
from sqlalchemy import text


@pytest.fixture(name="database_client")
def isolated_tag_database_client(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("TEST_ENV", "false")
    application = import_module("app")
    database = import_module("config").db
    helpers = import_module("db_helper")

    # Give the existing handlers a separate app and database, regardless of .env.
    test_app = Flask(__name__, root_path=application.app.root_path)
    test_app.config.update(
        TESTING=True,
        SECRET_KEY="tag-export-database-test",
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
    )
    database.init_app(test_app)
    for rule in application.app.url_map.iter_rules():
        if rule.endpoint != "static":
            test_app.add_url_rule(
                rule.rule,
                endpoint=rule.endpoint,
                view_func=application.app.view_functions[rule.endpoint],
                methods=rule.methods,
            )

    with test_app.app_context():
        assert database.engine.url.database == ":memory:"
        helpers.create_missing_tables()
        client = test_app.test_client()
        examples = [
            {"type": "book", "author": "Book Author", "title": "Tagged Book",
             "year": "2026", "publisher": "Publisher", "tags": "python, research"},
            {"type": "article", "author": "Article Author", "title": "Tagged Article",
             "year": "2025", "journal": "Journal", "tags": "python"},
            {"type": "inproceedings", "author": "Conference Author", "title": "Conference",
             "year": "2024", "booktitle": "Proceedings", "tags": "python, conferences"},
            {"type": "book", "author": "Other Author", "title": "Other Book",
             "year": "2023", "publisher": "Publisher", "tags": "python-testing"},
            {"type": "book", "author": "Untagged Author", "title": "Untagged Book",
             "year": "2022", "publisher": "Publisher", "tags": ""},
            {"type": "article", "author": "Case Author", "title": "Case Article",
             "year": "2021", "journal": "Journal", "tags": "Python"},
            {"type": "article", "author": "Special Author", "title": "Special Article",
             "year": "2020", "journal": "Journal", "tags": "C++, Ääkkönen, R&D"},
        ]
        for values in examples:
            assert client.post("/references_manual", data=values).status_code == 302
        try:
            yield client, database
        finally:
            database.session.remove()
            database.engine.dispose()


def export_keys(response):
    return re.findall(r"^@\w+\{([^,]+),", response.get_data(as_text=True), re.MULTILINE)


@pytest.mark.parametrize("tag, expected_ids", [
    ("", {1, 2, 3, 4, 5, 6, 7}),
    ("python", {1, 2, 3}),
    ("python-testing", {4}),
    ("Python", {6}),
    ("research", {1}),
    ("C++", {7}),
    ("Ääkkönen", {7}),
    ("R&D", {7}),
])
def test_export_reads_real_database_tags(database_client, tag, expected_ids):
    client, _database = database_client
    response = client.get("/references/bibtex", query_string={"tag": tag})
    assert response.status_code == 200
    keys = export_keys(response)
    assert set(keys) == {f"ref{reference_id}" for reference_id in expected_ids}
    assert len(keys) == len(expected_ids)


def test_export_does_not_change_database_rows(database_client):
    client, database = database_client
    tables = ["refs", "books", "articles", "inproceedings", "tags"]
    before = {
        table: database.session.execute(text(f"SELECT * FROM {table} ORDER BY 1")).fetchall()
        for table in tables
    }
    assert client.get("/references/bibtex", query_string={"tag": "python"}).status_code == 200
    after = {
        table: database.session.execute(text(f"SELECT * FROM {table} ORDER BY 1")).fetchall()
        for table in tables
    }
    assert before == after


def test_export_reflects_tag_updates_and_reference_deletions(database_client):
    client, _database = database_client
    assert client.post("/references/1", data={
        "type": "book", "title": "Tagged Book", "tags": "changed",
    }).status_code == 302
    response = client.get("/references/bibtex", query_string={"tag": "python"})
    assert set(export_keys(response)) == {"ref2", "ref3"}
    assert client.post("/delete", data={"id": 2}).status_code == 302
    response = client.get("/references/bibtex", query_string={"tag": "python"})
    assert export_keys(response) == ["ref3"]
    assert client.post("/delete", data={"id": 3}).status_code == 302
    assert client.get("/references/bibtex", query_string={"tag": "python"}).status_code == 404
    html = client.get("/").get_data(as_text=True)
    assert '<option value="python">' not in html
    assert '<option value="changed">' in html
    assert set(export_keys(client.get("/references/bibtex"))) == {
        "ref1", "ref4", "ref5", "ref6", "ref7",
    }
