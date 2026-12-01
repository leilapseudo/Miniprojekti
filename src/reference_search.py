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
