import mistune
from mistune.plugins.footnotes import footnotes
import re
import json
from pathlib import Path
import os
import shutil
from PIL import Image
import sys
import yaml

FORCE = False

icon_mapping = {
    r"pan": "pan",
    r"egg( white| yolk)?s?": "egg",
    r"canna-butter": "weed",
    r"wineglas": "wineglas",
    r"tomato(es)?": "tomato",
    r"blend(er)?": "blender",
    r"pot": "pot",
    r"(mozarella|cheese)": "cheese",
    r"beef": "meat",
    r"potato": "potato",
    r"chicken": "chicken",
    r"(dark |milk )?chocolate": "chocolate",
    r"salad": "salad",
    r"longdrink glas": "longdrink",
    r"(v|w)odka": "vodka",
    r"wok": "wok",
    r"oven": "oven",
    r"onions?( powder)?": "onion",
    r"old-fashioned glas": "old-fashioned",
    r"rice": "rice",
    r"grill": "bbq",
}

def resize(name, src, dst):
    img = Image.open(src / name)
    if not (dst / name).exists() or FORCE:
        img.thumbnail((1920, 1920), Image.LANCZOS)
        img.save(dst / name)
    if not (dst / f"thumbnail_{name}").exists() or FORCE:
        img.thumbnail((756, 756), Image.LANCZOS)
        img.save(dst / f"thumbnail_{name}")


class HighlightRenderer(mistune.HTMLRenderer):
    def __init__(self):
        super().__init__(escape=False)

    # def block_code(self, code, info=None):
    #     if info:
    #         highlighted_rows = []
    #         for c, l in enumerate(code.splitlines()):
    #             if l.startswith("!!!!"):
    #                 highlighted_rows.append(c + 1)
    #         code = code.replace("!!!!", "    ")
    #         print(highlighted_rows)
    #         lexer = get_lexer_by_name(info, stripall=True)
    #         formatter = html.HtmlFormatter(linenos="table", hl_lines=highlighted_rows)
    #         return highlight(code, lexer, formatter)
    #     return '<pre><code>' + mistune.escape(code) + '</code></pre>'

    def heading(self, text, level, **attrs):
        global title
        if level == 1:
            title = text
            return ''
        else:
            return f'<h2>{text}</h2>'

    def image(self, alt, url, title=''):
        global recipe_id
        if not url.startswith("http"):
            resize(url, Path("recipes") / recipe_id, Path("static") / "recipes" / recipe_id)
            thumb = f"/recipes/{recipe_id}/thumbnail_{url}"
            full = f"/recipes/{recipe_id}/{url}"
        else:
            thumb = url
            full = url
        if alt:
            alt = f' alt="{alt}"'
        if title:
            title = f' title="{title}"'
        return f"""<img class="lightbox" src="{thumb}"{alt}{title} onclick="lightbox('{full}')">"""


    def strong(self, text):
        # replace oven icons
        if text in ["umluft", "ober-unter"]:
            return f"""<picture>
                <source srcset="/icons/{text}-dark.svg" media="(prefers-color-scheme:dark)">
                <img class="pictogram" src="/icons/{text}-light.svg" alt="{text}">
            </picture>"""

        # add kitchen gadget + food icons
        for regex, replacement in icon_mapping.items():
            if re.match(r"^" + regex + r"$", text, re.IGNORECASE):
                return f'<strong>{text} <img class="pictogram" src="/icons/{replacement}.svg" alt="{replacement}"></strong>'

        return f'<strong>{text}</strong>'


    def paragraph(self, text):
        # print(text)
        return f"<p>{text}</p>"

source_path = Path("recipes")
target_path = Path("static/recipes")

summary = {}

for recipe_id in os.listdir(source_path):
    if len(sys.argv) > 1:
        if recipe_id != sys.argv[1]:
            continue

    if not (target_path / recipe_id).exists():
        os.mkdir(target_path / recipe_id)

    # for file in os.listdir(source_path / recipe_id):
    #     if file == "index.md":
    #         continue
        # shutil.copyfile(source_path / recipe_id / file, target_path / recipe_id / file)

    with open(source_path / recipe_id / "index.md") as f:
        raw = f.read()

    title = None
    tags = []

    # front matter
    assert raw[:4] == "---\n"

    m = re.search(r"^---\n(?P<yaml>(?:.|\n)*)\n---\n", raw, re.MULTILINE)
    assert m, source_path / recipe_id / "index.md"

    front_matter = yaml.safe_load(m.group("yaml"))

    tags = front_matter["tags"].split(", ")
    raw = raw[m.span()[1]:]
    if not any(item in tags for item in ["drink", "main", "side", "ingredient", "sweet"]):
        print("main", recipe_id, tags)
    if not any(item in tags for item in ['nordic', 'mexican', 'balkan', 'african', 'spanish', 'russian', 'american', 'italian', 'dach', 'asian', 'indian', 'french']):
        print("loc", recipe_id, tags)

    # sets title
    markdown = mistune.Markdown(HighlightRenderer(), plugins=[footnotes])
    prep = markdown(raw)

    if "{'" in prep:
        print(f"{title}")
        continue

    data = {
        "id": recipe_id,
        "title": title,
        "tags": tags,
        "prep": prep
    }

    if "servings" in front_matter:
        data["servings"] = front_matter["servings"]

    image_path = source_path / recipe_id / "index.jpg"
    if image_path.exists():
        resize("index.jpg", source_path / recipe_id, target_path / recipe_id)
        data["image"] = True

    # print(data)
    with open(target_path / recipe_id / "index.json", "w") as f:
        f.write(json.dumps(data))

    summary[recipe_id] = {
        "name": title,
        "tags": tags
    }

with open(target_path / "all.json", "w") as f:
    f.write(json.dumps(summary))
