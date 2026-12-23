#!/usr/bin/env python3
"""Compare the tables and sentences of the docs with the source files. Reads text only."""
import ast
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALE = ROOT / "locale"
SOURCE = ast.parse((ROOT / "__init__.py").read_text(encoding="utf-8"))
README = (ROOT / "README.md").read_text(encoding="utf-8")
COMMANDS = (ROOT / "docs" / "voice-commands.md").read_text(encoding="utf-8")
SOLVER = (ROOT / "docs" / "solver.md").read_text(encoding="utf-8")
errors = []
compared = []


def check(name, ok, detail):
    compared.append(name)
    if not ok:
        errors.append(f"{name}: {detail}")


def lines(lang, name):
    text = (LOCALE / lang / name).read_text(encoding="utf-8")
    return [line.strip() for line in text.splitlines() if line.strip() and not line.startswith("#")]


def expand(template):
    group = re.search(r"\(([^()\[\]]*)\)|\[([^()\[\]]*)\]", template)
    if not group:
        return {" ".join(template.split())}
    options = group.group(1).split("|") if group.group(1) is not None else [group.group(2), ""]
    out = set()
    for option in options:
        out |= expand(template[:group.start()] + option + template[group.end():])
    return out


def forms(lang, name):
    return set().union(*(expand(line) for line in lines(lang, name)))


def matches(sentence, lang, name):
    return any(re.fullmatch(re.escape(form).replace(re.escape("{query}"), ".+"), sentence)
               for form in forms(lang, name))


def has_word(sentence, words):
    return any(re.search(rf"\b{re.escape(word)}\b", sentence, re.IGNORECASE) for word in words)


def blocked(lang, sentence):
    return has_word(sentence, lines(lang, "misc_blacklist.voc") + lines(lang, "weather.voc"))


def section(text, title):
    return text.split(f"## {title}\n", 1)[1].split("\n## ", 1)[0]


def rows(text):
    table = [line for line in text.splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in table[2:]]


# settings table against the self.settings.get() calls
settings = {node.args[0].value: node.args[1].value for node in ast.walk(SOURCE)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == "get" and isinstance(node.func.value, ast.Attribute)
            and node.func.value.attr == "settings"}
documented = {row[0].strip("`"): row[1].strip("`") == "true" for row in rows(section(README, "Settings"))}
check("settings", documented == settings, f"docs {documented}, code {settings}")

# the "You say" column against the intent files
for said, action, answer in rows(section(README, "What to say")):
    sentence = said.split('"')[1]
    if sentence == "stop":
        continue
    if "common query" in action or action == "The same":
        check(f"sentence {sentence}", matches(sentence, "en-US", "howto.intent")
              and not blocked("en-US", sentence), "no howto.intent form, or a blocked word")
    else:
        check(f"sentence {sentence}", matches(sentence, "en-US", "wikihow.intent"), "no wikihow.intent form")
for step in re.findall(r'"Step (\d), \.\.\."', README):
    template = lines("en-US", "step.dialog")[0]
    check(f"step dialog {step}", template.format(number=step, step="...") == f"Step {step}, ...", template)

failure = re.search(r"finds no article, the skill says (.+)\.\n", README).group(1)
check("failure dialog", re.findall(r'"([^"]+)"', failure) == lines("en-US", "howto_failure.dialog"), failure)

for sentence, lang in re.findall(r"`([^`]+\{query\})` \((\w\w-\w\w)\)", README):
    check(f"README form {lang}", sentence in forms(lang, "howto.intent"), sentence)

# the en-US forms in the prose of the voice commands page
named = section(COMMANDS, "Sentences that name wikiHow")
for form in re.findall(r"^- `([^`]+)`$", named, re.MULTILINE):
    check(f"form {form}", form in forms("en-US", "wikihow.intent"), "not in wikihow.intent")
unnamed = section(COMMANDS, "Sentences that do not name wikiHow")
for form in re.findall(r"`([^`]+\{query\})`", unnamed):
    check(f"form {form}", form in forms("en-US", "howto.intent"), "not in howto.intent")
for example in re.findall(r'For example, "([^"]+)" and "([^"]+)" get no answer', unnamed):
    for sentence in example:
        check(f"blocked {sentence}", blocked("en-US", sentence), "no blocked word")

# blocked words
for name, cell in rows(unnamed):
    name = name.strip("`")
    words = re.findall(r'"([^"]+)"', cell)
    check(name, words == lines("en-US", name), f"docs {words}, file {lines('en-US', name)}")

# language table against the locale folders
table = rows(section(COMMANDS, "Languages"))
supported = [row for row in table if row[1] != "not supported"]
folders = sorted(path.name for path in LOCALE.iterdir() if path.is_dir())
check("languages", sorted(row[0] for row in supported) == folders, f"locale folders {folders}")
for row in table:
    if row[1] == "not supported":
        check(f"unsupported {row[0]}", not (LOCALE / row[0]).exists(), "the folder exists")
for lang, how_to, wikihow, _site in supported:
    how_to, wikihow = how_to.strip("`"), wikihow.strip("`")
    if how_to.startswith("blocked: "):
        word = how_to.removeprefix("blocked: `")
        check(f"{lang} blocked word", word in lines(lang, "misc_blacklist.voc"), word)
    else:
        check(f"{lang} howto", how_to in forms(lang, "howto.intent") and not blocked(lang, how_to), how_to)
    check(f"{lang} wikihow", wikihow in forms(lang, "wikihow.intent")
          and has_word(wikihow, lines(lang, "wikihow.required")), wikihow)

# entry points, persona and solver config
project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
declared = {(group, name, target) for group, entries in project["entry-points"].items()
            for name, target in entries.items()}
listed = {tuple(cell.strip("`") for cell in row) for row in rows(section(SOLVER, "Entry points"))}
check("entry points", listed == declared, f"docs {listed}, pyproject {declared}")

persona = next(ast.literal_eval(node.value) for node in SOURCE.body
               if isinstance(node, ast.Assign) and node.targets[0].id == "WIKIHOW_PERSONA")
solvers = re.findall(r"`(ovos-solver-[a-z-]+)`", section(SOLVER, "Persona"))
check("persona solvers", solvers == persona["solvers"], f"docs {solvers}, code {persona['solvers']}")
check("verbose default", 'self.config.get("verbose", True)' in (ROOT / "__init__.py").read_text(encoding="utf-8")
      and "`verbose` is `true` by default" in SOLVER, "default differs")

print(f"compared {len(compared)} items, {len(errors)} differences")
print("not compared: the wikiHow site column (the list is in the pywikihow library)")
for error in errors:
    print(error)
sys.exit(1 if errors else 0)
