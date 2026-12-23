<script lang="ts">
import { onMount, tick } from "svelte";
import Icon from "@/components/atoms/Icon/Icon.svelte";
import navigation from "@/config/overrides/navBarConfig";
import type { NavBarLink } from "@/types/navBarConfig";
import { escapeRegExp, fetchAllPostMeta, searchLocalMeta } from "@/utils/local-search-utils";
import { createNavbarSearch } from "@/utils/navbar-search";
import { navigateToPage } from "@/utils/navigation-utils";
import { url, getPostUrlBySlug, getSearchUrl } from "@/utils/url-utils";

type Row = { title: string; href: string; note: string; icon: string };
const paths: Record<string, string> = {
	article: "M5 3h10l4 4v14H5z M14 3v5h5 M9 12h6 M9 16h4",
	archive: "M3 4h18v4H3z M5 8v12h14V8 M10 12h4",
	music: "M9 17V5l11-2v12 M9 17a3.5 3 0 1 1-7 0 3.5 3 0 1 1 7 0 M20 15a3.5 3 0 1 1-7 0 3.5 3 0 1 1 7 0",
	dynamic: "M3 12h5l3-8 4 16 2-8h4",
	albums: "M3 4h18v16H3z M3 16l5-5 4 4 3-3 6 6 M16 8a1 1 0 1 0 2 0 1 1 0 1 0-2 0",
	projects: "M2 7V5h7l2 2h11v12H2z M2 10h20",
	booknav: "M6 3h12v18l-6-4-6 4z",
	about: "M8 7a4 4 0 1 0 8 0 4 4 0 1 0-8 0 M4 21a8 7 0 0 1 16 0",
	page: "M4 4h16v16H4z M4 9h16 M10 9v11",
	search: "M3 10a7 7 0 1 0 14 0 7 7 0 1 0-14 0 M15 15l6 6",
	enter: "M20 5v7a3 3 0 0 1-3 3H4m5-5-5 5 5 5",
};
const pages: Row[] = (navigation.links as NavBarLink[]).flatMap(group =>
	(group.children ?? [group]).filter(link => !link.external && link.url.startsWith("/"))
		.map(link => ({
			title: link.name, href: url(link.url), note: group.children ? group.name : "导航",
			icon: link.url.split("/")[1] || "page",
		})),
);
const quickLinks = ["archive", "music", "dynamic", "albums", "projects", "booknav", "about", "tags"]
	.flatMap(key => pages.filter(p => p.icon === key));
const session = createNavbarSearch(
	() => window.__pagefindLoaded ? window.pagefind : undefined, searchLocalMeta,
);

let dialog: HTMLDialogElement;
let input: HTMLInputElement;
let list: HTMLDivElement;
let recent: Row[] = [];
let matches: Row[] = [];
let query = "";
let active = 0;
let searching = false;
let opened = false;
let pendingOpen = false;
$: highlight = query.trim() ? new RegExp("(" + escapeRegExp(query.trim()) + ")", "gi") : null;
$: rows = query.trim() ? matches : [...recent, ...quickLinks].slice(0, 8);

function sizeForKeyboard() {
	const height = window.visualViewport?.height ?? window.innerHeight;
	dialog.style.setProperty("--visible-height", height + "px");
}

function isSearchPage() {
	return !!document.querySelector("[data-site-search-page]");
}

function syncRoute() {
	if (!isSearchPage()) {
		closeSearch();
		return;
	}
	openSearch();
}

function openSearch() {
	if (dialog.open) return;
	sizeForKeyboard();
	dialog.showModal();
	opened = true;
	if (isSearchPage()) search(new URLSearchParams(location.search).get("q") ?? "");
	input.focus({ preventScroll: true });
}

function closeSearch() {
	if (!opened) return;
	opened = false;
	session.cancel();
	pendingOpen = searching = false;
	query = "";
	active = 0;
	matches = [];
	dialog.close();
}

function visit(row?: Row) {
	if (!row) return;
	closeSearch();
	navigateToPage(row.href);
}

// Keep the first match in view even when a long excerpt has to be truncated.
function excerpt(raw: string, term: string) {
	const plain = raw.replace(/<[^>]*>/g, "").trim();
	const start = plain.toLowerCase().indexOf(term.toLowerCase());
	return start > 4 ? "…" + plain.slice(start - 3) : plain;
}

