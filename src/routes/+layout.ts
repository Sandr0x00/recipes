// All pages are rendered to HTML at build time (adapter-static). Recipes that
// are not known at build time still work through the fallback page (404.html),
// which renders them in the browser.
export const prerender = true;
