# User story #89: Tagien lisääminen viitteisiin
# https://github.com/leilapseudo/Miniprojekti/issues/89
#
# Hyväksymiskriteerit:
# - Käyttäjä voi lisätä viitteelle yhden tai useita tageja
#   erottamalla ne pilkuilla.
# - Tallennetut tagit näkyvät viitteen yhteydessä.
# - Käyttäjä voi muokata ja poistaa viitteen tageja
#   muokkauslomakkeella.
# - Viitteen voi tallentaa myös ilman tageja.
#
# Lisäystä, tageja ja lomakkeen toimintaa koskevia lisätestejä.
# Invalid DOI -testi toimii sekä verkkoyhteyden kanssa että ilman sitä:
# virheellinen DOI antaa aina virheilmoituksen.
*** Settings ***
Resource  resource.robot
Suite Setup  Open And Configure Browser
Suite Teardown  Close Browser
Test Setup  Reset References

*** Variables ***
${MANUAL_FORM}  form[action="/references_manual"]

*** Test Cases ***
Added Reference Shows A Success Message
    Add Book  Success Book
    Get Text  .flash-success  contains  Successfully added a reference of type book

Added Reference Shows Its Tags
    Add Book  Tagged Book  python, testing
    Get Text  .reference-list  contains  Tags:
    Get Text  .reference-list  contains  python, testing

Reference Without Tags Shows No Tags
    Add Book  Plain Book
    Get Text  .reference-list  contains  Plain Book
    Get Text  .reference-list  not contains  Tags:

Tags Can Be Edited
    Add Book  Editable Book  first-tag
    Click  input[type="radio"]
    Click  text=Edit selected
    Get Property  input[name="tags"]  value  ==  first-tag
    Fill Text  input[name="tags"]  second-tag, third-tag
    Click  text=Save changes
    Get Text  .reference-list  contains  second-tag, third-tag
    Get Text  .reference-list  not contains  first-tag

Tags Can Be Removed
    Add Book  Untagged Later  removable-tag
    Click  input[type="radio"]
    Click  text=Edit selected
    Fill Text  input[name="tags"]  ${EMPTY}
    Click  text=Save changes
    Get Text  .reference-list  contains  Untagged Later
    Get Text  .reference-list  not contains  Tags:

Several References Of Different Types Are Listed Together
    Add Book  First Book
    Add Article  An Article
    Add Conference Paper  A Paper
    Get Element Count  .reference-list input[type="radio"]  ==  3
    Get Text  .reference-list  contains  First Book
    Get Text  .reference-list  contains  An Article
    Get Text  .reference-list  contains  A Paper

Deleting One Reference Keeps The Others
    Add Book  Keeper Book
    Add Book  Removed Book
    Click  input[type="radio"][value="2"]
    Delete Selected Reference
    Get Text  .reference-list  contains  Keeper Book
    Get Text  .reference-list  not contains  Removed Book
    Get Element Count  .reference-list input[type="radio"]  ==  1

Switching The Form Type Changes The Fields
    Go To  ${HOME_URL}
    Get Element Count  ${MANUAL_FORM} input[name="publisher"]  ==  1
    Click  button[name="choice"][value="article"]
    Get Element Count  ${MANUAL_FORM} input[name="journal"]  ==  1
    Get Element Count  ${MANUAL_FORM} input[name="publisher"]  ==  0
    Click  button[name="choice"][value="inproceedings"]
    Get Element Count  ${MANUAL_FORM} input[name="booktitle"]  ==  1
    Get Element Count  ${MANUAL_FORM} input[name="journal"]  ==  0
    Get Attribute  ${MANUAL_FORM} input[name="type"]  value  ==  inproceedings

Mandatory Fields Are Required In Every Form
    Go To  ${HOME_URL}
    Get Element Count  ${MANUAL_FORM} input[required]  ==  5
    Click  button[name="choice"][value="article"]
    Get Element Count  ${MANUAL_FORM} input[required]  ==  4
    Click  button[name="choice"][value="inproceedings"]
    Get Element Count  ${MANUAL_FORM} input[required]  ==  4

Incomplete Form Does Not Add A Reference
    Go To  ${HOME_URL}
    Fill Text  input[name="author"]  Only An Author
    Submit Manual Reference
    Go To  ${HOME_URL}
    Get Element Count  .reference-list input[type="radio"]  ==  0

DOI Field Is Required
    Go To  ${HOME_URL}
    Get Element Count  form[action="/references_doi"] input[required]  ==  1

Invalid DOI Shows An Error And Adds Nothing
    Go To  ${HOME_URL}
    Submit DOI Reference  asdasda
    Get Text  .flash-error  contains  Invalid DOI: asdasda
    Get Element Count  .reference-list input[type="radio"]  ==  0

*** Keywords ***
Fill In Book
    [Arguments]  ${title}  ${tags}=${EMPTY}
    Fill Text  input[name="author"]  Test Author
    Fill Text  input[name="editor"]  Test Editor
    Fill Text  input[name="title"]  ${title}
    Fill Text  input[name="publisher"]  Test Publisher
    Fill Text  input[name="year"]  2024
    Fill Text  input[name="tags"]  ${tags}

Add Book
    [Arguments]  ${title}  ${tags}=${EMPTY}
    Go To  ${HOME_URL}
    Fill In Book  ${title}  ${tags}
    Submit Manual Reference

Add Article
    [Arguments]  ${title}
    Go To  ${HOME_URL}
    Click  button[name="choice"][value="article"]
    Fill Text  input[name="author"]  Test Author
    Fill Text  input[name="title"]  ${title}
    Fill Text  input[name="journal"]  Test Journal
    Fill Text  input[name="year"]  2024
    Submit Manual Reference

Add Conference Paper
    [Arguments]  ${title}
    Go To  ${HOME_URL}
    Click  button[name="choice"][value="inproceedings"]
    Fill Text  input[name="author"]  Test Author
    Fill Text  input[name="title"]  ${title}
    Fill Text  input[name="booktitle"]  Test Proceedings
    Fill Text  input[name="year"]  2024
    Submit Manual Reference
