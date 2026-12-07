from collections import namedtuple

import pytest

from entities.reference import Article, Book
from repositories import reference_repository
from repositories.utils import validate_fields

ArticleRow = namedtuple("ArticleRow", ["viite_id", "title", "journal"])


@pytest.mark.parametrize("tags_value, expected", [
    (None, []),
    ("", []),
    ("   ", []),
    (",,,", []),
    ("single", ["single"]),
    ("b, a, c", ["b", "a", "c"]),
    ("  spaced out  ,tight", ["spaced out", "tight"]),
    ("Python, python", ["Python", "python"]),
    ("a,a,a", ["a"]),
])
def test_parse_tags(tags_value, expected):
    assert reference_repository.parse_tags(tags_value) == expected


def test_validate_fields_accepts_known_fields():
    validate_fields(["title", "year"], {"title": "Clean Code"})


def test_validate_fields_accepts_no_fields_at_all():
    validate_fields(["title"], {})


def test_validate_fields_rejects_an_unknown_field():
    with pytest.raises(ValueError):
        validate_fields(["title"], {"title": "Clean Code", "bogus": "x"})


def test_row_to_ref_without_a_row_returns_an_error_value():
    assert isinstance(reference_repository.row_to_ref(None), ValueError)


def test_row_to_ref_uses_the_given_type_when_the_row_has_none():
    result = reference_repository.row_to_ref(ArticleRow(8, "Algorithms", "Nature"), "article")
    assert isinstance(result, Article)
    assert result.id == 8
    assert result.info == {"title": "Algorithms", "journal": "Nature"}


def test_request_to_ref_builds_the_reference_type_from_the_form():
    result = reference_repository.request_to_ref({"type": "article", "title": "Algorithms"})
    assert isinstance(result, Article)
    assert result.info == {"title": "Algorithms"}
    assert not result.tags


def test_request_to_ref_without_a_type_raises_key_error():
    with pytest.raises(KeyError):
        reference_repository.request_to_ref({"title": "No type"})


def test_request_to_ref_does_not_change_the_original_form():
    form = {"type": "book", "title": "Clean Code", "tags": "python"}
    result = reference_repository.request_to_ref(form)
    assert isinstance(result, Book)
    assert form == {"type": "book", "title": "Clean Code", "tags": "python"}
