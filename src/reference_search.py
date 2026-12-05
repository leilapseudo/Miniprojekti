def filter_references(references, keyword):
    """Find literal, case-insensitive matches in author, title or year."""
    keyword = keyword.strip().casefold()
    if not keyword:
        return references

    matches = []
    for reference in references:
        info = reference.info or {}
        values = [info.get(field) for field in ("author", "title", "year")]
        if any(
            keyword in str(value).casefold()
            for value in values
            if value is not None
        ):
            matches.append(reference)

    return matches


def filter_references_by_tag(references, tag):
    """Select an exact tag name; an empty selection keeps all references."""
    if not tag:
        return references

    return [reference for reference in references if tag in reference.tags]
