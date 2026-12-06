from importlib import import_module
from unittest.mock import Mock

import pytest

DOI_FIELDS = {
    "type": "article",
    "author": "LeCun, Yann",
    "title": "Deep learning",
    "year": 2015,
    "journal": "Nature",
}

FORM = {"type": "article", "author": "Maija Malli", "title": "Test Article",
        "journal": "Test Journal", "year": "2022"}


@pytest.fixture(name="app_module")
def application_module(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("TEST_ENV", "false")
    application = import_module("app")
    monkeypatch.setitem(application.app.config, "TESTING", True)
    monkeypatch.setattr(application.app, "secret_key", "test-secret")
    return application


@pytest.fixture(name="doi_lookup")
def fake_doi_lookup(monkeypatch, app_module):
    lookup = Mock(return_value=dict(DOI_FIELDS))
    monkeypatch.setattr(app_module, "get_doi_reference_dict", lookup)
    return lookup


@pytest.fixture(name="add_reference")
def fake_add_reference(monkeypatch, app_module):
    add = Mock()
    monkeypatch.setattr(app_module.reference_repository, "add_reference_manual", add)
    return add


@pytest.fixture(name="client")
def test_client(app_module):
    return app_module.app.test_client()


def post_doi(client, doi="10.1038/nature14539"):
    return client.post("/references_doi", data={"doi_url": doi})


def flashed_messages(client):
    with client.session_transaction() as session:
        return session.get("_flashes", [])


def test_successful_import_saves_the_reference_and_flashes_success(
        client, doi_lookup, add_reference):
    response = post_doi(client)

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    doi_lookup.assert_called_once_with("10.1038/nature14539")
    add_reference.assert_called_once_with(DOI_FIELDS)
    assert flashed_messages(client) == [
        ("success", "Successfully added a reference of type article")
    ]


def test_failed_lookup_flashes_the_error_and_does_not_save(
        client, doi_lookup, add_reference):
    doi_lookup.side_effect = ValueError("Invalid DOI: asdasda")

    response = post_doi(client, "asdasda")

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    add_reference.assert_not_called()
    assert flashed_messages(client) == [("error", "Invalid DOI: asdasda")]


def test_unsupported_type_flashes_the_error_and_does_not_save(
        client, doi_lookup, add_reference):
    doi_lookup.side_effect = ValueError("Unsupported reference type: book-chapter")

    post_doi(client, "10.1007/978-3-319-24574-4_28")

    add_reference.assert_not_called()
    assert flashed_messages(client) == [
        ("error", "Unsupported reference type: book-chapter")
    ]


def test_invalid_reference_data_flashes_error_for_doi(
        client, doi_lookup, add_reference):
    add_reference.side_effect = ValueError

    response = post_doi(client)

    assert response.status_code == 302
    assert doi_lookup.call_count == 1
    assert flashed_messages(client) == [("error", "Invalid reference data")]


def test_missing_reference_type_flashes_error_for_doi(
        client, doi_lookup, add_reference):
    add_reference.side_effect = KeyError("type")

    response = post_doi(client)

    assert response.status_code == 302
    assert doi_lookup.call_count == 1
    assert flashed_messages(client) == [("error", "Reference type is missing")]


@pytest.mark.usefixtures("add_reference")
def test_flash_messages_are_shown_once_on_the_front_page(
        client, monkeypatch, app_module, doi_lookup):
    monkeypatch.setattr(app_module.reference_repository, "get_references", lambda: [])
    doi_lookup.side_effect = ValueError("Invalid DOI: asdasda")
    post_doi(client, "asdasda")

    first_page = client.get("/").get_data(as_text=True)
    second_page = client.get("/").get_data(as_text=True)

    assert 'class="flash flash-error"' in first_page
    assert "Invalid DOI: asdasda" in first_page
    assert "Invalid DOI: asdasda" not in second_page


def test_successful_add_saves_the_form_and_flashes_success(client, add_reference):
    response = client.post("/references_manual", data=FORM)

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    add_reference.assert_called_once_with(FORM)
    assert flashed_messages(client) == [
        ("success", "Successfully added a reference of type article")
    ]


def test_invalid_reference_data_flashes_error_for_manual_add(client, add_reference):
    add_reference.side_effect = ValueError

    response = client.post("/references_manual", data={**FORM, "bogus": "x"})

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    assert flashed_messages(client) == [("error", "Invalid reference data")]


def test_missing_reference_type_flashes_error_for_manual_add(client, add_reference):
    add_reference.side_effect = KeyError("type")
    form = {key: value for key, value in FORM.items() if key != "type"}

    response = client.post("/references_manual", data=form)

    assert response.status_code == 302
    assert flashed_messages(client) == [("error", "Reference type is missing")]
