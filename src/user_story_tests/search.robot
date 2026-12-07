# User story #5: Viitteiden hakeminen avainsanalla
# Hyväksymiskriteerit:
# - Kun käyttäjä kirjoittaa avainsanan hakukenttään ja painaa hakupainiketta,
#   viitteiden luettelo suodattuu kyseisen avainsanan perusteella.
# - Jos avainsanaa vastaavaa viitettä ei löydy, järjestelmä ilmoittaa
#   siitä käyttäjälle.
*** Settings ***
Resource  resource.robot
Suite Setup  Open And Configure Browser
Suite Teardown  Close Browser
Test Setup  Create Search Test References

*** Test Cases ***
Search By Author Ignores Case And Supports Accents
    Search For  ÄÄKKÖNEN
    Get Element Count  .reference-list input[type="radio"]  ==  1
    Get Text  .reference-list  contains  Algorithms
    Get Attribute  input[type="search"]  value  ==  ÄÄKKÖNEN

Search By Part Of Title
    Search For  clean
    Get Element Count  .reference-list input[type="radio"]  ==  1
    Get Text  .reference-list  contains  Clean Code

Search By Year Finds Different Reference Types
    Search For  2020
    Get Element Count  .reference-list input[type="radio"]  ==  2
    Get Text  .reference-list  contains  Algorithms
    Get Text  .reference-list  contains  An article on search

No Matches Can Be Cleared
    Search For  no matching reference
    Get Element Count  text=No references match your search.  ==  1
    Get Element Count  .reference-list input[type="radio"]  ==  0
    Click  text=Clear search
    Get Element Count  .reference-list input[type="radio"]  ==  3
    Get Attribute  input[type="search"]  value  ==  ${EMPTY}

Changing Reference Form Keeps Search
    Search For  clean
    Click  button[name="choice"][value="inproceedings"]
    Get Attribute  .reference-form input[name="type"]  value  ==  inproceedings
    Get Attribute  input[type="search"]  value  ==  clean
    Get Element Count  .reference-list input[type="radio"]  ==  1
    Get Text  .reference-list  contains  Clean Code

Search Word Does Not Change Reference Form
    Search For  article
    Get Attribute  .reference-form input[name="type"]  value  ==  book
    Get Element Count  .reference-list input[type="radio"]  ==  1
    Get Text  .reference-list  contains  An article on search

Filtered Reference Can Be Edited And Deleted
    Search For  Algorithms
    Check Checkbox  input[type="radio"][name="id"]
    Click  text=Edit selected
    Fill Text  input[name="title"]  Updated algorithms
    Click  text=Save changes
    Search For  Updated algorithms
    Get Element Count  .reference-list input[type="radio"]  ==  1
    Check Checkbox  input[type="radio"][name="id"]
    Handle Future Dialogs  action=accept
    Click  text=Delete selected
    Search For  Updated algorithms
    Get Element Count  .reference-list input[type="radio"]  ==  0
    Click  text=Clear search
    Get Element Count  .reference-list input[type="radio"]  ==  2
    Get Text  .reference-list  contains  Clean Code
    Get Text  .reference-list  contains  An article on search

*** Keywords ***
Search For
    [Arguments]  ${query}
    Fill Text  input[type="search"]  ${query}
    Click  button:text-is("Search")

Create Search Test References
    Reset References
    Go To  ${HOME_URL}
    Fill Text  input[name="author"]  Robert Martin
    Fill Text  input[name="editor"]  Editor
    Fill Text  input[name="title"]  Clean Code
    Fill Text  input[name="publisher"]  Publisher
    Fill Text  input[name="year"]  2008
    Submit Manual Reference
    Click  button[name="choice"][value="article"]
    Fill Text  input[name="author"]  Ääkkönen, Maija
    Fill Text  input[name="title"]  Algorithms
    Fill Text  input[name="journal"]  Journal
    Fill Text  input[name="year"]  2020
    Submit Manual Reference
    Click  button[name="choice"][value="inproceedings"]
    Fill Text  input[name="author"]  Leena Test
    Fill Text  input[name="title"]  An article on search
    Fill Text  input[name="booktitle"]  Proceedings
    Fill Text  input[name="year"]  2020
    Submit Manual Reference
