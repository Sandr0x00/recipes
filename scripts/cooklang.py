"""Minimal Cooklang parser (https://cooklang.org/docs/spec/).

Supports the subset used in this repo: YAML front matter, sections (`== Name ==`),
notes (`> text`), comments (`-- ...`, `[- ... -]`), steps separated by blank lines,
line breaks via trailing backslash, ingredients (`@name{qty%unit}(note)`, incl.
recipe references `@./path/name{}`), cookware (`#name{}`) and timers (`~name{qty%unit}`).
"""

import re
from dataclasses import dataclass, field

import yaml


@dataclass
class Quantity:
    value: str = ""
    unit: str = ""

    @classmethod
    def parse(cls, raw):
        raw = raw.strip()
        if "%" in raw:
            value, unit = raw.split("%", 1)
            return cls(value.strip(), unit.strip())
        return cls(raw, "")

    def __bool__(self):
        return bool(self.value or self.unit)


@dataclass
class Item:
    kind: str  # "text", "ingredient", "cookware", "timer"
    name: str = ""
    quantity: Quantity = field(default_factory=Quantity)
    note: str = ""
    optional: bool = False

    @property
    def recipe_ref(self):
        """'./brioche-bun/brioche-bun' -> 'brioche-bun' (folder of the referenced recipe)."""
        if self.kind == "ingredient" and self.name.startswith("./"):
            return self.name[2:].split("/")[0]
        return None


@dataclass
class Step:
    number: int
    items: list


@dataclass
class Recipe:
    metadata: dict
    blocks: list  # ("section", name) | ("note", text) | ("step", Step)

    @property
    def steps(self):
        return [b for kind, b in self.blocks if kind == "step"]

    def ingredients(self):
        return [i for s in self.steps for i in s.items if i.kind == "ingredient"]

    def cookware(self):
        return [i for s in self.steps for i in s.items if i.kind == "cookware"]


_SIGIL = {"@": "ingredient", "#": "cookware", "~": "timer"}
_TOKEN = re.compile(
    r"(?P<sigil>[@#~])(?P<opt>\?)?"
    r"(?:(?P<multi>[^@#~{}\n]*?)\{(?P<qty>[^}]*)\}|(?P<single>[^\s@#~{}.,;:!?()\"]+))"
    r"(?:\((?P<note>[^)]*)\))?"
)


class CooklangError(ValueError):
    pass


def _parse_step_text(text, number):
    items = []
    pos = 0
    for m in _TOKEN.finditer(text):
        if m.start() > 0 and text[m.start() - 1] == "\\":
            continue
        sigil = m.group("sigil")
        if m.group("single") is None and m.group("multi") is None:
            continue
        name = (
            m.group("multi") if m.group("multi") is not None else m.group("single")
        ).strip()
        if sigil != "~" and not name:
            continue
        if m.start() > pos:
            items.append(Item("text", text[pos : m.start()]))
        note = m.group("note") or ""
        if sigil == "~" or m.group("qty") is not None:
            qty = Quantity.parse(m.group("qty") or "")
        else:
            qty = Quantity()
        if sigil != "@" and note:
            # notes only exist for ingredients and cookware; keep text for timers
            if sigil == "~":
                items.append(Item(_SIGIL[sigil], name, qty, "", bool(m.group("opt"))))
                items.append(Item("text", f"({note})"))
                pos = m.end()
                continue
        items.append(Item(_SIGIL[sigil], name, qty, note, bool(m.group("opt"))))
        pos = m.end()
    if pos < len(text):
        items.append(Item("text", text[pos:]))
    for it in items:
        if it.kind == "text":
            it.name = re.sub(r"\\([@#~{}\\])", r"\1", it.name)
    return Step(number, items)


def parse(source):
    metadata = {}
    m = re.match(r"---\n(.*?)\n---\n", source, re.S)
    if m:
        metadata = yaml.safe_load(m.group(1)) or {}
        source = source[m.end() :]

    source = re.sub(r"\[-.*?-\]", "", source, flags=re.S)
    source = re.sub(r"(?m)(^|\s)--(?!-).*$", "", source)

    blocks = []
    number = 0
    for chunk in re.split(r"\n\s*\n", source):
        lines = [
            line.rstrip() for line in chunk.strip("\n").split("\n") if line.strip()
        ]
        if not lines:
            continue
        step_lines = []

        def flush():
            nonlocal number, step_lines
            if step_lines:
                number += 1
                blocks.append(("step", _parse_step_text("\n".join(step_lines), number)))
                step_lines = []

        note_lines = []
        for line in lines:
            sec = re.fullmatch(r"\s*=+\s*(.*?)\s*=*\s*", line)
            if sec:
                flush()
                blocks.append(("section", sec.group(1)))
            elif line.lstrip().startswith(">"):
                flush()
                note_lines.append(line.lstrip()[1:].strip())
            else:
                if note_lines:
                    blocks.append(("note", "\n".join(note_lines)))
                    note_lines = []
                if step_lines and step_lines[-1].endswith("\\"):
                    step_lines[-1] = step_lines[-1][:-1].rstrip() + "\n" + line.strip()
                elif step_lines:
                    step_lines[-1] += " " + line.strip()
                else:
                    step_lines.append(line.strip())
        if note_lines:
            blocks.append(("note", "\n".join(note_lines)))
        flush()
    return Recipe(metadata, blocks)
