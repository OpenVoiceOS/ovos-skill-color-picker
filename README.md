# Color Picker
<!-- agent-hint
covers: what the color picker skill does, how to install it, what to say to it, and its settings
source: __init__.py, pyproject.toml, locale/en-US/
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) skill tells you the hex code and the RGB values of a color that you name. It also looks up the color for a hex code or for RGB values. It uses [ovos-color-parser](https://github.com/OpenVoiceOS/ovos-color-parser) for the color names.

## Install

```bash
uv pip install --prerelease=allow ovos-skill-color-picker
```

The stable release of the package does not have the behaviour that these pages describe, so the command allows a prerelease. Run it in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.

## What to say

| You say | Result | It answers |
| :--- | :--- | :--- |
| "show me the color teal" | the hex code and the RGB values of the color | "{color_name} has a hex value of {hex_code}. In R. G. B. this is Red {red_value}, Green {green_value}, Blue {blue_value}" |
| "what does the color maroon look like" | the same | "{color_name} has a hex value of {hex_code}. In R. G. B. this is Red {red_value}, Green {green_value}, Blue {blue_value}" |
| "set the color to red" | the same | "{color_name} has a hex value of {hex_code}. In R. G. B. this is Red {red_value}, Green {green_value}, Blue {blue_value}" |
| "what color has a hex code of bada55" | the RGB values, and the name when the code has one | "That is {color_name}. Its R. G. B. values are, Red {red_value}, Green {green_value}, Blue {blue_value}" or "The R. G. B. values for this color are, Red {red_value}, Green {green_value}, Blue {blue_value}" |
| "what color has the RGB value of 172 172 172" | the hex code, and the name when the values have one | "{color_name} has a hex value of {hex_code}" or "That color has a hex value of {hex_code}" |
| "what color is that" | no color, because "that" is not a color | "I could not find that color" |

The skill only answers. "Set the color to red" changes no light and no other device.

Other languages work the same way: "qual é a cor verde" (pt-PT), "montre-moi la couleur rouge" (fr-FR), "zeig mir die Farbe Grün" (de-DE). [Voice commands](docs/voice-commands.md) has an example for each language.

## On a screen

After the answer to a color name, the skill also sends a page with the name, the hex code and the RGB values to the GUI. A screen shows it when a GUI adapter renders the page.

<p float="left">
  <img src="screenshots/screenshot-color-fire-brick.png" width="300" alt="Screen with the color Fire Brick, its hex code and its RGB values" />
  <img src="screenshots/screenshot-color-light-sea-green.png" width="300" alt="Screen with the color Light Sea Green, its hex code and its RGB values" />
</p>

## Settings

| Key | Default | Effect |
| :--- | :--- | :--- |
| `cast_to_palette` | `true` | `true`: the answer to a color name is one of the listed colors that match your words. `false`: the answer is the blend of the matching colors, changed for words such as "vivid" or "muted", with your words as its name. |
| `fuzzy` | `true` | `true`: a listed name that is close to your words also matches. `false`: only a listed name that is whole in your words matches. |

Put the keys in the `settings.json` of the skill, which is `~/.config/mycroft/skills/ovos-skill-color-picker.krisgesling/settings.json` with the default paths.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Voice commands](docs/voice-commands.md) | every intent, how the skill reads a color, the screen page, and the languages |
| [OVOS technical manual: color parser](https://openvoiceos.github.io/beta-technical-manual/color-parser/) | the library that resolves the color names |

## Credits

krisgesling

## License

[Apache License 2.0](LICENSE.md)
