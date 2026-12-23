"""Compare the tables and lists on the pages with the source files. Exit 1 on a difference.

    python3 docs/check_examples.py

It reads the files as text and as an AST. It does not import the skill.
"""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALE = ROOT / "locale"
README = ROOT / "README.md"
COMMANDS = ROOT / "docs" / "voice-commands.md"
NO_SKILL_LOCALE = {"hi-IN", "bn-IN", "mwr"}
errors = []
compared = {}


def check(what, expected, found):
    group = what.split(":")[0]
    compared[group] = compared.get(group, 0) + 1
    if expected != found:
        errors.append(f"{what}\n  expected: {expected}\n  found:    {found}")


def table(page, header):
    """The cells of each row of the table that starts with this header."""
    body = page.read_text(encoding="utf-8").split(f"\n{header}\n")[1].split("\n\n")[0]
    return [[cell.strip() for cell in row.strip("|").split("|")] for row in body.splitlines()[1:]]


def lines(path):
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")]


def matches(sentence, template, slot_values=None):
    """True when the sentence follows the template. Case is not compared."""
    pattern = ""
    for token in re.split(r"(\{\w+\}|[()\[\]|]| +)", template):
        if token.startswith("{"):
            values = slot_values or []
            pattern += "(?:" + "|".join(map(re.escape, values)) + ")" if values else ".+"
        elif token in ("(", "["):
            pattern += "(?:"
        elif token in (")", "]"):
            pattern += ")" if token == ")" else ")?"
        elif token == "|":
            pattern += "|"
        elif token.startswith(" "):
            pattern += " *"
        else:
            pattern += re.escape(token)
    return re.fullmatch(pattern, sentence, re.I) is not None


def intent_of(sentence, lang="en-US"):
    return sorted(path.name for path in (LOCALE / lang / "intents").glob("*.intent")
                  if any(matches(sentence, template) for template in lines(path)))


# Source facts: intent -> dialogs that its handler speaks, settings defaults, GUI keys, page.
dialogs, settings, gui_keys, pages = {}, {}, [], []
for node in ast.walk(ast.parse((ROOT / "__init__.py").read_text(encoding="utf-8"))):
    if isinstance(node, ast.FunctionDef):
        intents = [d.args[0].value for d in node.decorator_list
                   if isinstance(d, ast.Call) and getattr(d.func, "id", "") == "intent_handler"]
        if intents:
            dialogs[intents[0]] = sorted({
                call.args[0].value for call in ast.walk(node)
                if isinstance(call, ast.Call) and getattr(call.func, "attr", "") == "speak_dialog"})
    if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "get" \
            and getattr(node.func.value, "attr", "") == "settings":
        settings[node.args[0].value] = str(node.args[1].value).lower()
    if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "show_page":
        pages.append(node.args[0].value)
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Subscript) \
            and getattr(node.targets[0].value, "attr", "") == "gui":
        gui_keys.append(node.targets[0].slice.value)

# README: the sentences and answers.
spoken = {path.stem: lines(path) for path in (LOCALE / "en-US" / "dialog").glob("*.dialog")}
for said, _, answers in table(README, "| You say | Result | It answers |"):
    sentence = said.strip('"')
    found = intent_of(sentence)
    check(f"README sentence: {sentence!r} follows one intent", 1, len(found))
    allowed = {line: name for name, rows in spoken.items() for line in rows}
    for answer in re.findall(r'"([^"]+)"', answers):
        check(f"README answer: {answer!r} is a dialog line of {found}", True,
              bool(found) and allowed.get(answer) in dialogs[found[0]])

# README: settings keys and defaults, install name, entry point id.
check("README settings: keys and defaults", settings,
      {row[0].strip("`"): row[1].strip("`") for row in table(README, "| Key | Default | Effect |")})
project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
name = re.search(r'^name = "([^"]+)"', project, re.M).group(1)
skill_id = re.search(r'entry-points\."ovos\.plugin\.skill"\]\n"([^"]+)"', project).group(1)
check("README install: package name", True,
      f"uv pip install --prerelease=allow {name}\n" in README.read_text(encoding="utf-8"))
check("README settings: skill id in the path", True,
      f"skills/{skill_id}/settings.json" in README.read_text(encoding="utf-8"))

# voice-commands.md: intents, examples, dialogs.
rows = table(COMMANDS, "| Intent | Slot | Example | Dialogs |")
check("intents: names", sorted(dialogs), sorted(row[0].strip("`") for row in rows))
for intent, slot, example, listed in rows:
    intent, slot, example = intent.strip("`"), slot.strip("`"), example.strip('"')
    templates = lines(LOCALE / "en-US" / "intents" / intent)
    check(f"intents: slot of {intent}", {slot}, set(re.findall(r"\{(\w+)\}", " ".join(templates))))
    check(f"intents: example of {intent}", [intent], intent_of(example))
    check(f"intents: dialogs of {intent}", dialogs.get(intent), sorted(re.findall(r"`(\w+)`", listed)))

# voice-commands.md: the en-US template block.
block = re.search(r"^```text\n(.*?)^```$", COMMANDS.read_text(encoding="utf-8"), re.S | re.M).group(1)
shown = {}
for line in block.splitlines():
    if line.startswith("  "):
        shown[current].append(line.strip())
    else:
        current = line.strip()
        shown[current] = []
check("templates: en-US intent files",
      {path.name: lines(path) for path in (LOCALE / "en-US" / "intents").glob("*.intent")}, shown)

# voice-commands.md: GUI page and data keys.
check("screen: data keys", gui_keys,
      [row[0].strip("`") for row in table(COMMANDS, "| Data key | Value |")])
check("screen: page name", True, f"GUI page `{pages[0]}`" in COMMANDS.read_text(encoding="utf-8"))

# voice-commands.md: languages.
rows = table(COMMANDS, "| Language | Example sentence | Color lists |")
check("languages: locale folders", sorted(path.name for path in LOCALE.iterdir() if path.is_dir()),
      sorted(row[0] for row in rows if row[1] != "not supported"))
check("languages: rows without a locale", NO_SKILL_LOCALE, {row[0] for row in rows if row[1] == "not supported"})
for lang, example, _ in rows:
    if example == "not supported":
        continue
    sentence = example.strip('"')
    colors = lines(LOCALE / lang / "entities" / "color.entity")
    templates = lines(LOCALE / lang / "intents" / "request_color_by_name.intent")
    check(f"languages: {lang} sentence follows the name intent with a color of color.entity", True,
          any(matches(sentence, template, colors) for template in templates))

# README: the sentences in other languages.
for sentence, lang in re.findall(r'"([^"]+)" \(([a-z]{2}-[A-Z]{2})\)', README.read_text(encoding="utf-8")):
    check(f"README other languages: {lang} sentence is in the languages table", True,
          any(row[0] == lang and row[1].strip('"') == sentence for row in rows))

for group, count in compared.items():
    print(f"compared {count}: {group}")
for error in errors:
    print(error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
