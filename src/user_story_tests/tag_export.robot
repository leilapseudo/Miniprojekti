# User story #87: BibTeX-tiedoston generoiminen tagilla rajatuista viitteistä
# https://github.com/leilapseudo/Miniprojekti/issues/87
#
# Hyväksymiskriteerit:
# - Käyttäjä voi valita tagin ja käynnistää BibTeX-tiedoston lataamisen.
# - Tiedosto sisältää kaikki valittuun tagiin kuuluvat viitteet
#   BibTeX-muodossa.
# - Ilman tagirajausta tiedosto sisältää kaikki tallennetut viitteet.
*** Settings ***
Resource  resource.robot
Library  OperatingSystem
Suite Setup  Open And Configure Browser
Suite Teardown  Close Browser
Test Setup  Create Tag Export Test References

*** Test Cases ***
Selected Tag Exports All Matching Reference Types
    Select Options By  select[name="tag"]  value  python
    ${bibtex}=  Download BibTeX Contents
    Should Contain  ${bibtex}  Tagged Book
    Should Contain  ${bibtex}  Tagged Article
    Should Contain  ${bibtex}  Tagged Conference
    Should Not Contain  ${bibtex}  Other Book
    Should Not Contain  ${bibtex}  Untagged Article

All References Includes Other Tags And Untagged References
    ${bibtex}=  Download BibTeX Contents
    Should Contain  ${bibtex}  Tagged Book
    Should Contain  ${bibtex}  Tagged Article
    Should Contain  ${bibtex}  Tagged Conference
    Should Contain  ${bibtex}  Other Book
    Should Contain  ${bibtex}  Untagged Article

Tag Names Are Matched Exactly
    Select Options By  select[name="tag"]  value  python-testing
    ${bibtex}=  Download BibTeX Contents
    Should Contain  ${bibtex}  Other Book
    Should Not Contain  ${bibtex}  Tagged Book
    Should Not Contain  ${bibtex}  Tagged Article
    Should Not Contain  ${bibtex}  Tagged Conference
    Should Not Contain  ${bibtex}  Untagged Article

Unicode Tag Can Be Exported
    Select Options By  select[name="tag"]  value  Ääkkönen
    ${bibtex}=  Download BibTeX Contents
    Should Contain  ${bibtex}  Tagged Book
    Should Not Contain  ${bibtex}  Tagged Article
    Should Not Contain  ${bibtex}  Tagged Conference

Plus Signs In Tag Are Encoded Correctly
    Select Options By  select[name="tag"]  value  C++
    ${bibtex}=  Download BibTeX Contents
    Should Contain  ${bibtex}  Tagged Book
    Should Not Contain  ${bibtex}  Tagged Article
    Should Not Contain  ${bibtex}  Tagged Conference

Text Search Does Not Restrict Tag Export
    Fill Text  input[type="search"]  Other Book
    Click  button:text-is("Search")
    Get Element Count  .reference-list input[type="radio"]  ==  1
    Get Element Count  select[name="tag"] option[value="python"]  ==  1
    Select Options By  select[name="tag"]  value  python
    ${bibtex}=  Download BibTeX Contents
    Should Contain  ${bibtex}  Tagged Book
    Should Contain  ${bibtex}  Tagged Article
    Should Contain  ${bibtex}  Tagged Conference
    Should Not Contain  ${bibtex}  Other Book

*** Keywords ***
Download BibTeX Contents
    ${promise}=  Promise To Wait For Download  download_timeout=10s
    Click  button:text-is("Download BibTeX file")
    ${download}=  Wait For  ${promise}
    Should Be Equal  ${download}[suggestedFilename]  references.bib
    ${contents}=  Get File  ${download}[saveAs]  encoding=UTF-8
    RETURN  ${contents}

Create Tag Export Test References
    Reset References
    Add Tag Export Book  Tagged Book  python, research, C++, Ääkkönen
    Add Tag Export Article  Tagged Article  python
    Go To  ${HOME_URL}
    Click  button[name="choice"][value="inproceedings"]
    Fill Text  input[name="author"]  Conference Author
    Fill Text  input[name="title"]  Tagged Conference
    Fill Text  input[name="booktitle"]  Proceedings
    Fill Text  input[name="year"]  2024
    Fill Text  input[name="tags"]  python, conferences
    Submit Manual Reference
    Add Tag Export Book  Other Book  python-testing
    Add Tag Export Article  Untagged Article  ${EMPTY}

Add Tag Export Book
    [Arguments]  ${title}  ${tags}
    Go To  ${HOME_URL}
    Fill Text  input[name="author"]  Book Author
    Fill Text  input[name="editor"]  Editor
    Fill Text  input[name="title"]  ${title}
    Fill Text  input[name="publisher"]  Publisher
    Fill Text  input[name="year"]  2026
    Fill Text  input[name="tags"]  ${tags}
    Submit Manual Reference

Add Tag Export Article
    [Arguments]  ${title}  ${tags}
    Go To  ${HOME_URL}
    Click  button[name="choice"][value="article"]
    Fill Text  input[name="author"]  Article Author
    Fill Text  input[name="title"]  ${title}
    Fill Text  input[name="journal"]  Journal
    Fill Text  input[name="year"]  2025
    Fill Text  input[name="tags"]  ${tags}
    Submit Manual Reference
