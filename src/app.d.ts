// See https://kit.svelte.dev/docs/types#app
// for information about these interfaces
declare global {
	namespace App {
		// interface Error {}
		// interface Locals {}
		// interface PageData {}
		// interface Platform {}
	}

	interface Window {
		/** Opens an image in the lightbox; set by the recipe page, used by step images. */
		lightbox: (src: string) => void;
	}
}

export {};
