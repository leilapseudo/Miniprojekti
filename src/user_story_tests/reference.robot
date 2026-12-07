# User story #6: Artikkeliviitteen lisääminen
# Hyväksymiskriteerit:
# - Käyttäjä voi avata artikkeliviitteen lisäyslomakkeen.
# - Käyttäjä voi syöttää tekijän, otsikon, lehden nimen ja julkaisuvuoden.
# - Kun käyttäjä lähettää kelvolliset tiedot, viite tallentuu tietokantaan.
#
# User story #7: Konferenssijulkaisuviitteen lisääminen
# Hyväksymiskriteerit:
# - Käyttäjä voi avata konferenssijulkaisuviitteen lisäyslomakkeen.
# - Käyttäjä voi syöttää tekijän, otsikon, konferenssijulkaisun nimen
#   ja julkaisuvuoden.
# - Kun käyttäjä lähettää kelvolliset tiedot, viite tallentuu tietokantaan.
*** Settings ***
Resource  resource.robot
Suite Setup  Open And Configure Browser
Suite Teardown  Close Browser
Test Setup  Reset References

*** Test Cases ***
Front Page Opens
    Go To  ${HOME_URL}
    Get Title  ==  Miniprojekti app

Add A Book
    Go To  ${HOME_URL}
    Fill Text  input[name="author"]  Robert
    Fill Text  input[name="editor"]  Prentice Hall
    Fill Text  input[name="title"]  Clean Code
    Fill Text  input[name="publisher"]  Pearson
    Fill Text  input[name="year"]  2008

    # Open optional fields
    Click  summary:has-text("Optional fields")
    Fill Text  input[name="volume"]  1
    Fill Text  input[name="number"]  1
    Fill Text  input[name="pages"]  464
    Fill Text  input[name="month"]  August
    Fill Text  input[name="note"]  Classic

    # Open non-standard fields
    Click  summary:has-text("Non-standard fields")
    Fill Text  input[name="doi"]  10.1000/clean
    Fill Text  input[name="issn"]  1234-5678
    Fill Text  input[name="isbn"]  978-0132350884

    Submit Manual Reference
    Get Text  .reference-list  contains  Clean Code

Delete A Book
    Go To  ${HOME_URL}
    Fill Text  input[name="author"]  Robert
    Fill Text  input[name="editor"]  Prentice Hall
    Fill Text  input[name="title"]  Clean Code
    Fill Text  input[name="publisher"]  Pearson
    Fill Text  input[name="year"]  2008
    Click  summary:has-text("Optional fields")
    Fill Text  input[name="volume"]  1
    Fill Text  input[name="number"]  1
    Fill Text  input[name="pages"]  464
    Fill Text  input[name="month"]  August
    Fill Text  input[name="note"]  Classic
    Click  summary:has-text("Non-standard fields")
    Fill Text  input[name="doi"]  10.1000/clean
    Fill Text  input[name="issn"]  1234-5678
    Fill Text  input[name="isbn"]  978-0132350884
    Submit Manual Reference
    Get Text  .reference-list  contains  Clean Code
    Click  .reference-list:has-text("Clean Code") >> input[type="radio"]
    Handle Future Dialogs  action=accept
    Click  text=Delete selected
    Get Text  body  contains  NO REFERENCES HAS BEEN ADDED YET

Edit A Book
    Go To  ${HOME_URL}
    Fill Text  input[name="author"]  Robert
    Fill Text  input[name="editor"]  Prentice Hall
    Fill Text  input[name="title"]  Clean Code
    Fill Text  input[name="publisher"]  Pearson
    Fill Text  input[name="year"]  2008
    Submit Manual Reference
    Click  .reference-list:has-text("Clean Code") >> input[type="radio"]
    Click  text=Edit selected
    Fill Text  input[name="author"]  muokattu
    Click  text=Save changes
    Get Text  .reference-list  contains  muokattu

Add An Article
    Go To  ${HOME_URL}
    Click  button[name="choice"][value="article"]
    Fill Text  input[name="author"]  Maija Malli
    Fill Text  input[name="title"]  Test Article
    Fill Text  input[name="journal"]  Test Journal
    Fill Text  input[name="year"]  2022
    Submit Manual Reference
    Get Text  .reference-list  contains  Test Article


Add A Conference Paper
    Go To  ${HOME_URL}
    Click  button[name="choice"][value="inproceedings"]
    Fill Text  input[name="author"]  Matti Malli
    Fill Text  input[name="title"]  Test Conference Paper
    Fill Text  input[name="booktitle"]  Test Conference Proceedings
    Fill Text  input[name="year"]  2023
    Submit Manual Reference
    Get Text  .reference-list  contains  Test Conference Paper


Edit An Article
    Go To  ${HOME_URL}
    Click  button[name="choice"][value="article"]
    Fill Text  input[name="author"]  Maija Malli
    Fill Text  input[name="title"]  Test Article
    Fill Text  input[name="journal"]  Test Journal
    Fill Text  input[name="year"]  2022
    Submit Manual Reference
    Click  .reference-list:has-text("Test Article") >> input[type="radio"]
    Click  text=Edit selected
    Fill Text  input[name="title"]  Updated Test Article
    Click  text=Save changes
    Get Text  .reference-list  contains  Updated Test Article

Delete An Article
    Go To  ${HOME_URL}
    Click  button[name="choice"][value="article"]
    Fill Text  input[name="author"]  Maija Malli
    Fill Text  input[name="title"]  Test Article
    Fill Text  input[name="journal"]  Test Journal
    Fill Text  input[name="year"]  2022
    Submit Manual Reference
    Click  .reference-list:has-text("Test Article") >> input[type="radio"]
    Handle Future Dialogs  action=accept
    Click  text=Delete selected
    Get Text  body  contains  NO REFERENCES HAS BEEN ADDED YET

Edit A Conference Paper
    Go To  ${HOME_URL}
    Click  button[name="choice"][value="inproceedings"]
    Fill Text  input[name="author"]  Matti Malli
    Fill Text  input[name="title"]  Test Conference Paper
    Fill Text  input[name="booktitle"]  Test Conference Proceedings
    Fill Text  input[name="year"]  2023
    Submit Manual Reference
    Click  .reference-list:has-text("Test Conference Paper") >> input[type="radio"]
    Click  text=Edit selected
    Fill Text  input[name="title"]  Updated Conference Paper
    Click  text=Save changes
    Get Text  .reference-list  contains  Updated Conference Paper

Delete A Conference Paper
    Go To  ${HOME_URL}
    Click  button[name="choice"][value="inproceedings"]
    Fill Text  input[name="author"]  Matti Malli
    Fill Text  input[name="title"]  Test Conference Paper
    Fill Text  input[name="booktitle"]  Test Conference Proceedings
    Fill Text  input[name="year"]  2023
    Submit Manual Reference
    Click  .reference-list:has-text("Test Conference Paper") >> input[type="radio"]
    Handle Future Dialogs  action=accept
    Click  text=Delete selected
    Get Text  body  contains  NO REFERENCES HAS BEEN ADDED YET
