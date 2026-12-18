import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { clearFilter, filterClick, getFilteredData } from './filter';
import type { Recipes } from './recipes';

const recipes: Recipes = {
	bolognese: { name: 'Bolognese', image: true, tags: ['main', 'meat', 'italian'] },
	pizza: { name: 'Pizza', image: true, tags: ['main', 'vegi', 'italian'] },
	mojito: { name: 'Mojito', image: true, tags: ['drink', 'alcohol'] },
	hummus: { name: 'Hummus', image: true, tags: ['side', 'vegan'] }
};

let pushState: ReturnType<typeof vi.fn>;

beforeEach(() => {
	pushState = vi.fn();
	vi.stubGlobal('window', { history: { pushState } });
	vi.spyOn(console, 'log').mockImplementation(() => {});
});

afterEach(() => {
	vi.unstubAllGlobals();
	vi.restoreAllMocks();
});

describe('filterClick', () => {
	it('adds a tag that is not selected', () => {
		expect(filterClick([], 'main')).toEqual(['main']);
		expect(filterClick(['main'], 'italian')).toEqual(['main', 'italian']);
	});

	it('removes a tag that is already selected', () => {
		expect(filterClick(['main', 'italian'], 'main')).toEqual(['italian']);
		expect(filterClick(['main'], 'main')).toEqual([]);
	});

	it('returns a new array so Svelte notices the change', () => {
		const adding = ['main'];
		expect(filterClick(adding, 'italian')).not.toBe(adding);
		const removing = ['main', 'italian'];
		expect(filterClick(removing, 'main')).not.toBe(removing);
	});

	it('toggling the same tag twice restores the filter', () => {
		const once = filterClick(['main'], 'italian');
		expect(filterClick(once, 'italian')).toEqual(['main']);
	});

	it('writes the selected tags to the URL', () => {
		filterClick(['main'], 'italian');
		expect(pushState).toHaveBeenLastCalledWith('', '', '/?main&italian');
		filterClick(['main'], 'main');
		expect(pushState).toHaveBeenLastCalledWith('', '', '/?');
	});
});

describe('clearFilter', () => {
	it('returns an empty filter and resets the URL', () => {
		expect(clearFilter()).toEqual([]);
		expect(pushState).toHaveBeenCalledWith('', '', '/');
	});
});

describe('getFilteredData', () => {
	it('returns all recipes without a filter', () => {
		expect(getFilteredData([], recipes)).toBe(recipes);
	});

	it('returns recipes with the selected tag', () => {
		expect(Object.keys(getFilteredData(['italian'], recipes))).toEqual(['bolognese', 'pizza']);
	});

	it('requires all selected tags (AND)', () => {
		expect(Object.keys(getFilteredData(['italian', 'vegi'], recipes))).toEqual(['pizza']);
		expect(Object.keys(getFilteredData(['italian', 'drink'], recipes))).toEqual([]);
	});

	it('returns nothing for an unknown tag', () => {
		expect(getFilteredData(['nope'], recipes)).toEqual({});
	});

	it('keeps the recipe data unchanged', () => {
		const result = getFilteredData(['drink'], recipes);
		expect(result.mojito).toBe(recipes.mojito);
		expect(Object.keys(recipes)).toHaveLength(4);
	});
});
