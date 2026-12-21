# Source: Wanted Montage type scale

- Repository: https://github.com/wanteddev/montage-web
- Commit: e947d985c99961e00bca32d29c522bc1f6b70960
- Taken: 2026-12-21
- License: MIT, Copyright (c) 2026 Wanted Lab, Inc. `LICENSE` is the repository's unchanged `LICENSE.md`. The Pretendard font is OFL and not included; Wanted logos and the brand package are trademarks and not included.
- File (unchanged): `packages/theme/src/theme/typography/index.ts` (19 Korean text styles: size, line height, letter spacing, weights).

## Use
Korean screens: take size, line height and tracking from this table, set in Pretendard or a font with similar metrics. Line height in rem is absolute: body1 16/24 (1.5), body1Reading 16/26 (1.625), title1 32/44 (1.375), display1 56/72 (1.29).

## Where it differs from our rules, and who wins
- caption1 (12 px) and caption2 (11 px) are below our 13 px floor for readable Korean text; ours wins (`references/ui-terms.md`).
- Negative tracking on Korean display text (display1 −3.19%) conflicts with Open Design's "CJK display tracking 0" (`../open-design/craft/typography.md`). For Korean set in Pretendard this table wins; Open Design's rule stays for Chinese and Japanese.
- The `semantic` colour roles were not taken.
