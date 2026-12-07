from unittest.mock import patch

import pytest

from repositories import reference_repository


def statements_of(mock_db):
    return [str(call.args[0]) for call in mock_db.session.execute.call_args_list]


@patch("repositories.reference_repository.db")
def test_delete_removes_the_tags_first_and_the_reference_last(mock_db):
    reference_repository.delete_book(9)
    deleted_from = [statement.split()[2] for statement in statements_of(mock_db)]
    assert deleted_from[0] == "tags"
    assert deleted_from[-1] == "refs"
    assert set(deleted_from) == {"tags", "books", "inproceedings", "articles", "refs"}


@patch("repositories.reference_repository.db")
def test_delete_only_targets_the_given_id(mock_db):
    reference_repository.delete_book(9)
    parameters = [call.args[1] for call in mock_db.session.execute.call_args_list]
    assert parameters == [{"viite_id": 9}] * 5


@patch("repositories.reference_repository.db")
def test_get_references_without_data_does_not_query_tags(mock_db):
    mock_db.session.execute.return_value.fetchall.return_value = []
    result = reference_repository.get_references()
    assert not result
    assert mock_db.session.execute.call_count == 3


@pytest.mark.parametrize("ref_type, table", [
    ("book", "books"),
    ("article", "articles"),
    ("inproceedings", "inproceedings"),
])
@patch("repositories.reference_repository.db")
def test_add_inserts_into_the_table_of_the_reference_type(mock_db, ref_type, table):
    mock_db.session.execute.return_value.lastrowid = 12
    reference_repository.add_reference_manual({"type": ref_type, "title": "Some title"})
    reference_insert, type_insert = mock_db.session.execute.call_args_list[:2]
    assert str(reference_insert.args[0]).startswith("INSERT INTO refs")
    assert reference_insert.args[1] == {"type": ref_type}
    assert str(type_insert.args[0]).startswith(f"INSERT INTO {table} (")
    assert type_insert.args[1] == {"title": "Some title", "viite_id": 12}


@patch("repositories.reference_repository.db")
def test_add_without_a_type_does_not_touch_the_database(mock_db):
    with pytest.raises(KeyError):
        reference_repository.add_reference_manual({"title": "No type"})
    mock_db.session.execute.assert_not_called()
    mock_db.session.commit.assert_not_called()


@patch("repositories.reference_repository.tables", return_value=["articles"])
@patch("repositories.reference_repository.db")
def test_update_sets_the_form_values_for_the_given_id(mock_db, _mock_tables):
    form = {"type": "article", "title": "Updated", "year": "2021"}
    reference_repository.update_book(8, form)
    update_call = mock_db.session.execute.call_args_list[0]
    statement = str(update_call.args[0])
    assert statement.startswith("UPDATE articles SET ")
    assert "title = :title" in statement
    assert "type" not in statement
    assert update_call.args[1] == {"title": "Updated", "year": "2021", "viite_id": 8}


@patch("repositories.reference_repository.tables", return_value=["books"])
@patch("repositories.reference_repository.db")
def test_update_without_tags_in_the_form_keeps_the_existing_tags(mock_db, _mock_tables):
    reference_repository.update_book(3, {"type": "book", "title": "Updated"})
    assert len(statements_of(mock_db)) == 1
    assert not any("tags" in statement for statement in statements_of(mock_db))
