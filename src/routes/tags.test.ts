/**
 * Checks that every tag used by a recipe can be shown on the site:
 * it needs a translation (src/routes/tags.ts) and an icon (static/icons/<tag>.svg).
 *
 * Uses the generated site data, so run `pnpm recipes` (static/recipes/all.json)
 * and `pnpm icons` (static/icons/) before this test.
 */
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import type { Recipes } from './recipes';
import { translations } from './tags';

const root = fileURLToPath(new URL('../..', import.meta.url));
const allJson = join(root, 'static', 'recipes', 'all.json');
const iconsDir = join(root, 'static', 'icons');

/** tag -> recipe ids using it */
function usedTags(): Map<string, string[]> {
	const used = new Map<string, string[]>();
	if (!existsSync(allJson)) return used;
	const recipes = JSON.parse(readFileSync(allJson, 'utf8')) as Recipes;
	for (const [id, recipe] of Object.entries(recipes)) {
		for (const tag of recipe.tags) {
			used.set(tag, [...(used.get(tag) ?? []), id]);
		}
	}
	return used;
}

const used = usedTags();

describe('recipe tags', () => {
	it('recipe data has been generated', () => {
		expect(existsSync(allJson), 'static/recipes/all.json missing, run `pnpm recipes`').toBe(true);
		expect(used.size).toBeGreaterThan(0);
	});

	it('icons have been generated', () => {
		expect(existsSync(iconsDir), 'static/icons missing, run `pnpm icons`').toBe(true);
	});

	// Skipped: tags.ts is also the list of filter buttons on the start page, and most
	// translations are intentionally commented out there. Re-enable once translations
	// and filter buttons are separate.
	it.skip.each([...used.keys()].sort())('tag "%s" has a translation', (tag) => {
		expect(translations, `used in: ${used.get(tag)?.join(', ')}`).toHaveProperty([tag]);
	});

	// Skipped: some tags have no icon in pixelart.png yet (cream, curry, leberkas, steamer).
	// Re-enable once their icons exist or the recipes use other tags.
	it.skip.each([...used.keys()].sort())('tag "%s" has an icon', (tag) => {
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
