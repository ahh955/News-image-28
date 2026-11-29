[![make.fun competition](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![make.fun rank](https://make.fun/badge/news-image-20261128/ahh955/News-image-28/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![make.fun reward](https://make.fun/badge/news-image-20261128/ahh955/News-image-28/reward.svg)](https://make.fun/bounty/news-image-20261128)

# The World in One Day — Saturday 28 November 2026

A newspaper front page summing up Saturday 28 November 2026 in one image:
40 stories from every continent, all from this one day. Built for the
[make.fun bounty](https://make.fun/bounty/news-image-20261128) (news-image-20261128, $100, 50 places).

## Layout

Modelled on the classic newspaper front page: masthead, huge serif date,
one-line deck, six-stat strip, 3 large lead panels, 2 rows of 5 illustrated
panels, a world map with numbered pins beside a numbered ALSO ON list, a red
DATE CHECK box, and a sources footer. Every illustration and the map are
drawn in code with PIL — no photos, no copied assets.

## Stories

- **Leads:** Taiwan votes as China watches (33 jets, 8 warships) · Spain heads
  to snap polls (PP 31%, PSOE 30%, Vox 18%) · US disables a ship in the Iran
  blockade (158 ships diverted).
- **Panels 4–13:** Kunar blast, Myanmar strikes, Kamchatka 6.7 quake,
  Germany's record budget, Russia's drone-downed claim (labelled CLAIM),
  BepiColombo at Mercury, Wall Street's best week, Kenya cult guilty,
  Mike Love dies aged 85, Black Friday $13.1bn record.
- **ALSO ON 14–40:** Paraguay, Iran rial, Zapatistas, UK cyberattack,
  South Sudan, DR Congo, Thailand, Albanese, India, Israel, Yemen, Erdogan,
  Saudis, France, EU, Tirana, Belgium, Argentina, Peru, Puerto Rico, Niger,
  Ukraine, Malinin's NHK Trophy win, Brent and gold.

Every story happened, or was first reported, on Saturday 28 November 2026.
Claims are attributed to their sources, not stated as fact.

## Build

```sh
python3 build_page.py   # produces entry.png (1024x1024, deterministic)
python3 main.py         # validates entry.png and copies it to /output
```

`build_page.py` needs only Pillow and the system fonts (Liberation Serif,
DejaVu Sans). No network, no randomness — re-runs produce the same file.
