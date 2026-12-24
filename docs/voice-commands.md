# Voice commands
<!-- agent-hint
covers: the intents of the skill, how it reads a color, the screen page, and the languages
source: __init__.py, locale/
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

This page tells you which sentences the skill understands, and how it answers them. It also lists the languages.

## Intents

| Intent | Slot | Example | Dialogs |
| :--- | :--- | :--- | :--- |
| `request_color_by_name.intent` | `color` | "tell me about the color light sea green" | `color_not_found`, `report_color_by_name` |
| `request_color_by_hex.intent` | `hex_code` | "what color has a hex code of 1e90ff" | `color_not_found`, `report_color_by_hex_name_known`, `report_color_by_hex_name_not_known` |
| `request_color_by_rgb.intent` | `rgb` | "what color has an RGB value of 255 0 0" | `color_not_found`, `report_color_by_rgb_name_known`, `report_color_by_rgb_name_not_known` |

The name intent also gives the hex and RGB dialogs, when the `color` slot holds a hex code or three numbers.

The en-US sentences are these. `(a|b)` is a choice, and `[x]` is optional.

```text
request_color_by_name.intent
  show me [the] (color|colour) {color}
  (set|change) [the] (color|colour) to {color}
  what does [the] (color|colour) {color} look like
  tell me about [the] (color|colour) {color}
  (what|which) (color|colour) is {color}
request_color_by_hex.intent
  what (color|colour) has a hex code of {hex_code}
  what (color|colour) is [the] hex [code] {hex_code}
request_color_by_rgb.intent
  what (color|colour) has (an|the) RGB value of {rgb}
  what (color|colour) is [the] RGB [value] {rgb}
```

Each language has a `color.entity` file with sample color names. The file is a hint for the intent engine, not a closed list. A color that is not in the file also fills the slot.

## How the skill reads a color name

The `color` slot takes any words. The skill reads them in this order.

```mermaid
flowchart TD
    A[words in the color slot] --> B{empty, or in color.blacklist?}
    B -- yes --> N[color_not_found]
    B -- no --> C{hex code?}
    C -- yes --> H[answer for the hex code]
    C -- no --> D{three numbers?}
    D -- yes --> R[answer for the RGB values]
    D -- no --> E{does ovos-color-parser find a color?}
    E -- no --> N
    E -- yes --> F[report_color_by_name and the screen page]
```

- `color.blacklist` holds pronouns, such as "that" and "this". A pronoun is not a color.
- A hex code is 3 or 6 characters from `0-9` and `a-f`, with or without `#`. The skill removes the spaces first.

Because of this order, three numbers that have 3 or 6 digits in total are a hex code. For example, "which color is 10 20 30" gives the answer for the hex code `102030`. Say "what color has the RGB value of 10 20 30" to get the answer for the RGB values.

With the default settings, the name in the answer comes from the color lists of ovos-color-parser, so it can differ from your words. When `cast_to_palette` is `false`, the name is your words. The [settings](../README.md#settings) change how the skill selects the color.

## Hex codes and RGB values

An RGB request needs three numbers from 0 to 255. A request that does not have them, or a hex code that is not valid, gets `color_not_found`.

The skill names a hex code or an RGB value only when a color list holds exactly that value. ovos-color-parser looks in the lists of the language first, then in a shared list of web colors. The shared list is in English, so an answer in another language can hold an English color name.

## Wordings without a color value

A sentence that follows a line of the intent files gives the skill the color value. The m2v prototype pipeline can also match other wordings to these intents. Such a match has no color value, so the skill says that it did not find the color ([ovos-m2v-pipeline#387](https://github.com/OpenVoiceOS/ovos-m2v-pipeline/issues/387)). Use a sentence from the intent files.

## The screen page

After `report_color_by_name`, the skill shows the GUI page `single-color`. A hex code or an RGB request does not send a page. The package has a Qt 5 QML version of the page in `gui/qt5/`.

| Data key | Value |
| :--- | :--- |
| `colorName` | the color name, in title case |
| `colorHex` | the hex code |
| `colorRGB` | the text `RGB:` and the three values |
| `textColor` | black or white, for contrast with the color |

## Languages

The skill gives ovos-color-parser only the first part of the language tag. Thus pt-PT and pt-BR use the same color lists, and es-CO and es-ES use the same color lists. The lists are the folders of [`ovos_color_parser/res`](https://github.com/OpenVoiceOS/ovos-color-parser/tree/dev/ovos_color_parser/res). The parser uses the folder that has the name of that first part. If there is no such folder, it uses the first folder, in name order, whose name starts with that part. The dialog files of each language hold the answers.

| Language | Example sentence |
| :--- | :--- |
| pt-PT | "qual é a cor verde" |
| pt-BR | "como é a cor verde" |
| es-CO | "muéstrame el color verde" |
| fr-FR | "montre-moi la couleur rouge" |
| it-IT | "mostra il colore verde" |
| de-DE | "zeig mir die Farbe Grün" |
| nl-NL | "laat me de kleur groen zien" |
| da-DK | "vis mig farven grøn" |
| kab | "sken-iyi-d ini azegzaw" |
| hi-IN | not supported |
| bn-IN | not supported |
| mwr | not supported |
| ca-ES | "mostra'm el color verd" |
| en-US | "show me the color green" |
| es-ES | "muéstrame el color verde" |
| eu-ES | "erakutsi berdea kolorea" |
| fa-IR | "سبز چه رنگی است" |
| gl-ES | "móstrame a cor verde" |
| pl-PL | "pokaż mi kolor zielony" |
| ru-RU | "покажи мне цвет красный" |
| sv-SE | "visa mig färgen grön" |

---
[Home](index.md)
