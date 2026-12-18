import { error } from '@sveltejs/kit';
import type { Recipe } from './recipe';

export async function load({ fetch, params }): Promise<Recipe> {
    const res = await fetch(`/recipes/${params.recipe}/index.json`);
    if (!res.ok) {
        error(404, 'Recipe not found');
    }
    return await res.json();
}
