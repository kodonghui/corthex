---
name: corthex-ax-delivery
description: Stage 9 of a CORTHEX AX engagement. Use when delivering the results to the client - listing what was promised against what exists, building the deliverables archive, uploading it and checking the uploaded copy byte for byte, tidying the user's drive, drafting the delivery mail as a reply in the client's thread for the user to send - and when writing the engagement's retrospective.
license: Apache-2.0
metadata:
  author: kodonghui
  version: "0.2.1"
---

# AX delivery and retrospective

Stage 9 of `corthex-ax`. Delivery hands over exactly what this stage promised, in a form the client can open, and leaves the user's records tidy. The user sends the mail.

## Steps

1. **List what was promised** from the quote, the replies and the meeting, against the files that exist ([references/deliverables.md](references/deliverables.md), [assets/delivery-checklist.md](assets/delivery-checklist.md)). Report the list to the user before uploading anything.
2. **Build the archive** with [scripts/build_delivery_zip.py](scripts/build_delivery_zip.py) from a deliverables list: numbered folders in a fixed order, every promised item present, a SHA-256 manifest inside, the zip read back and compared.
3. **Upload** to the folder the user and client already share. Never move or rename the shared folder itself. A connector that cannot carry a large file gets the archive in parts.
4. **Check the upload**: download what was uploaded and compare it with the local files using [scripts/verify_upload.py](scripts/verify_upload.py). Report "matches" only for what was compared.
5. **Tidy the user's drive** ([references/drive-layout.md](references/drive-layout.md)): the engagement's numbered folder, a dated subfolder, material in a fixed order. Move, never delete.
6. **Draft the delivery mail** as a reply in the client's original thread ([assets/delivery-mail.md](assets/delivery-mail.md)): what is attached, where their feedback went, what they decide. This stage only: no contract terms, warranties or next-stage conditions. Leave the folder name and link blank until the upload is checked. Run `ax_lint.py delivery-mail` from `corthex-ax`.
7. **The user sends.** The draft stays in the drafts folder.
8. **Write the retrospective** ([references/retrospective.md](references/retrospective.md), [assets/retrospective.md](assets/retrospective.md)) as one row per phase in the records place, updated rather than duplicated, and add new lessons to `corthex-ax`'s lessons table.

```bash
python3 '<skill>/scripts/build_delivery_zip.py' deliverables.json --out delivery/ --name '{YYMMDD}_{client}_AX_1단계'
python3 '<skill>/scripts/verify_upload.py' delivery/MANIFEST.sha256 downloaded/
```

## Example

[examples/retrospective-example.md](examples/retrospective-example.md): the example engagement's retrospective, shortened and anonymized.

## Hand-off

- From stages 6 to 8: packages, deck, PowerPoint copy, videos, narration, designs, the question list.
- To `corthex-record`: the retrospective and the decisions with the user's words.
