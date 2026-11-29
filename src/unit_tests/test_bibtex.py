import pytest

from bibtex import escape_bibtex, reference_to_bibtex, references_to_bibtex
from entities.reference import Article, Book, Inproceedings


def test_book_exports_fields_and_saved_citekey():
    book = Book(ref_id=1, ref_object={
        "id": 1,
        "citekey": "test2026",
        "author": "Testaaja, Tiina",
        "title": "Esimerkkikirja",
        "publisher": "Testikustantamo",
        "year": 2026,
        "isbn": "978-0000000000",
    })
    assert reference_to_bibtex(book) == (
        "@book{test2026,\n"
        "  author = {Testaaja, Tiina},\n"
        "  title = {Esimerkkikirja},\n"
        "  publisher = {Testikustantamo},\n"
        "  year = {2026},\n"
        "  isbn = {978-0000000000}\n"
        "}"
    )


@pytest.mark.parametrize("reference_class, special_field", [
    (Book, "publisher"),
    (Article, "journal"),
    (Inproceedings, "booktitle"),
])
def test_each_type_exports_its_own_fields(reference_class, special_field):
    reference = reference_class(ref_id=7, ref_object={
        "title": "Test reference", special_field: "Test publication",
    })
    result = reference_to_bibtex(reference)
    assert result.startswith(f"@{reference.type}{{ref7,\n")
    assert f"  {special_field} = {{Test publication}}" in result


def test_empty_fields_and_database_metadata_are_excluded():
    book = Book(ref_id=2, ref_object={
        "id": 2, "viite_id": 2, "citekey": None, "type": "book",
        "title": "Book", "editor": None, "volume": "", "note": "   ",
    })
    assert reference_to_bibtex(book) == "@book{ref2,\n  title = {Book}\n}"


def test_numeric_zero_is_not_treated_as_an_empty_value():
    book = Book(ref_id=3, ref_object={"title": "Book", "volume": 0})
    assert "volume = {0}" in reference_to_bibtex(book)


def test_latex_special_characters_are_escaped_once():
    assert escape_bibtex(r"A&B 50% $5 #1 a_b {x} ~ ^ \path") == (
        r"A\&B 50\% \$5 \#1 a\_b \textbraceleft{}x\textbraceright{} "
        r"\textasciitilde{} \textasciicircum{} \textbackslash{}path"
    )


def test_unicode_text_is_preserved():
    book = Book(ref_id=4, ref_object={"title": "Ääkköset: ä ö å – tutkimus"})
    assert "Ääkköset: ä ö å – tutkimus" in reference_to_bibtex(book)


def test_all_references_are_combined_and_have_distinct_fallback_keys():
    references = [
        Book(ref_id=1, ref_object={"title": "Book"}),
        Article(ref_id=2, ref_object={"title": "Article"}),
        Inproceedings(ref_id=3, ref_object={"title": "Conference paper"}),
    ]
    result = references_to_bibtex(references)
    assert "@book{ref1," in result
    assert "@article{ref2," in result
    assert "@inproceedings{ref3," in result
    assert result.count("\n\n") == 2
    assert result.endswith("\n")


def test_empty_collection_produces_empty_file():
    assert references_to_bibtex([]) == ""


def test_unsaved_reference_without_citekey_is_rejected():
    with pytest.raises(ValueError, match="saved ID or a citekey"):
        reference_to_bibtex(Book(ref_object={"title": "Unsaved"}))
