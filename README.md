# Recipes

## What is this

Just a small website based recipe collection for me.

## How does it look

Check out the live version at [https://sandr0.xyz/recipes/](https://sandr0.xyz/recipes/)

## How can I use it

Clone/fork this rep.

Run:

```bash
pnpm install
make build
make start
```

Or download the artifact from [GitHub](https://github.com/Sandr0x00/recipes/actions).

## How can I add recipes

Recipes are written in [Cooklang](https://cooklang.org/docs/spec/), one folder per recipe:

```
recipes/<id>/<id>.cook     the recipe
recipes/<id>/<id>.jpg      main image (optional)
recipes/<id>/<id>.<N>.jpg  image shown after step N (optional, steps counted from 1 across sections)
```

Example `recipes/vanillepudding/vanillepudding.cook`:

```
---
title: Vanilla Pudding
tags: [dessert, vegi]
servings: 3
---

Slowly bring @milk{600%g} to a boil. Scrape out a @vanilla pod{1} and add the mark and pod to the milk.

Whip @milk{200%g}, @sugar{50%g}, @egg yolks{3} and @starch{45%g} until smooth.
```

- Ingredients: `@salt{}`, `@milk{200%g}`, `@onion{1}(diced)`. Other recipes: `@./brioche-bun/brioche-bun{}` (rendered as a link).
- Cookware: `#pan{}`, timers: `~{15%minutes}`, sections: `== Sauce ==`, notes: `> text`.
- Check your recipes with `pnpm check:recipes [<id> ...]`, build the site data with `pnpm recipes [<id>]`, or everything (recipe data, icons, site) with `pnpm build:all`.

## Contribution

Feel free to give me a PR (or write me at Twitter: [@Sandr0x00](https://twitter.com/Sandr0x00)), if you got a nice recipe, or want to improve the code. I always try new stuff. I kind of think,someday I will be a better cook than programmer.

All recipes are written in English.

## Author

[Sandro Bauer](https://twitter.com/Sandr0x00)
