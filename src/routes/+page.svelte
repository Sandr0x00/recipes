<script lang="ts">
	import { onMount } from 'svelte';
	import { resolve } from '$app/paths';
	import { translations } from './tags';
	import { clearFilter, filterClick, getFilteredData } from './filter';

    import Header from './Header.svelte';
    import type { Recipes } from './recipes';

	export let data: Recipes;

	let filter: string[] = [];

	// set filters from the URL (/?drink&meat) when the page is opened. Only in the
	// browser: the prerendered HTML is built without a query string.
	onMount(() => {
		filter = [...new URLSearchParams(window.location.search).keys()];
	});

	let filteredData: Recipes;
	$: {
		filteredData = getFilteredData(filter, data);
	}

	// let sortedTranslations = translations;
	let tagList = Object.keys(translations);
</script>

<svelte:head>
	<title>sandr0's recipes</title>
	<meta name="description" content="Collection of recipes sandr0 cooked along the way." />
	<link rel="icon" href="/icons/{tagList[Math.floor(Math.random() * tagList.length)]}.svg" />
</svelte:head>

<section>
	<Header />

	<div class="grid-tags nowrap">
		{#each Object.entries(translations) as [tag, translation] (tag)}
			<button
				id="tag_{tag}"
				class="tag {filter.includes(tag) ? 'selected' : ''}"
				on:click={() => filter = filterClick(filter, tag)}
				title="{translation}"
			>
				<img loading="eager" height="64" width="64" src="/icons/{tag}.svg" alt="{translation}" />
			</button>
		{/each}
		<button
			class="removeTags tag"
			title="Clear filters"
			on:click={() => filter = clearFilter()}
		>
			<!-- circle-xmark icon (Font Awesome Free, CC BY 4.0) -->
			<svg class="clear-icon" viewBox="0 0 512 512" aria-hidden="true" focusable="false">
				<path
					fill="currentColor"
					d="M256 512A256 256 0 1 0 256 0a256 256 0 1 0 0 512zM175 175c9.4-9.4 24.6-9.4 33.9 0l47 47 47-47c9.4-9.4 24.6-9.4 33.9 0s9.4 24.6 0 33.9l-47 47 47 47c9.4 9.4 9.4 24.6 0 33.9s-24.6 9.4-33.9 0l-47-47-47 47c-9.4 9.4-24.6 9.4-33.9 0s-9.4-24.6 0-33.9l47-47-47-47c-9.4-9.4-9.4-24.6 0-33.9z"
				/>
			</svg>
		</button>
	</div>

	<div class="recipes-grid">
		{#each Object.entries(filteredData) as [id, recipe] (id)}
			<a class="preview-container" href={resolve('/[recipe]', { recipe: id })}>
				<div id="{id}" class="preview-image">
					<img
						loading="lazy"
						src={recipe.image ? `/recipes/${id}/thumbnail_index.jpg` : '/icons/main.svg'}
						alt={recipe.name}
					/>
				</div>
				<div class="preview-name">{recipe.name}</div>
			</a>

		{/each}
	</div>
</section>

<style>
	/* same sizing as Font Awesome's .svg-inline--fa */
	.clear-icon {
		display: inline-block;
		height: 1em;
		overflow: visible;
		vertical-align: -0.125em;
	}


	section {
		display: flex;
		flex-direction: column;
	}

	.grid-tags {
		position: relative;
		margin-bottom: 10px;
		padding-bottom: 15px;
		display: flex;
		gap: 10px;
		overflow: scroll;
	}

	.recipes-grid {
		display: grid;
		grid-template-columns: 1fr 1fr;
		width: 100%;
		grid-gap: 15px;
	}

	/* Small devices (landscape phones, 576px and up) */
	@media (min-width: 576px) {
		.recipes-grid {
			grid-template-columns: repeat(4, 1fr);
		}
	}

	/* Medium devices (tablets, 768px and up) */
	@media (min-width: 768px) {
		.recipes-grid {
			grid-template-columns: repeat(4, 1fr);
		}
	}

	/* Large devices (desktops, 992px and up) */
	@media (min-width: 992px) {
		.recipes-grid {
			grid-template-columns: repeat(5, 1fr);
		}
	}

	/* Extra large devices (large desktops, 1200px and up) */
	@media (min-width: 1200px) {
		.recipes-grid {
			grid-template-columns: repeat(7, 1fr);
		}
	}

	@media (min-width: 1930px) {
		.recipes-grid {
			grid-template-columns: repeat(8, 1fr);
		}
	}

	@media (min-width: 2170px) {
		.recipes-grid {
			grid-template-columns: repeat(12, 1fr);
		}
	}

	@media (min-width: 3840px) {
		.recipes-grid {
			grid-template-columns: repeat(16, 1fr);
		}
	}


	.preview-container {
		text-align: center;
		position: relative;
		width: 100%;
		/* margin-bottom: 1rem; */
	}
	.preview-image {
		position: relative;
		overflow: hidden;
		border-radius: 10px;
		width: 100%;
	}
	.preview-image:after {
		content: "";
		display: block;
		padding-bottom: 150%;
	}
	.preview-image>img {
		position: absolute;
		left: 0;
		height: 100%;
		transition: all .5s;
		top: 50%;
		left: 50%;
		transform: translateY(-50%) translateX(-50%);
	}
	.preview-container:hover .preview-image>img {
		transform: translateY(-50%) translateX(-50%) scale(1.1);
	}
	.preview-name {
		margin: 1rem 0px;
		text-align: center;
		font-weight: bold;
		/* font-size: 1.5rem; */
	}

	.selected {
		background-color: var(--highlight);
	}

</style>
