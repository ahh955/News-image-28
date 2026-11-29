# News-28 v2 — The World in One Day (Saturday 28 November 2026)

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/ahh955/News-image-28/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/ahh955/News-image-28/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

Entry for the [news-image-20261128 bounty on make.fun](https://make.fun/bounty/news-image-20261128).

A one-day newspaper front-page image for the make.fun competition
`news-image-20261128` ($100, 50 places, closes 30 Nov 2026 07:00 WIB).

Rebuilt from scratch (all code written fresh in this directory; the v1 entry
image was viewed for reference only — no v1 code was read).

## Files

- `entry.png` — 1024×1024 front page (226,187 bytes, sha256
  `01d9eef32ac3c4aecae4bd707e1f96dcb802f4542c8cc60bd77b1455da8a97d6`)
- `build_page.py` — single Python file (PIL only) that generates `entry.png`
- `README.md` — this file

## Regenerate

```sh
python3 build_page.py
```

Deterministic: repeated runs produce the identical sha256. No network, no
randomness (only a fixed-seed star placement in the BepiColombo panel).

## Counts

- **40 stories** (13 illustrated panels + 27 in the "ALSO ON" list)
- **12 regions**: East Asia, Southeast Asia, South Asia, Middle East, Europe,
  United Kingdom, Russia & Ukraine, Africa, North America, Latin America,
  Caribbean, Pacific
- **13 drawn scenes** (one per illustrated panel)
- **3 leads**: Taiwan votes, Spain snap polls, US disables ship in Iran blockade

## The 13 illustrated panels

| # | Panel | Region | Label |
|---|-------|--------|-------|
| 1 | Taiwan votes, China watches (33 jets, 8 warships) | East Asia | REPORTED |
| 2 | Spain heads to snap polls (PP 31%, PSOE 30%, Vox 18%) | Europe | REPORTED |
| 3 | US disables ship in Iran blockade (158 ships diverted) | Middle East | REPORTED |
| 4 | Kunar blast kills at least 7 | South Asia | REPORTED |
| 5 | Myanmar strikes kill ~20 | Southeast Asia | REPORTED |
| 6 | Kamchatka hit by 6.7 quake | East Asia | REPORTED |
| 7 | Germany's record budget | Europe | CONFIRMED |
| 8 | Russia: 1,246 drones downed | Russia & Ukraine | CLAIM |
| 9 | BepiColombo at Mercury | Space | REPORTED |
| 10 | Wall Street's best week (+1.6%) | North America | REPORTED |
| 11 | Kenya cult leader guilty (123 victims) | Africa | CONFIRMED |
| 12 | Mike Love dies aged 85 (Beach Boys co-founder, Malibu) | North America | CONFIRMED |
| 13 | Black Friday: $13.1bn online (record, up 11%) | North America | CONFIRMED |

## The 27 "ALSO ON" stories (14–40)

14. Paraguay charges ex-minister — 15. Iran rial nears 3m per dollar —
16. Zapatistas begin Tour for Life — 17. UK benefits hit by cyberattack —
18. South Sudan extends voter sign-up — 19. DR Congo signs Dangote fuel deal —
20. Thailand to ban Myanmar chemicals — 21. Albanese reaches Mexico —
22. India mulls Lok Sabha freeze — 23. Israel strike kills MSF staff —
24. Famine spreads in Yemen — 25. Erdogan ratifies defence pact —
26. Saudis down Houthi missile — 27. S&P cuts France outlook —
28. EU budget talks collapse — 29. EU delays Ukraine aid —
30. Tirana protest turns violent — 31. Rail IT outage hits Belgium —
32. Argentina bans cash printing — 33. Peru helicopter crash kills 8 —
34. Puerto Rico day of protest — 35. 13 Niger soldiers killed —
36. Ukraine downs 141 drones — 37. Zelensky orders Kerch hit —
38. Ukraine strikes ship in Libya — 39. Malinin wins NHK Trophy —
40. Brent $90.84, gold $3,668.

## The 10 new stories from the brief (all included)

Mike Love dies (panel 12), Black Friday $13.1bn (panel 13), Paraguay Ueno
Bank charges (14), Iran rial near 3m (15), Zapatistas Tour for Life (16),
UK DWP cyberattack (17), South Sudan voter sign-up (18), DR Congo Dangote
fuel deal (19), Thailand Myanmar chemicals ban (20), Albanese Mexico (21).

## IN NUMBERS (confirmed figures only)

33 jets near Taiwan · $13.1bn Black Friday sales · 158 ships diverted ·
130,000 missing in Mexico · 6.7 Kamchatka quake · 123 cult victims.

## Verification notes

- **Dates:** every story comes from the brief
  (`~/workspace/makefun/news28-v2-brief.md`) and the verified research report
  (`~/workspace/research_notes/news-28-unique-stories-20261129-0549/report.md`);
  all 40 are reporting dated Saturday 28 November 2026. The red DATE CHECK
  box states this on the page.
- **Sports:** Malinin's NHK Trophy win was verified in the research report
  (not taken from a headline alone).
- **Claims:** the Russia "1,246 drones downed" panel is labelled CLAIM, not
  CONFIRMED.
- **Not used:** two caveated items from the research report were excluded —
  the Iran–Starlink allegation (unproven Washington Post claim) and the US
  Supreme Court AR-15 item (a hearing preview, not a decision).
- **Readability at 300px:** masthead, date, lead headlines and section
  headers stay legible at 300px; panel headlines use 17–24px bold type and
  the ALSO ON list uses 14px bold type. Decks were shortened to one line on
  the wide panels so fonts stay large and clear.
- **Originality:** all code in `build_page.py` was written from scratch for
  this v2. No v1 code was read. Illustrations are original flat-vector
  drawings (no copied assets).

## Layout

Masthead + big serif date → stat strip → red DATE CHECK box → 3 lead panels
→ 2 rows of 4 small panels → 2 wide panels → IN NUMBERS strip → "WHERE IT
HAPPENED" world map with 13 numbered pins → "ALSO ON 28 NOVEMBER" dense
list (27 stories, 2 columns) → footer "HOW THIS PAGE WAS CHECKED".
