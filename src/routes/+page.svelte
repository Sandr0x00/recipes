<script lang="ts">
	import { faTimesCircle } from '@fortawesome/free-solid-svg-icons';
	import { FontAwesomeIcon } from '@fortawesome/svelte-fontawesome';
	import { config } from '@fortawesome/fontawesome-svg-core';
	import { onMount } from 'svelte';
	import { translations } from './tags';
	import { clearFilter, filterClick, getFilteredData } from './filter';

	import '@fortawesome/fontawesome-svg-core/styles.css' // Import the CSS
    import Header from './Header.svelte';
    import type { Recipes } from './recipes';
	config.autoAddCss = false // Tell Font Awesome to skip adding the CSS automatically since it's being imported above

	export let data: Recipes;

	export let filter: string[] = [];

	// set filters when page is opened
	for (const f of new URLSearchParams(window.location.search)) {
		filter.push(f[0]);
	}
	filter = [...filter];

	export let filteredData: Recipes;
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
		{#each Object.entries(translations) as [tag, translation]}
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
			on:click={() => filter = clearFilter()}
		>
			<FontAwesomeIcon icon={faTimesCircle} />
		</button>
	</div>

	<div class="recipes-grid">
		{#each Object.entries(filteredData) as [id, recipe]}
			<a class="preview-container" href="/{id}">
				<div id="{id}" class="preview-image">
					<img
						loading="lazy"
						src="/recipes/{id}/placeholder_index.jpg"
						srcset="/recipes/{id}/thumbnail_index.jpg"
						on:error={function() {
							this.srcset = '/icons/main.svg'
						}}
						alt={recipe.name}
					/>
				</div>
				<div class="preview-name">{recipe.name}</div>
			</a>

		{/each}
	</div>
</section>

<style>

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
