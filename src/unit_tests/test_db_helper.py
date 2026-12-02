from unittest.mock import mock_open, patch

import db_helper


@patch("db_helper.setup_db")
def test_reset_db(mock_setup_db):
    db_helper.reset_db()
    mock_setup_db.assert_called_once()


@patch("db_helper.db")
def test_tables(mock_db):
    mock_db.session.execute.return_value.fetchall.return_value = [("books",), ("refs",)]
    assert db_helper.tables() == ["books", "refs"]


@patch("db_helper.tables", return_value=[])
@patch("db_helper.db")
def test_setup_db_runs_the_schema(mock_db, _mock_tables):
    with patch("builtins.open", mock_open(read_data="CREATE TABLE x (id INTEGER);")):
        db_helper.setup_db()
    connection = mock_db.engine.raw_connection.return_value
    connection.cursor.return_value.executescript.assert_called_once_with(
        "CREATE TABLE x (id INTEGER);"
    )
    connection.close.assert_called_once()


@patch("db_helper.tables")
@patch("db_helper.db")
def test_create_missing_tables_does_not_drop_anything(mock_db, mock_tables):
    with patch("builtins.open", mock_open(read_data="CREATE TABLE IF NOT EXISTS x (id INTEGER);")):
        db_helper.create_missing_tables()
    mock_tables.assert_not_called()
    mock_db.session.execute.assert_not_called()
    connection = mock_db.engine.raw_connection.return_value
    connection.cursor.return_value.executescript.assert_called_once_with(
        "CREATE TABLE IF NOT EXISTS x (id INTEGER);"
    )
    connection.close.assert_called_once()


@patch("db_helper.tables", return_value=["books", "refs"])
@patch("db_helper.db")
def test_setup_db_drops_existing_tables_first(mock_db, _mock_tables):
    with patch("builtins.open", mock_open(read_data="")):
        db_helper.setup_db()
    assert mock_db.session.execute.call_count == 2  # one DROP per existing table
    mock_db.session.commit.assert_called_once()


@patch("db_helper.tables", return_value=[])
@patch("db_helper.db")
def test_setup_db_does_not_drop_anything_if_database_is_empty(mock_db, _mock_tables):
    with patch("builtins.open", mock_open(read_data="")):
        db_helper.setup_db()
    mock_db.session.execute.assert_not_called()
    mock_db.session.commit.assert_not_called()
