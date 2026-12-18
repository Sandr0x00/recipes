"""Checks recipes/<id>/<id>.cook files and their images.

Usage: uv run scripts/check_recipes.py [recipe-id ...]
Exits non-zero if any problem is found.
"""

import os
import re
import sys
from pathlib import Path

import cooklang

ROOT = Path(__file__).resolve().parent.parent / "recipes"
IMAGE_RE = re.compile(r"\.(jpe?g|png|webp)$", re.IGNORECASE)


def check(rid):
    problems = []
    d = ROOT / rid
    cook = d / f"{rid}.cook"
    if not cook.exists():
        return [f"missing {cook.name}"]
    text = cook.read_text()
    try:
        recipe = cooklang.parse(text)
    except Exception as e:  # noqa: BLE001
        return [f"parse error: {e}"]

    meta = recipe.metadata
    if not meta.get("title"):
        problems.append("no title")
    if not isinstance(meta.get("tags"), list) or not meta["tags"]:
        problems.append("tags missing or not a list")

    body = text.split("\n---\n", 1)[-1]
    for pattern, what in [
        (r"\*\*", "markdown bold"),
        (r"\]\(", "markdown link/image"),
        (r"\{'", "old dict format"),
        (r"(?m)^\s*#{1,6} ", "markdown heading"),
        (r"\{[\w-]+(:[^}]*)?\}(?!\()", "old {slug} reference"),
    ]:
        for m in re.finditer(pattern, body):
            line = body[: m.start()].count("\n") + 1
            if what == "old {slug} reference" and body[
                m.start() - 1 : m.start()
            ] not in (" ", "(", ""):
                continue
            problems.append(
                f"{what} near body line {line}: {body[m.start() : m.start() + 40]!r}"
            )

    for step in recipe.steps:
        for it in step.items:
            if it.kind == "text" and re.search(r"[{}]", it.name):
                problems.append(
                    f"step {step.number}: stray brace in text {it.name.strip()[:50]!r}"
                )
            if (
                it.kind == "ingredient"
                and it.recipe_ref
                and not (ROOT / it.recipe_ref / f"{it.recipe_ref}.cook").exists()
            ):
                problems.append(
                    f"step {step.number}: recipe reference {it.name} not found"
                )
            if it.kind in ("ingredient", "cookware") and not it.name:
                problems.append(f"step {step.number}: empty {it.kind} name")
            if it.kind == "timer" and not it.quantity:
                problems.append(f"step {step.number}: timer without duration")

    n_steps = len(recipe.steps)
    for f in sorted(os.listdir(d)):
        if f == cook.name:
            continue
        if not IMAGE_RE.search(f):
            problems.append(f"unexpected file {f}")
            continue
        m = re.fullmatch(
            rf"{re.escape(rid)}(?:\.(\d+))?\.(jpe?g|png|webp)", f, re.IGNORECASE
        )
        if not m:
            problems.append(f"image not named after recipe/step: {f}")
        elif m.group(1) and not 1 <= int(m.group(1)) <= n_steps:
            problems.append(
                f"image {f} points to step {m.group(1)}, recipe has {n_steps} steps"
            )
    return problems


def main():
    ids = sys.argv[1:] or sorted(p.name for p in ROOT.iterdir() if p.is_dir())
    bad = 0
    for rid in ids:
        problems = check(rid)
        if problems:
            bad += 1
            for p in problems:
                print(f"{rid}: {p}")
    print(f"{len(ids)} recipes checked, {bad} with problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
