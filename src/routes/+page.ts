// since there's no dynamic data here, we can prerender
// it so that it gets served as a static asset in production
export const prerender = false;

export const ssr = false;

/** @type {import('./$types').PageLoad} */
export async function load({ fetch }) {
    const res = await fetch('/recipes/all.json');
    console.log(res);
    return await res.json();
}
