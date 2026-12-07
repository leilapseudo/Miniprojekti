
import json
from unittest.mock import Mock

import pytest
import requests

import doi


def crossref_response(**message):
    """Builds a fake Crossref response with sensible defaults."""
    base = {
        "type": "journal-article",
        "title": ["Deep learning"],
        "author": [{"family": "LeCun", "given": "Yann"}],
        "issued": {"date-parts": [[2015, 5]]},
        "container-title": ["Nature"],
        "volume": "521",
        "page": "436-444",
        "DOI": "10.1038/nature14539",
        "publisher": "Springer",
    }
    base.update(message)
    return {"message": base}


@pytest.fixture(name="crossref")
def fake_crossref(monkeypatch):
    """Lets a test choose what Crossref returns, without any network access."""

    def set_response(response):
        monkeypatch.setattr(doi, "get_metadata_json", lambda _doi: response)

    return set_response


# define_type

@pytest.mark.parametrize("crossref_type, expected", [
    ("journal-article", "article"),
    ("proceedings-article", "inproceedings"),
    ("book", "book"),
    ("monograph", "book"),
    ("edited-book", "book"),
    ("book-chapter", None),
    ("dataset", None),
    (None, None),
])
def test_define_type(crossref_type, expected):
    assert doi.define_type(crossref_type) == expected


# fields that depend on the reference type

def test_article_has_journal(crossref):
    crossref(crossref_response())
    fields = doi.get_doi_reference_dict("10.1038/nature14539")
    assert fields["type"] == "article"
    assert fields["journal"] == "Nature"
    assert "booktitle" not in fields
    assert "publisher" not in fields


def test_inproceedings_has_booktitle(crossref):
    crossref(crossref_response(**{
        "type": "proceedings-article",
        "container-title": ["Proceedings of KDD"],
    }))
    fields = doi.get_doi_reference_dict("10.1145/2939672.2939785")
    assert fields["type"] == "inproceedings"
    assert fields["booktitle"] == "Proceedings of KDD"
    assert "journal" not in fields
    assert "publisher" not in fields


def test_book_has_publisher(crossref):
    crossref(crossref_response(type="book", **{"container-title": []}))
    fields = doi.get_doi_reference_dict("10.1007/978-3-319-24277-4")
    assert fields["type"] == "book"
    assert fields["publisher"] == "Springer"
    assert "journal" not in fields
    assert "booktitle" not in fields


# fields shared by every type

def test_common_fields_are_filled(crossref):
    crossref(crossref_response())
    fields = doi.get_doi_reference_dict("10.1038/nature14539")
    assert fields["title"] == "Deep learning"
    assert fields["author"] == "LeCun, Yann"
    assert fields["year"] == 2015
    assert fields["month"] == 5
    assert fields["volume"] == "521"
    assert fields["pages"] == "436-444"
    assert fields["doi"] == "10.1038/nature14539"


def test_several_authors_are_joined_with_and(crossref):
    crossref(crossref_response(author=[
        {"family": "Chen", "given": "Tianqi"},
        {"family": "Guestrin", "given": "Carlos"},
    ]))
    fields = doi.get_doi_reference_dict("10.1234/some-doi")
    assert fields["author"] == "Chen, Tianqi and Guestrin, Carlos"


def test_date_with_only_a_year_has_no_month(crossref):
    crossref(crossref_response(issued={"date-parts": [[2015]]}))
    fields = doi.get_doi_reference_dict("10.1234/some-doi")
    assert fields["year"] == 2015
    assert fields["month"] is None


# errors

def test_unsupported_type_raises_value_error(crossref):
    crossref(crossref_response(type="book-chapter"))
    with pytest.raises(ValueError, match="Unsupported reference type: book-chapter"):
        doi.get_doi_reference_dict("10.1007/978-3-319-24574-4_28")


@pytest.mark.parametrize("error", [
    requests.ConnectionError("no network"),
    requests.Timeout("too slow"),
    json.JSONDecodeError("not json", "Resource not found", 0),
    ValueError("invalid response"),
    KeyError("message"),
])
def test_failed_lookup_raises_invalid_doi(monkeypatch, error):
    def failing_lookup(_doi):
        raise error

    monkeypatch.setattr(doi, "get_metadata_json", failing_lookup)

    with pytest.raises(ValueError, match="Invalid DOI: 10.1234/some-doi"):
        doi.get_doi_reference_dict("10.1234/some-doi")


@pytest.mark.parametrize("missing_key, expected_text", [
    ("container-title", "journal"),
    ("title", "title"),
    ("author", "author"),
    ("issued", "year"),
])
def test_missing_required_field_raises_value_error(crossref, missing_key, expected_text):
    response = crossref_response()
    del response["message"][missing_key]
    crossref(response)
    with pytest.raises(ValueError, match=f"DOI metadata is missing: .*{expected_text}"):
        doi.get_doi_reference_dict("10.1234/some-doi")


def test_empty_container_title_list_raises_value_error(crossref):
    crossref(crossref_response(**{"container-title": []}))
    with pytest.raises(ValueError, match="journal"):
        doi.get_doi_reference_dict("10.1234/some-doi")


# the network call itself

def test_get_metadata_json_uses_a_timeout(monkeypatch):
    fake_get = Mock()
    fake_get.return_value.json.return_value = {"message": {}}
    monkeypatch.setattr(doi.requests, "get", fake_get)

    assert doi.get_metadata_json("10.1/x") == {"message": {}}
    fake_get.assert_called_once_with(
        "https://api.crossref.org/works/10.1/x", timeout=doi.REQUEST_TIMEOUT
    )

def test_invalid_doi_syntax_raises_value_error():
    with pytest.raises(ValueError, match="Invalid DOI: asdasda"):
        doi.get_doi_reference_dict("asdasda")
