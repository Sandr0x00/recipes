<script lang="ts">
	import { FontAwesomeIcon } from "@fortawesome/svelte-fontawesome";
	import { translations } from "../tags";
	import Header from "../Header.svelte";
	import { goto } from "$app/navigation";
	import type { Recipe } from "./recipe";
    import * as basicLightbox from 'basiclightbox';
	import './lightbox.css';

	export let data: Recipe;

	let compact: boolean;

    window.lightbox = (src: string) => {
        basicLightbox.create(`
        <img src="${src}">
        `).show();
    }
</script>

<svelte:head>
	<title>{data.title} | sandr0s recipes</title>
	<meta name="description" content="About this app" />
	<link rel="icon" href="/icons/{data.tags[0]}.svg" />
</svelte:head>

<Header title={data.title} />

<div class="container" id="recipe">

	{#if data.image}
		<div class="main-image">
			<img
				loading="lazy"
				src="/recipes/{data.id}/placeholder_index.jpg"
				srcset="/recipes/{data.id}/index.jpg"
				alt="{data.title}"
				on:click={() => window.lightbox(`/recipes/${data.id}/index.jpg`)}
			/>
		</div>
	{/if}

	<div class="column">
		{#if data.servings}
			<div class="servings">
				<strong>Servings:</strong> {data.servings}
			</div>
		{/if}
		<div class="prep">
			{@html data.prep}
		</div>
		<div class="tags">
			{#each [...data.tags] as tag}
				<button
					class="tag"
					on:click={() => goto('/?' + tag)}
					id="tag_{tag}"
					title="{translations[tag]}"
				>
					<img height="64px" width="64px" alt="{translations[tag]}" src="icons/{tag}.svg" />
				</button>
			{/each}
		</div>
	</div>

</div>

<style>
	.container {
		flex: 1;
		display: flex;
		flex-direction: column;
		width: 100%;
	}

	@media (min-width: 576px) {
		.container {
			flex-direction: row;
			gap: 1em;
		}
	}

	.column {
		display: flex;
		flex-direction: column;
		justify-content: space-between;
		width: 100%;
	}

	.tags {
		align-self: flex-end;
		display: flex;
		gap: 10px;
	}

	.servings {
		margin-bottom: 16px;
	}

	/* remove margin of first element */
	:global(.prep p:first-child) {
		margin-top: 0 !important;
	}

	.main-image img {
		border-radius: 10px;
		max-width: 100%;
		min-height: 300px;
		max-height: calc(100vh - 10rem);
	}

	@media (min-width: 576px) {
		.main-image img {
			max-width: 50vw;
		}
	}

	:global(img.lightbox) {
		max-width: 100%;
		width: 20rem;
		height: 20rem;
		object-fit: cover;
	}

	:global(picture) {
		border: 1px solid #fff;
		border-radius: 4px;
		display: inline-flex;
		/* align-items: center; */
	}
	:global(img.pictogram) {
		height: 1em;
	}
</style>