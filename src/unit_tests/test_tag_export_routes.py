from html.parser import HTMLParser
from importlib import import_module
import re

import pytest

from entities.reference import Article, Book, Inproceedings


class ExportFormParser(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.form_attributes = None
        self.options = []
        self.in_export_form = False
        self.in_tag_select = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "form":
            self.in_export_form = attributes.get("action") == "/references/bibtex"
            if self.in_export_form:
                self.form_attributes = attributes
        elif tag == "select" and self.in_export_form:
            self.in_tag_select = attributes.get("name") == "tag"
        elif tag == "option" and self.in_tag_select:
            self.options.append(attributes["value"])

    def handle_endtag(self, tag):
        if tag == "form":
            self.in_export_form = False
        elif tag == "select":
            self.in_tag_select = False


@pytest.fixture(name="client")
def tag_export_client(monkeypatch):
    # All repository reads are replaced; the user's database is never opened.
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("TEST_ENV", "false")
    application = import_module("app")
    references = [
        Book(ref_id=1, ref_object={
            "id": 1, "author": "Book Author", "title": "Book",
            "year": 2026, "publisher": "Publisher",
        }),
        Article(ref_id=2, ref_object={
            "id": 2, "author": "Article Author", "title": "Article",
            "year": 2025, "journal": "Journal",
        }),
        Inproceedings(ref_id=3, ref_object={
            "id": 3, "author": "Conference Author", "title": "Conference paper",
            "year": 2024, "booktitle": "Proceedings",
        }),
        Book(ref_id=4, ref_object={
            "id": 4, "author": "Other Author", "title": "Other Book",
            "year": 2023, "publisher": "Publisher",
        }),
        Book(ref_id=5, ref_object={
            "id": 5, "author": "Untagged Author", "title": "Untagged Book",
            "year": 2022, "publisher": "Publisher",
        }),
        Article(ref_id=6, ref_object={
            "id": 6, "author": "Case Author", "title": "Case Article",
            "year": 2021, "journal": "Journal",
        }),
        Article(ref_id=7, ref_object={
            "id": 7, "author": "Special Author", "title": "Special Article",
            "year": 2020, "journal": "Journal",
        }),
    ]
    references[0].tags = ["python", "research"]
    references[1].tags = ["python"]
    references[2].tags = ["python", "conferences"]
    references[3].tags = ["python-testing"]
    references[5].tags = ["Python"]
    references[6].tags = ["C++", "R&D", "Ääkkönen", "100%", "a_b"]
    monkeypatch.setattr(application.reference_repository, "get_references", lambda: references)
    monkeypatch.setitem(application.app.config, "TESTING", True)
    return application.app.test_client()


def export_keys(response):
    return re.findall(r"^@\w+\{([^,]+),", response.get_data(as_text=True), re.MULTILINE)


def test_export_form_has_unique_tag_names_from_all_references(client):
    # A text search must not hide export options from other references.
    html = client.get("/", query_string={"q": "Untagged Book"}).get_data(as_text=True)
    form = ExportFormParser(html)
    assert form.form_attributes["method"].lower() == "get"
    assert form.form_attributes["class"] == "reference-export"
    assert form.options == ["", *sorted({
        "python", "research", "conferences", "python-testing", "Python",
        "C++", "R&D", "Ääkkönen", "100%", "a_b",
    })]
    assert "All references" in html


def test_selected_tag_exports_all_three_types_without_duplicates(client):
    response = client.get("/references/bibtex", query_string={"tag": "python"})
    assert response.status_code == 200
    assert response.mimetype == "application/x-bibtex"
    assert response.headers["Content-Disposition"] == "attachment; filename=references.bib"
    keys = export_keys(response)
    assert set(keys) == {"ref1", "ref2", "ref3"}
    assert len(keys) == 3
    bibtex = response.get_data(as_text=True)
    assert "@book{ref1," in bibtex
    assert "@article{ref2," in bibtex
    assert "@inproceedings{ref3," in bibtex
    assert "tags =" not in bibtex


@pytest.mark.parametrize("query_string", [{}, {"tag": ""}, {"tag": "   "}])
def test_no_tag_keeps_the_existing_all_reference_export(client, query_string):
    response = client.get("/references/bibtex", query_string=query_string)
    assert response.status_code == 200
    assert set(export_keys(response)) == {f"ref{number}" for number in range(1, 8)}


@pytest.mark.parametrize("tag, expected_keys", [
    ("python-testing", {"ref4"}),
    ("Python", {"ref6"}),
    ("C++", {"ref7"}),
    ("R&D", {"ref7"}),
    ("Ääkkönen", {"ref7"}),
    ("100%", {"ref7"}),
    ("a_b", {"ref7"}),
])
def test_export_uses_exact_tag_names_and_url_encoded_characters(client, tag, expected_keys):
    response = client.get("/references/bibtex", query_string={"tag": tag})
    assert response.status_code == 200
    assert set(export_keys(response)) == expected_keys


@pytest.mark.parametrize("tag", ["missing", "py", "PYTHON"])
def test_missing_tag_never_falls_back_to_exporting_everything(client, tag):
    response = client.get("/references/bibtex", query_string={"tag": tag})
    assert response.status_code == 404
    assert "No references found for the selected tag." in response.get_data(as_text=True)
    assert "Content-Disposition" not in response.headers


def test_text_search_does_not_change_the_tag_based_export(client):
    client.get("/", query_string={"q": "Untagged Book"})
    response = client.get("/references/bibtex", query_string={"tag": "python"})
    assert set(export_keys(response)) == {"ref1", "ref2", "ref3"}


def test_empty_database_still_allows_the_original_empty_export(client, monkeypatch):
    application = import_module("app")
    monkeypatch.setattr(application.reference_repository, "get_references", lambda: [])
    form = ExportFormParser(client.get("/").get_data(as_text=True))
    assert form.options == [""]
    response = client.get("/references/bibtex")
    assert response.status_code == 200
    assert response.data == b""
    assert client.get("/references/bibtex", query_string={"tag": "python"}).status_code == 404


def test_export_select_uses_the_existing_stylesheet(client):
    css = client.get("/static/style.css")
    assert css.status_code == 200
    assert ".reference-export select" in css.get_data(as_text=True)
