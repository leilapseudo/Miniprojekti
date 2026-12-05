from io import BytesIO
from flask import render_template, request, jsonify, redirect, abort, send_file
from bibtex import references_to_bibtex
from entities.reference import ReferenceBuilder
from db_helper import reset_db
from config import app, test_env
from repositories import reference_repository
from reference_search import filter_references, filter_references_by_tag


@app.route("/", methods=['GET', "POST"])
def index():
    builder = ReferenceBuilder()
    form_type = request.args.get("choice", "book")
    if form_type not in builder.get_types():
        form_type = "book"

    query = request.args.get("q", "").strip()
    references = reference_repository.get_references()
    available_tags = sorted({tag for reference in references for tag in reference.tags})
    visible_refs = filter_references(references, query)

    return render_template(
        "index.html",
        reference=builder.build_reference(form_type),
        refs=visible_refs,
        query=query,
        available_tags=available_tags,
    )

@app.route("/references/bibtex", methods=["GET"])
def download_bibtex():
    selected_tag = request.args.get("tag", "").strip()
    references = reference_repository.get_references()
    references = filter_references_by_tag(references, selected_tag)
    if selected_tag and not references:
        abort(404, description="No references found for the selected tag.")

    bibtex_text = references_to_bibtex(references)
    return send_file(
        BytesIO(bibtex_text.encode("utf-8")),
        mimetype="application/x-bibtex",
        as_attachment=True,
        download_name="references.bib",
    )


@app.route("/references", methods=["POST"])
def new_reference():
    reference_repository.add_reference(request.form)
    return redirect("/")

@app.route("/references/<int:book_id>", methods=["GET", "POST"])
def update_reference(book_id):
    if request.method == "GET":
        print(request.args.to_dict())
        reference = reference_repository.get_reference(book_id)
        print("RE", reference)
        if reference is None:
            abort(404)
        return render_template("edit_reference.html", reference=reference, id=book_id)

    data = request.form.to_dict()
    reference_repository.update_book(book_id, data)
    return redirect("/")

@app.route("/edit")
def edit_redirect():
    book_id = request.args.get("id")
    if book_id is None:
        return redirect("/")
    return redirect(f"/references/{book_id}")

@app.route("/delete", methods=["POST"])
def delete_reference():
    book_id = request.form.get("id", type=int)
    if book_id is None:
        return redirect("/")
    reference_repository.delete_book(book_id)
    return redirect("/")

# testausta varten oleva reitti
if test_env:
    @app.route("/reset_db")
    def reset_database():
        reset_db()
        return jsonify({ 'message': "db reset" })

if test_env:
    @app.route("/visualize_db")
    def visualize_db():
        pass
