import adapter from '@sveltejs/adapter-static';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vitest/config';

export default defineConfig({
	plugins: [
		sveltekit({
			// Consult https://kit.svelte.dev/docs/integrations#preprocessors
			// for more information about preprocessors
			preprocess: vitePreprocess(),

			// Static site for GitHub Pages: every page is prerendered to HTML at build time.
			// GitHub Pages serves 404.html for paths without a file (recipes added after the build).
			adapter: adapter({ fallback: '404.html' }),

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
		})
	],
	test: { include: ['src/**/*.{test,spec}.{js,ts}'] }
});
