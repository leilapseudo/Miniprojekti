# Viitteen lisääminen DOI:n avulla (Crossref API).
# HUOM: nämä testit tekevät oikeita verkkopyyntöjä api.crossref.org:iin,
# joten ne vaativat internet-yhteyden.
*** Settings ***
Resource  resource.robot
Suite Setup  Open And Configure Browser
Suite Teardown  Close Browser
Test Setup  Reset References

*** Variables ***
${DOI}        10.1038/nature14539
${DOI_TITLE}  Deep learning

*** Test Cases ***
DOI And Manual Forms Are Both Shown
    Go To  ${HOME_URL}
    Get Element Count  form[action="/references_doi"]  ==  1
    Get Element Count  form[action="/references_manual"]  ==  1

Add A Reference With DOI
    Go To  ${HOME_URL}
    Submit DOI Reference  ${DOI}
    Get Text  .reference-list  contains  ${DOI_TITLE}

Added DOI Reference Can Be Deleted
    Go To  ${HOME_URL}
    Submit DOI Reference  ${DOI}
    Click  .reference-list:has-text("${DOI_TITLE}") >> input[type="radio"]
    Click  text=Delete selected
    Get Text  body  contains  NO REFERENCES HAS BEEN ADDED YET

Submitting DOI Form Does Not Use Manual Fields
    Go To  ${HOME_URL}
    Fill Text  input[name="title"]  Manual Only Title
    Submit DOI Reference  ${DOI}
    Get Text  .reference-list  contains  ${DOI_TITLE}
    Get Text  .reference-list  not contains  Manual Only Title
