
from importlib import import_module
from unittest.mock import Mock

import pytest

from entities.reference import Book


@pytest.fixture(name="web_app")
def web_application(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("TEST_ENV", "false")
    monkeypatch.setenv("SECRET_KEY", "test-secret")

    module = import_module("app")
    monkeypatch.setitem(module.app.config, "TESTING", True)
    monkeypatch.setattr(module.app, "secret_key", "test-secret")

    return module


@pytest.fixture(name="client")
def web_client(web_app):
    return web_app.app.test_client()


def test_edit_without_id_redirects_to_front_page(client):
    response = client.get("/edit")

    assert response.status_code == 302
    assert response.headers["Location"] == "/"


def test_edit_with_id_redirects_to_reference(client):
    response = client.get("/edit?id=5")

    assert response.status_code == 302
    assert response.headers["Location"] == "/references/5"


def test_edit_page_displays_reference_values(
    client, web_app, monkeypatch
):
    reference = Book(
        ref_object={
            "author": "Robert Martin",
            "title": "Clean Code",
            "publisher": "Pearson",
            "year": "2008",
            "editor": "",
        },
        ref_id=4,
    )
    reference.tags = ["python", "testing"]

    monkeypatch.setattr(
        web_app.reference_repository,
        "get_reference",
        lambda _id: reference,
    )

    response = client.get("/references/4")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert 'action="/references/4"' in html
    assert 'value="Clean Code"' in html
    assert 'value="Robert Martin"' in html
    assert 'value="python, testing"' in html
    assert 'name="type" value="book"' in html


def test_edit_page_returns_404_for_missing_reference(
    client, web_app, monkeypatch
):
    monkeypatch.setattr(
        web_app.reference_repository,
        "get_reference",
        lambda _id: None,
    )

    response = client.get("/references/999")

    assert response.status_code == 404


def test_edit_page_returns_404_for_non_numeric_id(client):
    response = client.get("/references/abc")

    assert response.status_code == 404


def test_saving_edit_updates_reference(
    client, web_app, monkeypatch
):
    update = Mock()

    monkeypatch.setattr(
        web_app.reference_repository,
        "update_book",
        update,
    )

    form = {
        "type": "article",
        "title": "Updated Article",
        "year": "2021",
    }

    response = client.post("/references/7", data=form)

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    update.assert_called_once_with(7, form)


def test_delete_removes_selected_reference(
    client, web_app, monkeypatch
):
    delete = Mock()

    monkeypatch.setattr(
        web_app.reference_repository,
        "delete_book",
        delete,
    )

    response = client.post("/delete", data={"id": "5"})

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    delete.assert_called_once_with(5)


@pytest.mark.parametrize(
    "form",
    [
        {},
        {"id": ""},
        {"id": "abc"},
    ],
)
def test_delete_with_invalid_id_deletes_nothing(
    client, web_app, monkeypatch, form
):
    delete = Mock()

    monkeypatch.setattr(
        web_app.reference_repository,
        "delete_book",
        delete,
    )

    response = client.post("/delete", data=form)

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    delete.assert_not_called()


def test_delete_route_does_not_accept_get(client):
    response = client.get("/delete?id=5")

    assert response.status_code == 405
