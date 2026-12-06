from importlib import import_module
from unittest.mock import Mock

import pytest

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


@pytest.fixture(name="add_reference")
def fake_add_reference(monkeypatch, app_module):
    add = Mock()
    monkeypatch.setattr(app_module.reference_repository, "add_reference_manual", add)
    return add


@pytest.fixture(name="client")
def test_client(app_module):
    return app_module.app.test_client()


def flashed_messages(client):
    with client.session_transaction() as session:
        return session.get("_flashes", [])


def test_successful_add_saves_the_form_and_flashes_success(client, add_reference):
    response = client.post("/references_manual", data=FORM)

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    add_reference.assert_called_once_with(FORM)
    assert flashed_messages(client) == [
        ("success", "Successfully added a reference of type article")
    ]


def test_invalid_reference_data_flashes_error_and_no_success(client, add_reference):
    add_reference.side_effect = ValueError

    response = client.post("/references_manual", data={**FORM, "bogus": "x"})

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    assert flashed_messages(client) == [("error", "Invalid reference data")]


def test_missing_reference_type_flashes_error_and_no_success(client, add_reference):
    add_reference.side_effect = KeyError("type")
    form = {key: value for key, value in FORM.items() if key != "type"}

    response = client.post("/references_manual", data=form)

    assert response.status_code == 302
    assert flashed_messages(client) == [("error", "Reference type is missing")]
