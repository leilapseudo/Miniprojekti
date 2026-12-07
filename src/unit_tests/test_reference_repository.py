from collections import namedtuple
from unittest.mock import Mock, patch

import pytest

from entities.reference import Article, Book, Inproceedings
from repositories import reference_repository

# A fake database row: it has field names and can be read like a tuple.
Row = namedtuple("Row", ["id", "type", "viite_id", "title"])
RowWithoutType = namedtuple("RowWithoutType", ["viite_id", "title"])


# @patch("repositories.reference_repository.request_to_ref")
# def test_add_reference(mock_request_to_ref):
#     reference = Mock()
#     mock_request_to_ref.return_value = lambda x:
#     reference_repository.add_reference(reference)

def test_request_to_ref():
    mock_request_form_dict = {
        "type": "book",
        "title": "Testikirja",
        "year": "2026",
        "tags": "  books, research, books, , ",
    }
    result = reference_repository.request_to_ref(mock_request_form_dict)
    assert result.type == "book"
    assert result.info["title"] == "Testikirja"
    assert result.info["year"] == "2026"
    assert "type" not in result.info
    assert "tags" not in result.info
    assert result.tags == ["books", "research"]


def test_parse_tags_trims_and_discards_empty_and_duplicate_tags():
    assert reference_repository.parse_tags(" one, two, one, , ") == ["one", "two"]


def test_row_to_ref():
    result = reference_repository.row_to_ref(Row(1, "book", 5, "Clean Code"))
    assert isinstance(result, Book)
    assert result.id == 5
    assert result.info["title"] == "Clean Code"
    assert "viite_id" not in result.info
    assert "type" not in result.info


@patch("repositories.reference_repository.db")
def test_get_references(mock_db):
    mock_db.session.execute.side_effect = [
        Mock(fetchall=lambda: [Row(1, "book", 1, "B")]),
        Mock(fetchall=lambda: [Row(2, "inproceedings", 2, "I")]),
        Mock(fetchall=lambda: [Row(3, "article", 3, "A")]),
        Mock(fetchall=lambda: [(1, "book"), (1, "research"), (3, "journal")]),
    ]
    result = reference_repository.get_references()
    assert [type(ref) for ref in result] == [Book, Inproceedings, Article]
    assert [ref.id for ref in result] == [1, 2, 3]
    assert [ref.tags for ref in result] == [["book", "research"], [], ["journal"]]


@patch("repositories.reference_repository.db")
def test_get_reference(mock_db):
    mock_db.session.execute.side_effect = [
        Mock(fetchone=lambda: ("article",)),
        Mock(fetchone=lambda: RowWithoutType(3, "Algorithms")),
        Mock(fetchall=lambda: [("computing",), ("math",)]),
    ]
    result = reference_repository.get_reference(3)
    assert isinstance(result, Article)
    assert result.id == 3
    assert result.info["title"] == "Algorithms"
    assert result.tags == ["computing", "math"]


@patch("repositories.reference_repository.get_references")
def test_get_references_list_wrapped(mock_get_references):
    mock_get_references.return_value = ["ref"]
    assert reference_repository.get_references_list_wrapped() == [["ref"]]


@patch("repositories.reference_repository.db")
def test_add_reference(mock_db):
    form = {"type": "book", "title": "Testikirja"}
    reference_repository.add_reference_manual(form)
    assert mock_db.session.execute.call_count == 2  # one row in refs, one in books
    mock_db.session.commit.assert_called_once()


@patch("repositories.reference_repository.db")
def test_add_reference_with_tags(mock_db):
    form = {
        "type": "book",
        "title": "Testikirja",
        "tags": "books, research",
    }
    mock_db.session.execute.return_value.lastrowid = 7

    reference_repository.add_reference_manual(form)

    assert mock_db.session.execute.call_count == 3
    assert mock_db.session.execute.call_args_list[-1].args[1] == [
        {"viite_id": 7, "name": "books"},
        {"viite_id": 7, "name": "research"},
    ]
    mock_db.session.commit.assert_called_once()


@patch("repositories.reference_repository.db")
def test_add_reference_with_unknown_field_is_not_saved(mock_db):
    form = {"type": "book", "bogus": "x"}
    with pytest.raises(ValueError):
        reference_repository.add_reference_manual(form)
    mock_db.session.commit.assert_not_called()


@patch("repositories.reference_repository.tables", return_value=["books"])
@patch("repositories.reference_repository.db")
def test_update_book(mock_db, _mock_tables):
    reference_repository.update_book(4, {"type": "book", "title": "New"})
    mock_db.session.execute.assert_called_once()
    mock_db.session.commit.assert_called_once()


@patch("repositories.reference_repository.tables", return_value=["books"])
@patch("repositories.reference_repository.db")
def test_update_book_replaces_tags(mock_db, _mock_tables):
    reference_repository.update_book(
        4, {"type": "book", "title": "New", "tags": "updated, reviewed"}
    )

    assert mock_db.session.execute.call_count == 3
    assert mock_db.session.execute.call_args_list[1].args[1] == {"viite_id": 4}
    assert mock_db.session.execute.call_args_list[2].args[1] == [
        {"viite_id": 4, "name": "updated"},
        {"viite_id": 4, "name": "reviewed"},
    ]
    mock_db.session.commit.assert_called_once()


@patch("repositories.reference_repository.tables", return_value=["books"])
@patch("repositories.reference_repository.db")
def test_update_book_clears_tags_when_form_is_empty(mock_db, _mock_tables):
    reference_repository.update_book(4, {"type": "book", "title": "New", "tags": ""})

    assert mock_db.session.execute.call_count == 2
    mock_db.session.commit.assert_called_once()


@patch("repositories.reference_repository.tables", return_value=[])
@patch("repositories.reference_repository.db")
def test_update_book_with_unknown_table_is_not_saved(mock_db, _mock_tables):
    with pytest.raises(ValueError):
        reference_repository.update_book(4, {"type": "book", "title": "New"})
    mock_db.session.commit.assert_not_called()


@patch("repositories.reference_repository.db")
def test_delete_book(mock_db):
    reference_repository.delete_book(9)
    assert mock_db.session.execute.call_count == 5  # tags, reference-type tables, refs
    mock_db.session.commit.assert_called_once()

@patch("repositories.reference_repository.db")
def test_get_reference_returns_none_when_reference_does_not_exist(mock_db):
    mock_db.session.execute.return_value.fetchone.return_value = None

    result = reference_repository.get_reference(999)

    assert result is None
    mock_db.session.execute.assert_called_once()
