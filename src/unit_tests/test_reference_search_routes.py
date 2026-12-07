from html.parser import HTMLParser
from importlib import import_module
from urllib.parse import parse_qs, urlsplit

import pytest

from entities.reference import Article, Book, Inproceedings


class ParsedPage(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.reference_ids = []
        self.forms = []
        self.links = []
        self.current_form = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "form":
            assert self.current_form is None, "Forms must not be nested"
            self.current_form = {"attributes": attributes, "inputs": []}
            self.forms.append(self.current_form)
        elif tag == "input":
            if self.current_form is not None:
                self.current_form["inputs"].append(attributes)
            if attributes.get("type") == "radio" and attributes.get("name") == "id":
                self.reference_ids.append(attributes["value"])
        elif tag == "a":
            self.links.append(attributes)

    def handle_endtag(self, tag):
        if tag == "form":
            self.current_form = None


@pytest.fixture(name="client")
def application_client(monkeypatch):
    # Repository reads are replaced, so these route tests never open a database.
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("TEST_ENV", "false")
    application = import_module("app")
    references = [
        Book(ref_id=10, ref_object={
            "id": 10, "author": "Robert Martin", "title": "Clean Code",
            "publisher": "Publisher", "year": 2008,
        }),
        Article(ref_id=20, ref_object={
            "id": 20, "author": "Ääkkönen, Maija", "title": "Algorithms",
            "journal": "Journal", "year": "2020",
        }),
        Inproceedings(ref_id=30, ref_object={
            "id": 30, "author": "Leena Test", "title": "An article on search",
            "booktitle": "Proceedings", "year": "2020",
        }),
    ]
    monkeypatch.setattr(application.reference_repository, "get_references", lambda: references)
    monkeypatch.setitem(application.app.config, "TESTING", True)
    return application.app.test_client()


@pytest.mark.parametrize("query, expected_ids", [
    ("", ["10", "20", "30"]),
    ("  ", ["10", "20", "30"]),
    ("MARTIN", ["10"]),
    ("clean", ["10"]),
    ("2008", ["10"]),
    ("2020", ["20", "30"]),
    ("ÄÄKKÖNEN", ["20"]),
    ("article", ["30"]),
    ("no match", []),
])
def test_list_shows_only_matching_references(client, query, expected_ids):
    response = client.get("/", query_string={"q": query})
    assert response.status_code == 200
    assert ParsedPage(response.get_data(as_text=True)).reference_ids == expected_ids


def test_search_query_does_not_select_the_reference_form(client):
    response = client.get("/", query_string={"q": "article"})
    assert "Add a source manually: book" in response.get_data(as_text=True)


def test_selected_type_and_query_are_kept_in_separate_get_forms(client):
    response = client.get("/", query_string={"q": "  clean  ", "choice": "article"})
    html = response.get_data(as_text=True)
    assert "Add a source manually: article" in html
    page = ParsedPage(html)
    search_form = next(form for form in page.forms if any(
        field.get("type") == "search" for field in form["inputs"]
    ))
    assert search_form["attributes"]["action"] == "/"
    assert search_form["attributes"]["method"] == "get"
    assert search_form["attributes"]["role"] == "search"
    assert any(field.get("name") == "q" and field.get("value") == "clean"
               for field in search_form["inputs"])
    assert any(field.get("name") == "choice" and field.get("value") == "article"
               for field in search_form["inputs"])
    type_form = page.forms[1]
    assert type_form["attributes"]["method"].lower() == "get"
    assert {"type": "hidden", "name": "q", "value": "clean"} in type_form["inputs"]


def test_clear_search_restores_all_references_and_keeps_form_type(client):
    response = client.get("/", query_string={"q": "clean", "choice": "article"})
    page = ParsedPage(response.get_data(as_text=True))
    clear_url = page.links[0]["href"]
    assert parse_qs(urlsplit(clear_url).query) == {"choice": ["article"]}
    cleared = client.get(clear_url)
    assert ParsedPage(cleared.get_data(as_text=True)).reference_ids == ["10", "20", "30"]
    assert "Add a source manually: article" in cleared.get_data(as_text=True)


def test_no_matches_has_a_distinct_message(client):
    html = client.get("/", query_string={"q": "no match"}).get_data(as_text=True)
    assert "No references match your search." in html
    assert "No references has been added yet" not in html


def test_empty_database_has_the_original_message(client, monkeypatch):
    application = import_module("app")
    monkeypatch.setattr(application.reference_repository, "get_references", lambda: [])
    html = client.get("/").get_data(as_text=True)
    assert "No references has been added yet" in html
    assert "No references match your search." not in html


def test_invalid_form_type_falls_back_to_book(client):
    html = client.get("/", query_string={"choice": "invalid"}).get_data(as_text=True)
    assert "Add a source manually: book" in html


def test_search_text_is_escaped_in_html(client):
    query = '\"><script>alert(1)</script>'
    html = client.get("/", query_string={"q": query}).get_data(as_text=True)
    assert "<script>" not in html
    page = ParsedPage(html)
    assert any(field.get("name") == "q" and field.get("value") == query
               for form in page.forms for field in form["inputs"])


def test_bibtex_download_still_contains_all_references_after_search(client):
    client.get("/", query_string={"q": "martin"})
    response = client.get("/references/bibtex")
    assert response.status_code == 200
    assert response.headers["Content-Disposition"] == "attachment; filename=references.bib"
    bibtex = response.get_data(as_text=True)
    assert "@book{ref10," in bibtex
    assert "@article{ref20," in bibtex
    assert "@inproceedings{ref30," in bibtex


def test_search_keeps_the_stylesheet_and_reference_list(client):
    html = client.get("/", query_string={"q": "clean"}).get_data(as_text=True)
    assert 'href="/static/style.css"' in html
    assert 'class="reference-list"' in html
    page = ParsedPage(html)
    search_form = next(form for form in page.forms
                       if form["attributes"].get("role") == "search")
    assert "reference-search" in search_form["attributes"]["class"].split()
    stylesheet = client.get("/static/style.css")
    assert stylesheet.status_code == 200
    assert stylesheet.mimetype == "text/css"
    assert ".reference-search" in stylesheet.get_data(as_text=True)
