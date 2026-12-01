from copy import deepcopy

import pytest

from entities.reference import Article, Book, Inproceedings
from reference_search import filter_references


@pytest.fixture(name="references")
def reference_data():
    return [
        Book(ref_id=10, ref_object={
            "author": "Robert Martin", "title": "Clean Code", "year": 2008,
        }),
        Article(ref_id=20, ref_object={
            "author": "Ääkkönen, Maija", "title": "Algorithms", "year": "2020",
        }),
        Inproceedings(ref_id=30, ref_object={
            "author": "Leena Test", "title": "An article on search", "year": "2020",
        }),
    ]


@pytest.mark.parametrize("keyword, expected_ids", [
    ("martin", [10]),
    ("CLEAN", [10]),
    ("2008", [10]),
    ("2020", [20, 30]),
    ("20", [10, 20, 30]),
    ("ÄÄKKÖNEN", [20]),
    ("article", [30]),
    ("  algorithms  ", [20]),
    ("not present", []),
])
def test_matches_author_title_or_year(references, keyword, expected_ids):
    result = filter_references(references, keyword)
    assert [reference.id for reference in result] == expected_ids


@pytest.mark.parametrize("keyword", ["", "   ", "\t\n"])
def test_empty_query_returns_all_references(references, keyword):
    assert filter_references(references, keyword) == references


def test_empty_collection_returns_no_matches():
    assert not filter_references([], "martin")


def test_a_reference_matching_multiple_fields_is_returned_once():
    reference = Book(ref_id=1, ref_object={
        "author": "Martin", "title": "Martin's book", "year": 2008,
    })
    assert filter_references([reference], "martin") == [reference]


def test_search_preserves_original_objects_and_data(references):
    before = deepcopy([reference.info for reference in references])
    result = filter_references(references, "clean")
    assert result[0] is references[0]
    assert [reference.info for reference in references] == before
    assert len(references) == 3


@pytest.mark.parametrize("keyword, expected_match", [
    ("none", False),
    ("0", True),
])
def test_missing_values_and_zero_year(keyword, expected_match):
    reference = Book(ref_id=1, ref_object={"author": None, "year": 0})
    assert bool(filter_references([reference], keyword)) == expected_match


def test_reference_without_info_does_not_match():
    assert not filter_references([Book(ref_id=1)], "book")


@pytest.mark.parametrize("keyword, expected_ids", [
    ("%", [1]),
    ("_", [2]),
    ("[", [3]),
])
def test_search_characters_are_literal(keyword, expected_ids):
    references = [
        Book(ref_id=1, ref_object={"title": "100% coverage"}),
        Book(ref_id=2, ref_object={"title": "snake_case"}),
        Book(ref_id=3, ref_object={"title": "[Draft]"}),
    ]
    assert [reference.id for reference in filter_references(references, keyword)] == expected_ids
