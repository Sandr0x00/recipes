<script>
  import Loading from "$lib/Loading.svelte";
</script>

<div class="app">
  <main>
    <slot />
  </main>

  <footer>
    <p>
      made with <a href="https://svelte.dev/">svelte</a> by <a href="https://sandr0.xyz">sandr0</a>
    </p>
  </footer>
</div>

<style>
	:root {
		margin: 0;
		font-family: sans-serif;
		--background: #ddd;
		--text: #222;
		--highlight: #1a84ff;
	}

	@media (prefers-color-scheme: dark) {
		:root {
			--background: #222;
			--text: #fff;
			--highlight: #e9de3f;
		}
	}

	:root {
		background-color: var(--background);
		color: var(--text);
	}

	:global(
		a:hover,
		a:visited,
		a
	) {
		color: var(--text);
	}

	:global(body) {
		margin: 0;
		padding: 0 1em;
		height: 100vh;
	}
	.app {
		display: flex;
		flex-direction: column;
		justify-content: space-between;
		height: 100%;
	}
	main {
		flex: 1;
		display: flex;
		flex-direction: column;
	}

	footer {
		align-self: flex-end;
	}

	:global(.tag) {
		border: 2px solid var(--text);
		border-radius: 10px;
		background-color: inherit;
		line-height: 0;
		padding: 5px;
		cursor: pointer;
	}
	:global(.tag:hover) {
		border-color: var(--highlight);
	}

	:global(a) {
		text-decoration: none;
	}
	:global(a:hover) {
		color: var(--highlight);
	}

	:global(img) {
		display: inline-block;
	}
</style>
