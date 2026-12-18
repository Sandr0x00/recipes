import type { Recipes } from './recipes';

export async function load({ fetch }): Promise<Recipes> {
    const res = await fetch('/recipes/all.json');
    return await res.json();
}
