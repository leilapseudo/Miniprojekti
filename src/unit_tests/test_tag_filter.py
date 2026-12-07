from copy import deepcopy

import pytest

from entities.reference import Article, Book, Inproceedings
from reference_search import filter_references_by_tag


@pytest.fixture(name="references")
def tagged_reference_data():
    references = [
        Book(ref_id=1, ref_object={"title": "Book"}),
        Article(ref_id=2, ref_object={"title": "Article"}),
        Inproceedings(ref_id=3, ref_object={"title": "Conference paper"}),
        Book(ref_id=4, ref_object={"title": "Prefix match"}),
        Book(ref_id=5, ref_object={"title": "No tags"}),
        Article(ref_id=6, ref_object={"title": "Different case"}),
    ]
    references[0].tags = ["python", "research"]
    references[1].tags = ["python"]
    references[2].tags = ["conferences", "python"]
    references[3].tags = ["python-testing"]
    references[5].tags = ["Python"]
    return references


@pytest.mark.parametrize("tag, expected_ids", [
    ("python", [1, 2, 3]),
    ("python-testing", [4]),
    ("Python", [6]),
    ("research", [1]),
    ("conferences", [3]),
    ("py", []),
    ("missing", []),
])
def test_filters_by_complete_stored_name(references, tag, expected_ids):
    assert [ref.id for ref in filter_references_by_tag(references, tag)] == expected_ids


@pytest.mark.parametrize("tag", ["", None])
def test_no_tag_selection_keeps_all_references(references, tag):
    assert filter_references_by_tag(references, tag) == references


def test_empty_collection_has_no_matches():
    assert not filter_references_by_tag([], "python")


def test_a_reference_with_multiple_tags_is_exported_once(references):
    assert [ref.id for ref in filter_references_by_tag(references[:1], "python")] == [1]


def test_filter_keeps_reference_objects_and_original_data(references):
    before = deepcopy([(ref.info, ref.tags) for ref in references])
    result = filter_references_by_tag(references, "python")
    assert result[0] is references[0]
    assert [(ref.info, ref.tags) for ref in references] == before
    assert len(references) == 6


@pytest.mark.parametrize("tag", ["C++", "R&D", "Ääkkönen", "100%", "a_b"])
def test_tag_characters_are_matched_literally(tag):
    reference = Article(ref_id=1)
    reference.tags = [tag]
    assert filter_references_by_tag([reference], tag) == [reference]
