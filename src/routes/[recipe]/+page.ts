// we don't need any JS on this page, though we'll load

import type { Recipe } from "./recipe";

// it in dev so that we get hot module replacement
export const ssr = false;

// since there's no dynamic data here, we can prerender
// it so that it gets served as a static asset in production
export const prerender = false;

export const trailingSlash = 'ignore';

export async function load({ fetch, params }): Promise<Recipe> {
    const data = await fetch(`/recipes/${params.recipe}/index.json`);
    return await data.json();
}
