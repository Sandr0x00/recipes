"""Builds static/recipes/ from recipes/<id>/<id>.cook (Cooklang).

Image convention (https://cooklang.org/docs/conventions/):
  recipes/<id>/<id>.jpg      main image
  recipes/<id>/<id>.<N>.jpg  image for step N (1-based, counted across sections)
"""

import html
import json
import os
import re
import sys
from pathlib import Path

import cooklang
import mistune
from PIL import Image

FORCE = False
IMAGE_EXTS = ("jpg", "jpeg", "png", "webp")

icon_mapping = {
    r"pan": "pan",
    r"(eggs?|eier|ei)( white| yolk)?s?|eigelb|eiweiß": "egg",
    r"canna-?butter": "weed",
    r"wineglas": "wineglas",
    r"tomato(es)?|tomaten?": "tomato",
    r"blend(er)?|mixer": "blender",
    r"pot|topf": "pot",
    r"(mozarella|mozzarella|cheese|käse)": "cheese",
    r"beef|rind.*": "meat",
    r"potato(es)?|kartoffeln?": "potato",
    r"chicken|hähnchen.*": "chicken",
    r"(dark |milk )?chocolate|schokolade.*": "chocolate",
    r"salad|salat": "salad",
    r"longdrink glas": "longdrink",
    r"(v|w)odka": "vodka",
    r"wok": "wok",
    r"oven|backofen|ofen": "oven",
    r"onions?( powder)?|zwiebeln?": "onion",
    r"old-fashioned glas": "old-fashioned",
    r"rice|reis": "rice",
    r"grill": "bbq",
}

OVEN_MODES = {"umluft": "umluft", "ober-unter": "ober-unter"}
NO_SPACE_UNITS = {"g", "kg", "ml", "cl", "dl", "l"}

ROOT = Path(__file__).resolve().parent.parent
source_path = ROOT / "recipes"
target_path = ROOT / "static" / "recipes"


def resize(src_dir, name, dst_dir, out_name=None):
    out_name = out_name or name
    dst = dst_dir / out_name
    thumb = dst_dir / f"thumbnail_{out_name}"
    if dst.exists() and thumb.exists() and not FORCE:
        return
    img = Image.open(src_dir / name)
    if out_name.lower().endswith((".jpg", ".jpeg")) and img.mode != "RGB":
        img = img.convert("RGB")
    img.thumbnail((1920, 1920), Image.LANCZOS)
    img.save(dst)
    img.thumbnail((756, 756), Image.LANCZOS)
    img.save(thumb)


def icon(name):
    for regex, replacement in icon_mapping.items():
        if re.fullmatch(regex, name, re.IGNORECASE):
            return f' <img class="pictogram" src="/icons/{replacement}.svg" alt="{replacement}">'
    return ""


def oven_icons(text):
    def rep(m):
        mode = OVEN_MODES[m.group(0).lower()]
        return f"""<picture>
                <source srcset="/icons/{mode}-dark.svg" media="(prefers-color-scheme:dark)">
                <img class="pictogram" src="/icons/{mode}-light.svg" alt="{mode}">
            </picture>"""

    return re.sub(r"\b(?:umluft|ober-unter)\b", rep, text, flags=re.IGNORECASE)


def fmt_quantity(q):
    if not q:
        return ""
    value = q.value
    if not q.unit:
        return value
    sep = "" if q.unit in NO_SPACE_UNITS and value else " "
    return f"{value}{sep}{q.unit}".strip()


def render_step(step, titles):
    out = []
    for it in step.items:
        if it.kind == "text":
            out.append(
                oven_icons(html.escape(it.name, quote=False)).replace("\n", "<br>")
            )
            continue
        qty = html.escape(fmt_quantity(it.quantity))
        note = f" ({html.escape(it.note)})" if it.note else ""
        if it.kind == "timer":
            out.append(f'<span class="timer">{qty}</span>')
        elif it.kind == "ingredient" and it.recipe_ref:
            ref = it.recipe_ref
            title = html.escape(titles.get(ref, ref))
            out.append(
                f'{qty + " " if qty else ""}<a href="/{ref}"><strong>{title}</strong></a>{note}'
            )
        else:
            name = html.escape(it.name)
            out.append(
                f"{qty + ' ' if qty else ''}<strong>{name}{icon(it.name)}</strong>{note}"
            )
    return "".join(out)


def find_image(directory, stem):
    for ext in IMAGE_EXTS:
        if (directory / f"{stem}.{ext}").exists():
            return f"{stem}.{ext}"
    return None


def build(recipe_id, titles):
    src_dir = source_path / recipe_id
    dst_dir = target_path / recipe_id
    dst_dir.mkdir(parents=True, exist_ok=True)

    recipe = cooklang.parse((src_dir / f"{recipe_id}.cook").read_text())
    meta = recipe.metadata
    title = meta["title"]
    tags = meta.get("tags") or []

    if not any(
        item in tags for item in ["drink", "main", "side", "ingredient", "sweet"]
    ):
        print("main", recipe_id, tags)
    if not any(
        item in tags
        for item in [
            "nordic",
            "mexican",
            "balkan",
            "african",
            "spanish",
            "russian",
            "american",
            "italian",
            "dach",
            "asian",
            "indian",
            "french",
        ]
    ):
        print("loc", recipe_id, tags)

    parts = []
    for kind, block in recipe.blocks:
        if kind == "section":
            parts.append(f"<h2>{html.escape(block)}</h2>")
        elif kind == "note":
            parts.append(f'<div class="note">{mistune.html(block)}</div>')
        else:
            parts.append(f"<p>{render_step(block, titles)}</p>")
            img = find_image(src_dir, f"{recipe_id}.{block.number}")
            if img:
                resize(src_dir, img, dst_dir)
                parts.append(
                    f"""<img class="lightbox" src="/recipes/{recipe_id}/thumbnail_{img}" onclick="lightbox('/recipes/{recipe_id}/{img}')">"""
                )

    data = {
        "id": recipe_id,
        "title": title,
        "tags": tags,
        "prep": "\n".join(parts),
    }
    if "servings" in meta:
        data["servings"] = meta["servings"]

    main_img = find_image(src_dir, recipe_id)
    if main_img:
        resize(src_dir, main_img, dst_dir, "index.jpg")
        data["image"] = True

    (dst_dir / "index.json").write_text(json.dumps(data))
    return {"name": title, "tags": tags, "image": bool(main_img)}


def main():
    ids = sorted(
        d for d in os.listdir(source_path) if (source_path / d / f"{d}.cook").exists()
    )
    titles = {}
    for rid in ids:
        titles[rid] = cooklang.parse(
            (source_path / rid / f"{rid}.cook").read_text()
        ).metadata["title"]

    only = sys.argv[1] if len(sys.argv) > 1 else None
    summary = {}
    for rid in ids:
        if only and rid != only:
            summary[rid] = {
                "name": titles[rid],
                "tags": cooklang.parse(
                    (source_path / rid / f"{rid}.cook").read_text()
                ).metadata.get("tags")
                or [],
                "image": find_image(source_path / rid, rid) is not None,
            }
            continue
        summary[rid] = build(rid, titles)

    (target_path / "all.json").write_text(json.dumps(summary))


if __name__ == "__main__":
    main()
