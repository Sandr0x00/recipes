import adapter from '@sveltejs/adapter-static';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';

/** @type {import('@sveltejs/kit').Config} */
const config = {
	// Consult https://kit.svelte.dev/docs/integrations#preprocessors
	// for more information about preprocessors
	preprocess: vitePreprocess(),

	kit: {
		// Static site for GitHub Pages. The app renders in the browser (ssr = false),
		// GitHub Pages serves 404.html for every path without a file, e.g. /bolognese.
		adapter: adapter({
			fallback: '404.html'
		}),
		prerender: {
			// Broken links fail the build, except missing tag icons: some tags have no
			// icon in pixelart.png yet (see the skipped icon test in src/routes/tags.test.ts).
			handleHttpError: ({ path, referrer, message }) => {
				if (path.startsWith('/icons/')) {
					console.warn(`warning: missing tag icon ${path} (linked from ${referrer})`);
					return;
				}
				throw new Error(message);
			}
		}
	}
};

export default config;
