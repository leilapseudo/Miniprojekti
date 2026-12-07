*** Settings ***
Library  Browser

*** Variables ***
${SERVER}     localhost:5001
${DELAY}      500ms
${HOME_URL}   http://${SERVER}
${RESET_URL}  http://${SERVER}/reset_db
${BROWSER}    chromium
${HEADLESS}   false

*** Keywords ***
Open And Configure Browser
    IF  $HEADLESS == 'true'
        New Browser  browser=${BROWSER}  headless=True
    ELSE
        New Browser  browser=${BROWSER}  headless=False  slowMo=${DELAY}
    END
    New Context
    New Page  about:blank

Reset References
    Go To  ${RESET_URL}

Submit Manual Reference
    Click  form[action="/references_manual"] >> button:has-text("Add a reference")

Submit DOI Reference
    [Arguments]  ${doi}
    Fill Text  input[name="doi_url"]  ${doi}
    Click With Options  form[action="/references_doi"] >> button:has-text("Add a reference")  noWaitAfter=True

Delete Selected Reference
    Handle Future Dialogs  action=accept
    Click  text=Delete selected
