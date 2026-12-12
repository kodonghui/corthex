# The voice demo the user films

One demo is better filmed by the user on their own computer: a task the presenter does by talking (in the example engagement, "make the weekly report from last week's daily reports"). Workers prepare everything; the user only films.

## Workers prepare

1. **The skill** (stage 6): its zip, regression tests (the first: 24 — 2 normal, 13 malformed mails, 7 tampered spreadsheets, 2 drafts), an independent review answered with a reflection table, and a second rehearsal after the fixes.
2. **The mail.** Virtual daily reports (25: 5 people × 5 days) sent only within the user's own mailbox with `seed_self_mail.py`, labelled; each message read back and compared with its source (25/25).
3. **The numbers to expect** on screen (25 reports, 49 items, 8 customers, 116 hours of which 89 customer support; top three customers by hours) in a table: a take whose numbers differ is not used.
4. **The filming script** with the exact sentences to say, what must be on screen and the expected time before and after editing ([../assets/demo-script.md](../assets/demo-script.md)).
5. **What to do when it sticks**: the skill is not called (say its name first); a module is missing (ask the app to install it; stop if it cannot); the draft has no attachment (attach it by hand on camera and do not call it automatic); a check fails (start a new conversation).

## The user films

- A rehearsal checklist first: the skill is on, the label search finds all mails, the log says the check passed, the spreadsheet opens, the regrouping does not read the mail again, the draft has the attachment, the sent folder did not grow.
- Mask afterwards: the account address wherever it shows, other conversation titles, the profile.
- Leftover drafts from the server's rehearsal are deleted by the user before filming; workers do not delete them.

## Not checked by the server

The app's real upload and run of the skill, whether the module is available in the app, whether the app attaches a file from the conversation to a mail draft, and how long reading 25 mails takes in the app. Say so in the report and put them on the rehearsal checklist.