function search(value: string) {
	query = value;
	if (isSearchPage()) {
		const target = new URL(location.href);
		if (value) target.searchParams.set("q", value);
		else target.searchParams.delete("q");
		if (target.href !== location.href) {
			// Swup restores state.url when the reader returns from an article.
			const path = target.pathname + target.search + target.hash;
			history.replaceState({ ...history.state, url: path }, "", path);
		}
	}
	const term = value.trim();
	session.cancel();
	pendingOpen = false;
	searching = !!term;
	active = 0;
	list.scrollTop = 0;
	const direct = pages.filter(p => term && p.title.toLowerCase().includes(term.toLowerCase()));
	matches = direct;
	if (!term) return;
	session.search(term, outcome => {
		searching = false;
		const found = outcome.ok ? outcome.value : [];
		const results = found.flatMap(item => {
			const link = new URL(item.url, location.href);
			if (link.origin !== location.origin) return [];
			const href = link.pathname.startsWith(import.meta.env.BASE_URL)
				? link.pathname : url(link.pathname);
			if (direct.some(p => p.href === href)) return [];
			const page = pages.find(p => p.href === href);
			return [{
				title: item.meta.title.replace(/<\/?mark>/gi, ""),
				href, icon: page?.icon ?? "article",
				note: excerpt(item.excerpt || "", term) || page?.note || "文章",
			}];
		});
		const more = !isSearchPage() && results.length > 5;
		matches = [...direct, ...(more ? results.slice(0, 5) : results)];
		if (more) {
			matches.push({ title: "查看全部结果", href: getSearchUrl(term), icon: "search", note: "全文搜索" });
		}
		if (pendingOpen) visit(matches[0]);
		pendingOpen = false;
	});
}

async function keys(event: KeyboardEvent) {
	if (event.isComposing || event.keyCode === 229) return;
	if (event.key === "Enter") {
		event.preventDefault();
		if (!rows.length && searching) pendingOpen = true;
		else visit(rows[active]);
		return;
	}
	if (!rows.length || !["ArrowDown", "ArrowUp"].includes(event.key)) return;
	event.preventDefault();
	active = (active + (event.key === "ArrowDown" ? 1 : -1) + rows.length) % rows.length;
	await tick();
	list.children[active]?.scrollIntoView({ block: "nearest" });
}

onMount(() => {
	fetchAllPostMeta().then(posts => {
		recent = posts.filter(p => !p.password).sort((a, b) => b.published - a.published)
			.slice(0, 3).map(p => ({
				title: p.title, href: getPostUrlBySlug(p.id), note: "近期文章", icon: "article",
			}));
	});
	const controller = new AbortController();
	const { signal } = controller;
	window.visualViewport?.addEventListener("resize", sizeForKeyboard, { signal });
	dialog.addEventListener("click", e => { if (e.target === dialog) closeSearch(); }, { signal });
	dialog.addEventListener("cancel", e => { e.preventDefault(); closeSearch(); }, { signal });
	document.addEventListener("keydown", e => {
		if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k" && !e.isComposing) {
			e.preventDefault();
			if (!e.repeat) opened ? closeSearch() : openSearch();
		}
	}, { signal });
	document.addEventListener("pagefindready", () => {
		if (opened && query.trim() && !pendingOpen) search(query);
	}, { signal });
	document.addEventListener("click", event => {
		if (event.target instanceof Element && event.target.closest("[data-open-search]")) openSearch();
	}, { signal });
	document.addEventListener("astro:page-load", syncRoute, { signal });
	syncRoute();
	return () => { controller.abort(); closeSearch(); };
});
</script>

<button id="search-switch" class="btn-plain scale-animation rounded-lg w-9 h-9 md:w-11 md:h-11"
	aria-label="搜索" aria-haspopup="dialog" aria-controls="site-search" aria-expanded={opened}
	title="搜索 (⌘ / Ctrl + K)" on:click={openSearch}>
	<Icon icon="material-symbols:search" class="text-[1.25rem]" />
</button>

