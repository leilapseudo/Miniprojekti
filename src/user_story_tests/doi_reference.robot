# User story #88: Viitteen lisääminen DOI-tunnisteen perusteella
# https://github.com/leilapseudo/Miniprojekti/issues/88
#
# Hyväksymiskriteerit:
# - Käyttäjä voi lisätä viitteen syöttämällä pelkän DOI-tunnisteen.
# - Sovellus hakee viitteen tiedot automaattisesti ja näyttää
#   tallennetun viitteen listassa.
# - Puuttuva tai virheellinen DOI estää viitteen lisäämisen
#   ja aiheuttaa käyttäjälle virheilmoituksen.
#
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
    Delete Selected Reference
    Get Text  body  contains  NO REFERENCES HAS BEEN ADDED YET

Submitting DOI Form Does Not Use Manual Fields
    Go To  ${HOME_URL}
    Fill Text  input[name="title"]  Manual Only Title
    Submit DOI Reference  ${DOI}
    Get Text  .reference-list  contains  ${DOI_TITLE}
    Get Text  .reference-list  not contains  Manual Only Title

Added DOI Reference Can Be Edited
    Go To  ${HOME_URL}
    Submit DOI Reference  ${DOI}
    Click  .reference-list:has-text("${DOI_TITLE}") >> input[type="radio"]
    Click  text=Edit selected
    Get Property  input[name="journal"]  value  ==  Nature
    Fill Text  input[name="title"]  Updated DOI Title
    Click  text=Save changes
    Get Text  .reference-list  contains  Updated DOI Title
    Get Text  .reference-list  not contains  ${DOI_TITLE}
