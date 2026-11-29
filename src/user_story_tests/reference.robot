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
 
    #needed to open the fields hidden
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
    Click  text=Add a reference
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
    Click  text=Add a reference
    Get Text  .reference-list  contains  Clean Code
    Click  .reference-list:has-text("Clean Code") >> input[type="radio"]
    Click  text=Delete selected
    Get Text  body  contains  NO REFERENCES HAS BEEN ADDED YET

Edit A Book
    Go To  ${HOME_URL}
    Fill Text  input[name="author"]  Robert
    Fill Text  input[name="editor"]  Prentice Hall
    Fill Text  input[name="title"]  Clean Code
    Fill Text  input[name="publisher"]  Pearson
    Fill Text  input[name="year"]  2008
    Click  text=Add a reference
    Click  .reference-list:has-text("Clean Code") >> input[type="radio"]
    #Check Checkbox    li:has-text("Clean Code") >> input[name="id"]
    Click  text=Edit selected
    Fill Text  input[name="author"]  muokattu
    Click  text=Save changes
    Get Text  .reference-list  contains  muokattu
