"""Convert stored references to BibTeX, treating form values as plain text."""


LATEX_ESCAPES = {
    "\\": r"\textbackslash{}",
    "{": r"\textbraceleft{}",
    "}": r"\textbraceright{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def escape_bibtex(value):
    """Escape literal text once; retain Unicode characters in UTF-8 output."""
    return "".join(LATEX_ESCAPES.get(character, character) for character in str(value))


def reference_to_bibtex(reference):
    """Format a Reference using its type, ID, field definitions and info."""
    info = reference.info or {}
    citekey = info.get("citekey")
    if not citekey:
        if reference.id is None:
            raise ValueError("A reference needs a saved ID or a citekey for export")
        citekey = f"ref{reference.id}"

    fields = []
    for field in reference.get_all_fields():
        value = info.get(field)
        if value is None or not str(value).strip():
            continue
        fields.append(f"  {field} = {{{escape_bibtex(value)}}}")

    return f"@{reference.type}{{{citekey},\n" + ",\n".join(fields) + "\n}"


def references_to_bibtex(references):
    """Combine all entries into one file; an empty collection gives an empty file."""
    entries = [reference_to_bibtex(reference) for reference in references]
    return "\n\n".join(entries) + ("\n" if entries else "")
