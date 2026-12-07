import re
import requests

BASE_URL = "https://api.crossref.org"
REQUEST_TIMEOUT = 10  # seconds

TYPE_SPECIFIC_FIELDS = {"article": "journal", "inproceedings": "booktitle", "book": "publisher"}

def get_metadata_json(doi):
    response = requests.get(BASE_URL + f"/works/{doi}", timeout=REQUEST_TIMEOUT)
    return response.json()

def define_type(crossref_type: str):
    if crossref_type == "journal-article":
        return "article"
    if crossref_type == "proceedings-article":
        return "inproceedings"
    if crossref_type in ("book", "monograph", "edited-book"):
        return "book"
    return None     # unsupported type

def get_doi_reference_dict(doi) -> dict:
    doi = doi.strip()

    if not re.match(r"^10\.\d{4,9}/\S+$", doi):
        raise ValueError(f"Invalid DOI: {doi}")

    try:
        message = get_metadata_json(doi)["message"]
    except (requests.RequestException, ValueError, KeyError) as error:
        raise ValueError(f"Invalid DOI: {doi}") from error

    ref_type = define_type(message.get("type"))
    if ref_type is None:
        raise ValueError(f"Unsupported reference type: {message.get('type')}")

    date_parts = (message.get("issued", {}).get("date-parts") or [[]])[0]
    container_title = (message.get("container-title") or [None])[0]

    fields = {
        "type": ref_type,
        "author": " and ".join(
            f"{a.get('family', '')}, {a.get('given', '')}" for a in message.get("author", [])
        ),
        "title": (message.get("title") or [None])[0],
        "year": date_parts[0] if len(date_parts) > 0 else None,
        "month": date_parts[1] if len(date_parts) > 1 else None,
        "volume": message.get("volume"),
        "pages": message.get("page"),
        "doi": message.get("DOI"),
    }

    if ref_type == "book":
        fields["publisher"] = message.get("publisher")
    else:
        fields[TYPE_SPECIFIC_FIELDS[ref_type]] = container_title

    required = ["author", "title", "year", TYPE_SPECIFIC_FIELDS[ref_type]]
    missing = [name for name in required if not fields.get(name)]
    if missing:
        raise ValueError(f"DOI metadata is missing: {', '.join(missing)}")
    return fields
