export const prerender = false;

// The whole site renders in the browser (single-page app). Setting this on the
// root layout also applies to error pages (e.g. 404s), which otherwise fail
// with a 500 because no page component exists in the server build.
export const ssr = false;
