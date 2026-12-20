# Parts

Starting code for the parts that most work screens repeat: plain HTML and CSS, no framework, no script, no outside request. Written for this skill and under its licence; it contains no third-party code.

| File | Holds |
| --- | --- |
| [tokens.css](tokens.css) | The roles that the parts use, with placeholder values |
| [parts.css](parts.css) | The parts. Every colour, size, gap, corner and time is a token |
| [parts.html](parts.html) | Every part in every state, on one page. Open it and look before choosing |

| Part | Class | States drawn |
| --- | --- | --- |
| Lead: the answer, its reason, the next step | `lead` | Answer, no answer, loading |
| Comparison row: one item, its value, its facts | `item` in `items` | Current, near, stopped, old, expired, never read, not applicable, loading |
| Meter: one share on a common scale | `meter` | With a value; with none it is left out |
| State mark: a shape and a word | `mark` | One shape for each state |
| Facts: "name – value" lines | `facts` | One column, two columns |
| Sheet: a table that becomes "name – value" lines on a phone | `sheet` | Rows with and without values |
| Notice: what happened and one way on | `notice` | Old values, everything failed |
| Empty: nothing to show yet | `empty` | First use |
| Button | `button` | Primary, quiet, hover, pressed, focus, disabled, loading |
| Skeleton | `bone` | Still; a slow change of opacity where motion is allowed |

## Using a part

1. Read its specification in your `DESIGN.md` first. The part serves the specification, so remove the pieces it does not name.
2. Replace every value in `tokens.css`, and rename the tokens to the names in `DESIGN.md`. The values there are plain on purpose.
3. Rename the classes to the product's words, and delete the parts and states you do not use.
4. Give the leading part its device. Nothing here has one.
5. Put your longest and your missing values in, and look at 1440 and 390.

In these parts a missing value has no meter and no number, and the words stand where the number would be. Keep that when you change them.

For a part that is not here, see section 1 of [components.md](../../references/components.md).
