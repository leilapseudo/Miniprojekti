import requests

BASE_URL = "https://api.crossref.org"
REQUEST_TIMEOUT = 10  # seconds

class DoiResponseObject:  # pylint: disable=too-few-public-methods
    # pylint: disable=too-many-arguments,too-many-positional-arguments
    # Known issue: ref_type is ignored and every DOI reference is saved as a book.
    def __init__(self, ref_type="None", author="None", title="None", year="None",
                 volume="None", pages="None", month="None", note="None", doi="None"):
        # pylint: disable=unused-argument
        self.type = "book"
        self.author = author
        self.title = title
        self.year = year
        self.volume = volume
        self.pages = pages
        self.month = month
        self.note = note
        self.doi = doi
        self.publisher = "Something"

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
    try:
        metadata_json = get_metadata_json(doi)
        message = metadata_json["message"]
    except (requests.RequestException, ValueError, KeyError) as error:
        raise ValueError(f"Invalid DOI: {doi}") from error

    type_of_ref = define_type(message.get("type"))
    if type_of_ref is None:
        raise ValueError(f"Unsupported reference type: {message.get('type')}")

    date_parts = message.get("issued", {}).get("date-parts", [[]])[0]
    result = DoiResponseObject(
        ref_type=type_of_ref,
        author=" and ".join(
            f"{a.get('family', '')}, {a.get('given', '')}" for a in message.get("author", [])
        ),
        title=message.get("title", [None])[0],
        year=date_parts[0] if len(date_parts) > 0 else None,
        volume=message.get("volume"),
        pages=message.get("page"),
        month=date_parts[1] if len(date_parts) > 1 else None,
        note=None,
        doi=message.get("DOI"),
    )
    return vars(result)
