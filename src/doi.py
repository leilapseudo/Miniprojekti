from flask import flash
import requests
from pprint import pprint
BASE_URL =  "https://api.crossref.org"

class doi_response_object():
    def __init__(self, type="None", author="None", title="None", year="None", volume="None",
                 pages="None", month="None", note="None", doi="None"):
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

def test_call_crossref():
    request = requests.get(BASE_URL + "/works/https://doi.org/10.1038/s41586-026-11355-0")
    #print(pprint(request.text))

def get_metadata_json(doi):
    request = requests.get(BASE_URL + f"/works/{doi}")
    return request.json()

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

        date_parts = message.get("issued", {}).get("date-parts", [[]])[0]

        result = doi_response_object(
            type=define_type(message.get("type")),
            author=" and ".join(
                f"{a.get('family', '')}, {a.get('given', '')}" for a in message.get("author", [])
            ),
            title=message.get("title", [None])[0],
            year=date_parts[0] if len(date_parts) > 0 else None,
            volume=message.get("volume"),
            pages=message.get("page"),
            month=date_parts[1] if len(date_parts) > 1 else None,
            note=None,
            doi=message.get("DOI"),)
        dictionary = vars(result)
        return dictionary
    except:
        return None
    

def get_dict_of_reference(doi):
    pass

if __name__ == "__main__":
    test_call_crossref()