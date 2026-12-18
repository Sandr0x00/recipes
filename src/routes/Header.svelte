<script lang="ts">
	import { resolve } from '$app/paths';

	export let title: string = '';
</script>

<header>
	<h1>
		<a href={resolve('/')}>
			<img class="logo" src="/logo.svg" alt="sandr0.xyz logo" />
			recipes
		</a>

		{#if title}
			/ {title}
		{/if}
	</h1>
</header>

<style>
	h1,
	.logo {
		font-size: 2rem;
		line-height: 3rem;
		vertical-align: middle;
	}
	h1 {
		padding: 0;
		margin: 2rem 0;
	}
	.logo {
		height: 3rem;
	}
</style>
