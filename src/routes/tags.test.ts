/**
 * Checks that every tag used by a recipe can be shown on the site:
 * it needs a translation (src/routes/tags.ts) and an icon (static/icons/<tag>.svg).
 *
 * Icons are generated from pixelart.png — run `pnpm icons` before this test.
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { translations } from './tags';

const root = fileURLToPath(new URL('../..', import.meta.url));
const recipesDir = join(root, 'recipes');
const iconsDir = join(root, 'static', 'icons');

/** tag -> recipe ids using it */
function usedTags(): Map<string, string[]> {
	const used = new Map<string, string[]>();
	for (const id of readdirSync(recipesDir)) {
		const file = join(recipesDir, id, `${id}.cook`);
		if (!existsSync(file)) continue;
		const frontMatter = /^---\n([\s\S]*?)\n---\n/.exec(readFileSync(file, 'utf8'));
		const tags: unknown = frontMatter ? parse(frontMatter[1])?.tags : undefined;
		for (const tag of Array.isArray(tags) ? tags : []) {
			used.set(String(tag), [...(used.get(String(tag)) ?? []), id]);
		}
	}
	return used;
}

const used = usedTags();

describe('recipe tags', () => {
	it('finds recipes with tags', () => {
		expect(used.size).toBeGreaterThan(0);
	});

	it('icons have been generated', () => {
		expect(existsSync(iconsDir), 'static/icons missing, run `pnpm icons`').toBe(true);
	});

	it.each([...used.keys()].sort())('tag "%s" has a translation', (tag) => {
		expect(translations, `used in: ${used.get(tag)?.join(', ')}`).toHaveProperty([tag]);
	});

	it.each([...used.keys()].sort())('tag "%s" has an icon', (tag) => {
		expect(
			existsSync(join(iconsDir, `${tag}.svg`)),
			`static/icons/${tag}.svg missing, used in: ${used.get(tag)?.join(', ')}`
		).toBe(true);
	});
});

describe('tag translations', () => {
	// every translated tag gets a filter button with its icon on the start page
	it.each(Object.keys(translations).sort())('translated tag "%s" has an icon', (tag) => {
		expect(existsSync(join(iconsDir, `${tag}.svg`)), `static/icons/${tag}.svg missing`).toBe(true);
	});
});
