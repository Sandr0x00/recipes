// Prerendered as the app shell (index.html), because ssr is off. Without it,
// GitHub Pages would serve the start page through 404.html with status 404.
export const prerender = true;

export const ssr = false;

/** @type {import('./$types').PageLoad} */
export async function load({ fetch }) {
    const res = await fetch('/recipes/all.json');
    console.log(res);
    return await res.json();
}
