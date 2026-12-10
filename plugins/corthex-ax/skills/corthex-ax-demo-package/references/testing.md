# Testing and rehearsing demo skills

## 1. Script tests on the build machine

- A `tests/run_tests.py` runs every flow on the virtual data into a new output folder, then checks the outputs against `EXPECTED_RESULTS.md`.
- Normal paths: one per chat request (the example engagement had 6).
- Exceptions and regressions, one each: source total mismatch, a detail value that disagrees, a negative margin, a rerun into an existing folder, an expired quote, a contract not reported, a sales price in the purchase order, item ID, quantity and VAT mismatches, blanks to ask, duplicated, missing and wrong-model photos and serials (16 in the example engagement).
- Mail drafts: the JSON, the MIME and the attachment bytes agree (SHA-256); the package contains no send code.
- Render every produced document (LibreOffice to PDF) and look at every page: 13 pages in the example engagement.
- Run the `corthex` term check on all Korean text.

## 2. The evidence folder

Keep the real output of a passing run as `evidence/reference-results/` and the log as `evidence/server-tests.log`, with the Python and module versions. These are for the recorder to compare against, not inputs: they never go into the app.

## 3. Rehearsal in the app

On the recording machine, before filming:

| Check | Passes when | Otherwise |
| --- | --- | --- |
| Skills | each skill on and its code run visible | check the upload format and admin settings |
| Mail attachment | the attachment's bytes open in the code environment | a person attaches the file; say so in the narration |
| Drive read and save | templates and inputs download; outputs save in the right folder in their original type | a person downloads and uploads, recorded |
| Draft with attachment | the draft tool takes the file and the draft opens with it | a person attaches the verified file; a link-only draft does not count |
| Sending | send, reply and forward tools blocked; the sent folder unchanged before and after | switch the mail connector off; drafts by hand |
| Cost folder | the engineer's account is refused the cost folder | stop the permissions part of the demo |
| Photos | the app opens all images | a person attaches them; never show the test observations |

Settings used in the example engagement (as the app showed them in September 2025; check the current menus): code execution and file creation on; each zip uploaded under Customize → Skills; connectors in manual approval, with only search, read attachment and create draft allowed.