<dialog id="site-search" aria-label="站内搜索" bind:this={dialog}>
	<div class="palette">
		<div class="entry">
			<svg viewBox="0 0 24 24" aria-hidden="true"><path d={paths.search}/></svg>
			<input bind:this={input} value={query} type="text" inputmode="search" enterkeyhint="search"
				autocomplete="off" spellcheck="false" aria-label="搜索文章和页面"
				placeholder="搜索文章、标签或站内页面" role="combobox" aria-autocomplete="list"
				aria-expanded="true" aria-controls="search-options"
				aria-activedescendant={rows[active] ? "search-row-" + active : undefined}
				on:input={e => search(e.currentTarget.value)} on:keydown={keys} />
			<button class="escape" aria-label="关闭搜索" on:click={closeSearch}>Esc</button>
		</div>
		<div class="results" role="listbox" id="search-options" aria-label="搜索结果" bind:this={list}>
			{#each rows as row, index}
				<button role="option" id={"search-row-" + index} aria-selected={index === active}
					tabindex="-1" class="result" on:pointermove={() => active = index}
					on:click={() => visit(row)}>
					<svg viewBox="0 0 24 24" aria-hidden="true"><path d={paths[row.icon] ?? paths.page}/></svg>
					<span class="label">{row.title}</span>
					<span class="detail">
						{#if highlight}
							{#each row.note.split(highlight) as part, i}
								{#if i % 2}<mark>{part}</mark>{:else}{part}{/if}
							{/each}
						{:else}
							{row.note}
						{/if}
					</span>
					{#if active === index}
						<svg viewBox="0 0 24 24" aria-hidden="true" class="return"><path d={paths.enter}/></svg>
					{/if}
				</button>
			{/each}
		</div>
		{#if !rows.length}
			<p role="status">{searching ? "正在搜索…" : "没有找到匹配的文章或页面"}</p>
		{/if}
		<div class="hints">
			<span>↑ ↓</span> 选择
			<svg viewBox="0 0 24 24" aria-hidden="true"><path d={paths.enter}/></svg> 打开
		</div>
	</div>
</dialog>

<style>
	:global(html:has(#site-search[open])) { overflow: hidden; }
	dialog {
		--ink: var(--deep-text);
		--paper: var(--card-bg);
		--muted-ink: color-mix(in oklch, var(--ink) 72%, var(--paper));
		--tint: color-mix(in oklch, var(--primary) 15%, var(--paper));
		--accent: color-mix(in oklch, var(--primary) 49%, var(--ink));
		--edge: color-mix(in oklch, var(--ink) 13%, var(--paper));
		position: fixed;
		inset: 0;
		width: min(36rem, calc(100vw - 2rem));
		max-width: none;
		max-height: none;
		/* Keep the input at the same height while the list changes. */
		margin: max(1rem, calc(50dvh - 15.3rem)) auto auto;
		padding: 0;
		border: 1px solid var(--edge);
		border-radius: 1.8rem;
		overflow: hidden;
		color: var(--ink);
		background: var(--paper);
		box-shadow: 0 1.5rem 5rem rgb(0 0 0 / 25%), 0 0 0 1px var(--edge);
		text-align: left;
		font-weight: 400;
	}
	:global(html.dark) dialog, :global(html:has(.music-visualizer-page)) dialog {
		--ink: oklch(0.95 0.01 var(--hue));
	}
	:global(html:has(.music-visualizer-page)) dialog {
		--paper: oklch(0.23 0.015 var(--hue));
	}
	dialog::backdrop {
		background: rgb(12 12 16 / 38%);
		backdrop-filter: blur(5px);
		-webkit-backdrop-filter: blur(5px);
	}
	.palette {
		display: flex;
		flex-direction: column;
		max-height: min(30.6rem, calc(var(--visible-height, 100dvh) - 2.2rem));
	}
	.entry, .result, .hints { display: flex; align-items: center; }
	svg {
		width: 1.16rem;
		height: 1.16rem;
		flex: none;
		fill: none;
		stroke: currentColor;
		stroke-width: 1.7;
		stroke-linecap: round;
		stroke-linejoin: round;
	}
	.entry {
		flex: none;
		gap: .8rem;
		padding: 0 1.2rem;
		height: 4rem;
		border-bottom: 1px solid var(--edge);
		color: var(--muted-ink);
	}
	.entry svg { width: 1.35rem; height: 1.35rem; }
	input {
		flex: 1;
		min-width: 0;
		height: 100%;
		border: 0;
		outline: none;
		background: transparent;
		color: var(--ink);
		caret-color: var(--primary);
		font-size: 1rem;
	}
	input::placeholder { color: var(--muted-ink); opacity: .85; }
	.escape {
		border: 1px solid var(--edge);
		border-radius: .38rem;
		padding: .1rem .38rem;
		color: var(--muted-ink);
		font-size: .78rem;
		line-height: 1.3;
	}
	.escape:hover, .escape:focus-visible { background: var(--tint); color: var(--accent); }
	.results { padding: .55rem; overflow-y: auto; overscroll-behavior: contain; }
	.results:empty { padding: 0; }
	.result {
		width: 100%;
		height: 2.85rem;
		gap: .8rem;
		padding: 0 1.1rem;
		font-size: .94rem;
		border-radius: .8rem;
		text-align: left;
	}
	.label, .detail { overflow: hidden; white-space: nowrap; text-overflow: ellipsis; }
	.label { flex: 1; }
	.detail { max-width: 42%; font-size: .84rem; color: var(--muted-ink); }
	.detail mark { color: var(--accent); font-weight: 650; background: transparent; }
	.result[aria-selected="true"] { background: var(--tint); color: var(--accent); }
	.result[aria-selected="true"] .detail { color: inherit; }
	.return { width: 1rem; }
	p { padding: 2.4rem 1rem; text-align: center; color: var(--muted-ink); font-size: .9rem; }
	.hints {
		flex: none;
		gap: .42rem;
		padding: 0 1.25rem;
		height: 2.55rem;
		border-top: 1px solid var(--edge);
		color: var(--muted-ink);
		font-size: .8rem;
	}
	.hints span { font-size: 1rem; }
	.hints svg { width: .96rem; margin-left: .45rem; }
	@media (max-width: 640px) {
		dialog { border-radius: 1.25rem; margin-top: max(7dvh, env(safe-area-inset-top)); }
		.palette { max-height: min(78dvh, calc(var(--visible-height, 100dvh) - 7dvh - 1rem)); }
		input { font-size: max(16px, 1rem); }
		.entry { height: 3.5rem; padding: 0 .85rem; gap: .55rem; }
		.results { padding: .4rem; }
		.result { height: max(44px, 2.85rem); padding: 0 .55rem; gap: .56rem; font-size: .9rem; }
		.detail { max-width: 27%; font-size: .78rem; }
		.escape { min-height: 1.85rem; }
		.hints { display: none; }
	}
</style>
