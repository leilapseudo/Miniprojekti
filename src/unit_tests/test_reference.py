from entities.reference import Article, Book, Inproceedings, Reference, ReferenceBuilder


def test_reference_init():
    ref = Reference(["a"], ["b"], ["c"], "misc", "book", ref_id=3, ref_object={"a": "x"})

    assert ref.id == 3
    assert ref.type == "book"
    assert ref.db_table == "misc"
    assert ref.info == {"a": "x"}
    assert ref.fields == {"required": ["a"], "optional": ["b"], "non_standard": ["c"]}


def test_is_required():
    book = Book()

    assert book.is_required("title")
    assert not book.is_required("pages")


def test_set_id():
    book = Book()
    book.set_id(7)

    assert book.id == 7


def test_get_all_fields():
    ref = Reference(["a"], ["b"], ["c"], "misc", "book")

    assert ref.get_all_fields() == ["a", "b", "c"]


def test_book_init():
    book = Book(ref_object={"title": "Clean Code"}, ref_id=3)

    assert book.type == "book"
    assert book.db_table == "books"
    assert book.id == 3
    assert book.info["title"] == "Clean Code"
    for field in ["author", "title", "publisher", "year"]:
        assert field in book.fields["required"]
    for field in ["volume", "number", "pages", "month", "note"]:
        assert field in book.fields["optional"]
    for field in ["doi", "issn", "isbn"]:
        assert field in book.fields["non_standard"]


def test_article_init():
    article = Article(ref_object={"title": "Algorithms"}, ref_id=4)

    assert article.type == "article"
    assert article.db_table == "articles"
    assert article.id == 4
    assert article.info["title"] == "Algorithms"
    assert "journal" in article.fields["required"]


def test_inproceedings_init():
    paper = Inproceedings(ref_object={"title": "Search"}, ref_id=5)

    assert paper.type == "inproceedings"
    assert paper.db_table == "inproceedings"
    assert paper.id == 5
    assert paper.info["title"] == "Search"
    assert "booktitle" in paper.fields["required"]


def test_build_reference():
    builder = ReferenceBuilder()

    assert isinstance(builder.build_reference("book"), Book)
    assert isinstance(builder.build_reference("inproceedings"), Inproceedings)
    assert isinstance(builder.build_reference("article"), Article)
    assert isinstance(builder.build_reference("movie"), ValueError)


def test_get_types():
    assert ReferenceBuilder().get_types() == ["book", "inproceedings", "article"]

def test_set_fields():
    book = Book(ref_object={})
    book.set_fields({"title": "Clean Code", "year": 2008})

    assert book.info["title"] == "Clean Code"
    assert book.info["year"] == 2008
