# AstroPaper (`astro-paper`)

Written by `python tests/references/case_pages.py` from the references in `examples/astro-paper/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/satnaing/astro-paper |
| commit | 4bc2dafac5405c6c4f06d1daba275e836e656097 |
| licence | MIT |
| why | static Astro blog with one manifest: few frameworks, no infrastructure, two services named only in the Astro configuration |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 30 |
| flows | 24 |
| flow steps | 82 |
| modules | 1 |
| entry points | 90 |
| routes joined to callers | 29 |
| external calls | 2 |
| stores | 7 |
| declared commands | 13 |
| proposed commands | 1 |
| environment variables | 1 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | family | role | mode | registry |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AstroPaper | altro |  |  |  | A static blog theme made with Astro: a site of Markdown posts with lists, tags, an archive, search, an RSS feed and Open Graph images, built once and served as static files. | . | `[{"at": "package.json:2", "has": "\"name\": \"astro-paper-v6\""}, {"at": "astro-paper.config.ts:6", "has": "title: \"AstroPaper\""}]` |  |  |  |  |  |  |
| Blog site | applicazione |  | AstroPaper | Browser | The site the reader opens: the Astro pages, the common layout, the components, the browser scripts, the styles, the interface strings and the theme's configuration. | src/pages, src/layouts, src/components, src/custom, src/scripts, src/styles, src/i18n, src/utils, src/assets, src/types, src/config.ts, src/remark-collapse.d.ts, astro.config.ts, astro-paper.config.ts, copy-pagefind.mjs, public | `[{"at": "astro.config.ts:25", "has": "export default defineConfig({"}, {"at": "package.json:9", "has": "\"dev\": \"astro dev\""}]` |  |  |  |  |  |  |
| Nginx container | servizio o API |  | AstroPaper |  | The production Docker image: a Node stage builds the site, the final Nginx stage serves the dist folder on port 80. | Dockerfile, .dockerignore | `[{"at": "Dockerfile:15", "has": "FROM nginx:mainline-alpine-slim AS runtime"}, {"at": "Dockerfile:16", "has": "COPY --from=base /app/dist /usr/share/nginx/html"}]` |  |  |  |  |  |  |
| Page layout | funzionalità |  | Blog site | Browser | The frame common to every page: the head with the SEO, Open Graph and verification meta tags and the font, the header with the menu and the theme button, the breadcrumb, the footer with the social links, and the theme script. | src/layouts/Layout.astro, src/components/Header.astro, src/components/Footer.astro, src/components/Breadcrumb.astro, src/components/Socials.astro, src/scripts/theme.ts, src/custom/Head.astro, src/custom/BodyEnd.astro, src/styles | `[{"at": "src/layouts/Layout.astro:115", "has": "<ClientRouter />"}, {"at": "src/components/Header.astro:150", "has": "id=\"theme-btn\""}]` |  |  |  |  |  |  |
| Home | schermata |  | Blog site | Browser | The first page: the introduction, the links to the RSS feed and to the socials, the featured posts, the recent posts and the All Posts button. | src/pages/index.astro | `[{"at": "src/pages/index.astro:23", "has": "const featuredPosts = sortedPosts.filter(({ data }) => data.featured);"}]` | GET / |  |  |  |  |  |
| Posts | schermata |  | Blog site | Browser | The list of all the posts, newest first, split into pages with Prev and Next. | src/pages/posts/[...page].astro, src/components/Card.astro, src/components/Pagination.astro | `[{"at": "src/pages/posts/[...page].astro:17", "has": "paginate(getSortedPosts(posts), { pageSize: config.posts.perPage })"}]` | GET /posts/[...page] |  |  |  |  |  |
| Post page | schermata |  | Blog site | Browser | The page of one post: title, date, text, table of contents, tags, share and edit links, previous and next post, the Go back button, a progress bar, copy buttons on code and a zoom on images. | src/pages/posts/[...slug]/index.astro, src/pages/posts/[...slug]/_components, src/layouts/PostLayout.astro, src/custom/PostEnd.astro, src/components/Datetime.astro | `[{"at": "src/pages/posts/[...slug]/index.astro:26", "has": "params: { slug: getPostSlug(post.id, post.filePath) }"}]` | GET /posts/[...slug] |  |  |  |  |  |
| Tags | schermata |  | Blog site | Browser | The list of all the tags the posts use. | src/pages/tags/index.astro, src/components/Tag.astro | `[{"at": "src/pages/tags/index.astro:14", "has": "const tags = getUniqueTags(posts);"}]` | GET /tags |  |  |  |  |  |
| Tag | schermata |  | Blog site | Browser | The posts that carry one tag, split into pages. | src/pages/tags/[tag]/[...page].astro | `[{"at": "src/pages/tags/[tag]/[...page].astro:27", "has": "params: { tag },"}]` | GET /tags/[tag]/[...page] |  |  |  |  |  |
| About | schermata |  | Blog site | Browser | The presentation page, written in the about entry of the pages collection. | src/pages/about.astro | `[{"at": "src/pages/about.astro:10", "has": "getEntry(\"pages\", \"about\")"}]` | GET /about |  |  |  |  |  |
| Archives | schermata |  | Blog site | Browser | The archive of the posts grouped by year and by month; with showArchives off it answers with the 404 page. | src/pages/archives | `[{"at": "src/pages/archives/index.astro:52", "has": "getPostsByGroupCondition(filteredPosts, post =>"}]` | GET /archives |  |  |  |  |  |
| Search | schermata |  | Blog site | Browser | The search over the posts with Pagefind's interface, which reads the static index; the searched term stays in the q parameter of the address. | src/pages/search.astro | `[{"at": "src/pages/search.astro:77", "has": "new PagefindUI({"}]` | GET /search |  |  |  |  |  |
| 404 Not Found | schermata |  | Blog site | Browser | The page shown for an address that does not exist, with the link back to Home. | src/pages/404.astro | `[{"at": "src/pages/404.astro:24", "has": "{t.notFound.message}"}]` | GET /404 |  |  |  |  |  |
| RSS feed | servizio o API |  | Blog site |  | The file rss.xml with the title, description, date and link of every published post. | src/pages/rss.xml.ts | `[{"at": "src/pages/rss.xml.ts:11", "has": "return rss({"}]` | GET /rss.xml |  |  |  |  |  |
| Open Graph images | servizio o API |  | Blog site |  | The 1200×630 PNG images for link previews: one of the site and one for each post without an image of its own, drawn with Satori and converted with Sharp. | src/pages/og.png.ts, src/pages/posts/[...slug]/index.png.ts, src/utils/getFontPathByWeight.ts, src/utils/resolveDefaultOgImagePath.ts | `[{"at": "src/pages/og.png.ts:26", "has": "const svg = await satori("}, {"at": "src/pages/posts/[...slug]/index.png.ts:26", "has": "export const GET: APIRoute"}]` | GET /og.png, GET /posts/[...slug]/index.png |  |  |  |  |  |
| Robots and sitemap | servizio o API |  | Blog site |  | The file robots.txt, which points at the sitemap, and the sitemap that the integration @astrojs/sitemap writes in the build. | src/pages/robots.txt.ts | `[{"at": "src/pages/robots.txt.ts:11", "has": "new URL(\"sitemap-index.xml\", site)"}, {"at": "astro.config.ts:29", "has": "sitemap({"}]` | GET /robots.txt, GET /sitemap-index.xml |  |  |  |  |  |
| Theme | entità |  | Blog site | Browser | The reader's choice between the light and the dark theme, kept in the browser's localStorage under the key theme. | store:localStorage/theme, src/scripts/theme.ts | `[{"at": "src/scripts/theme.ts:19", "has": "localStorage.setItem(THEME_KEY, themeValue);"}]` |  |  |  |  |  |  |
| Back address | entità |  | Blog site | Browser | The address of the page the reader came from, kept in sessionStorage under the key backUrl for the Go back button of a post. | store:sessionStorage/backUrl, src/components/Main.astro, src/pages/posts/[...slug]/_components/BackButton.astro | `[{"at": "src/components/Main.astro:35", "has": "sessionStorage.setItem(\"backUrl\", backUrl);"}, {"at": "src/pages/posts/[...slug]/_components/BackButton.astro:32", "has": "sessionStorage.getItem(\"backUrl\")"}]` |  |  |  |  |  |  |
| Content | filesystem |  | Blog site |  | The content folder that Astro reads as collections: the Markdown and MDX files of the posts and of the pages, with the schema of their frontmatter. | src/content, src/content.config.ts | `[{"at": "src/content.config.ts:42", "has": "export const collections = { posts, pages };"}]` |  |  |  |  |  |  |
| Post | entità |  | Content | Content | An article of the blog: a Markdown or MDX file with author, publication and modification dates, title, description, tags, featured, draft, image and timezone. | src/content/posts, src/content.config.ts::posts, store:content/posts | `[{"at": "src/content.config.ts:8", "has": "const posts = defineCollection({"}, {"at": "src/content.config.ts:9", "has": "glob({ pattern: \"**/[^_]*.{md,mdx}\", base: `./${BLOG_PATH}` })"}]` |  |  |  |  |  |  |
| Page | entità |  | Content | Content | A text page outside the blog (today only about): a Markdown or MDX file with a title and a description. | src/content/pages, src/content.config.ts::pages, store:content/pages | `[{"at": "src/content.config.ts:32", "has": "const pages = defineCollection({"}]` |  |  |  |  |  |  |
| Generated site | filesystem | external |  |  | The dist folder the build writes: the HTML pages, the feed, the images and Pagefind's index. It is not in the repository. |  | `[{"at": "package.json:10", "has": "pagefind --site dist"}, {"at": ".gitignore:2", "has": "dist/"}]` |  | package.json:10, Dockerfile:16, .gitignore:2 |  |  |  |  |
| Search index | filesystem | external |  |  | The static index Pagefind writes in dist/pagefind and the build copies to public/pagefind; the Search page loads it in the browser. It is not in the repository. |  | `[{"at": "copy-pagefind.mjs:7", "has": "cpSync(\"dist/pagefind\", \"public/pagefind\""}, {"at": "src/pages/search.astro:25", "has": "getAssetPath(\"pagefind/\")"}]` |  | copy-pagefind.mjs:7, package.json:10, .gitignore:27 |  |  |  |  |
| Browser | dispositivo | external |  |  | The reader's browser, on a computer or a phone, where the pages and their scripts run. |  | `[{"at": "src/layouts/Layout.astro:39", "has": "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />"}]` |  | src/layouts/Layout.astro:39, astro.config.ts:25 |  |  |  |  |
| Reader | attore | external |  |  | Who visits the blog: browses, searches, reads and shares the posts. |  | `[{"at": "src/components/Header.astro:79", "has": "href={getRelativeLocaleUrl(locale, \"posts\")}"}]` |  | src/components/Header.astro:79, src/pages/posts/[...slug]/_components/ShareLinks.astro:40 |  |  |  |  |
| Author | attore | external |  |  | Who keeps the blog: writes the posts as files, sets astro-paper.config.ts and runs the build or the development server. |  | `[{"at": "astro-paper.config.ts:3", "has": "export default defineAstroPaperConfig({"}, {"at": "src/content.config.ts:12", "has": "author: z.string().default(config.site.author)"}]` |  | src/content.config.ts:9, astro-paper.config.ts:3, package.json:10 |  |  |  |  |
| Google Fonts | servizio o API | external |  |  | The service Astro takes the typeface Google Sans Code from, used in the pages and in the Open Graph images. |  | `[{"at": "astro.config.ts:73", "has": "provider: fontProviders.google(),"}, {"at": "astro.config.ts:71", "has": "name: \"Google Sans Code\""}]` |  | astro.config.ts:73 | provider | source of the typeface | font provider declared in Astro's configuration |  |
| Google Search Console | servizio o API | external |  |  | Google's service for site owners: it recognises the site by the meta tag google-site-verification. |  | `[{"at": "src/layouts/Layout.astro:91", "has": "name=\"google-site-verification\""}, {"at": "src/types/config.ts:20", "has": "Google Search Console verification meta tag value"}, {"at": "astro.config.ts:82", "has": "PUBLIC_GOOGLE_SITE_VERIFICATION: envField.string({"}]` |  | astro.config.ts:82, src/layouts/Layout.astro:91, src/types/config.ts:20 | piattaforma di integrazione | verification of the site's ownership | verification meta tag in the head of every page |  |
| Github Actions | servizio o API | external |  |  | Runs the CI workflow: lint, format check and build at every pull request. |  | `[{"at": ".github/workflows/ci.yml:7", "has": "pull_request:"}, {"at": ".github/workflows/ci.yml:18", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/ci.yml | provider | continuous integration | workflow started by pull requests | github.actions |
| Dependabot | servizio o API | external |  |  | Opens pull requests with the new versions of the npm packages, every week, and of the GitHub Actions, every month. |  | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: npm"}, {"at": ".github/dependabot.yml:19", "has": "package-ecosystem: github-actions"}]` |  | .github/dependabot.yml | provider | update of the dependencies | pull requests opened on a schedule | dependabot |

## 4. Flows

### Reading of a post

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Home, Posts, Post page, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | click on the title of a post in Home or in Posts, or on the previous or next post |

**Effects**

| node | what |
| --- | --- |
| Post page | the post shown with its title, date, text, table of contents and tags |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Home | click on the title of a featured or recent post | attiva | src/pages/index.astro:97 | <Card variant="h3" {...data} /> |
| 2 | Post | Home | featured posts and recent posts | legge | src/pages/index.astro:21 | await getCollection("posts") |
| 3 | Home | Post page | address of the post | chiama | src/components/Card.astro:18 | href={getPostUrl(id, filePath, Astro.currentLocale)} |
| 4 | Reader | Posts | click on the title of a post of the list | attiva | src/pages/posts/[...page].astro:33 | {page.data.map(data => <Card {...data} />)} |
| 5 | Posts | Post page | address of the post | chiama | src/components/Card.astro:18 | href={getPostUrl(id, filePath, Astro.currentLocale)} |
| 6 | Post | Post page | text, headings and metadata of the post | legge | src/pages/posts/[...slug]/index.astro:79 | await render(post) |
| 7 | Reader | Post page | click on the previous or the next post | attiva | src/pages/posts/[...slug]/_components/AdjacentPostNav.astro:28 | href={getPostUrl(prevPost.id, prevPost.filePath, locale)} |

### Browsing of the post list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Page layout, Home, Posts, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | click on Posts in the menu, on All Posts in Home, on Prev or Next |

**Effects**

| node | what |
| --- | --- |
| Posts | one page of the list of posts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page layout | click on Posts in the menu | attiva | src/components/Header.astro:79 | href={getRelativeLocaleUrl(locale, "posts")} |
| 2 | Page layout | Posts | address of the list | chiama | src/components/Header.astro:79 | getRelativeLocaleUrl(locale, "posts") |
| 3 | Reader | Home | click on All Posts | attiva | src/pages/index.astro:120 | <LinkButton href={getRelativeLocaleUrl(locale, "posts")}> |
| 4 | Home | Posts | address of the list | chiama | src/pages/index.astro:120 | getRelativeLocaleUrl(locale, "posts") |
| 5 | Post | Posts | posts that are not drafts, sorted by date, one page at a time | legge | src/pages/posts/[...page].astro:16 | await getCollection("posts", ({ data }) => !data.draft) |
| 6 | Reader | Posts | click on Prev or Next | attiva | src/components/Pagination.astro:37 | href={page.url.next as string} |

### Browsing of posts by tag

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Page layout, Tags, Tag, Post page, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | click on Tags in the menu or on a tag |

**Effects**

| node | what |
| --- | --- |
| Tag | the posts of the chosen tag |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page layout | click on Tags in the menu | attiva | src/components/Header.astro:87 | href={getRelativeLocaleUrl(locale, "tags")} |
| 2 | Page layout | Tags | address of the list of tags | chiama | src/components/Header.astro:87 | getRelativeLocaleUrl(locale, "tags") |
| 3 | Post | Tags | tags of the published posts, without duplicates | legge | src/pages/tags/index.astro:13 | await getCollection("posts", ({ data }) => !data.draft) |
| 4 | Reader | Tags | click on a tag | attiva | src/pages/tags/index.astro:27 | <Tag {tag} {tagName} /> |
| 5 | Tags | Tag | slug of the tag | chiama | src/components/Tag.astro:19 | tags/${tag}/ |
| 6 | Reader | Post page | click on a tag below the post | attiva | src/pages/posts/[...slug]/index.astro:164 | <Tag tag={slugifyStr(tag)} tagName={tag} size="sm" /> |
| 7 | Post page | Tag | slug of the tag | chiama | src/components/Tag.astro:19 | tags/${tag}/ |
| 8 | Post | Tag | posts that carry the tag | legge | src/pages/tags/[tag]/[...page].astro:23 | slugifyAll(data.tags).includes(tag) |
| 9 | Tag | Post page | address of the post | chiama | src/pages/tags/[tag]/[...page].astro:50 | {page.data.map(data => <Card {...data} />)} |

### Browsing of the archive

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Page layout, Archives, Post page, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | click on the Archives icon in the menu |

**Effects**

| node | what |
| --- | --- |
| Archives | the posts grouped by year and by month |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page layout | click on the Archives icon in the menu | attiva | src/components/Header.astro:105 | href={getRelativeLocaleUrl(locale, "archives")} |
| 2 | Page layout | Archives | address of the archive | chiama | src/components/Header.astro:105 | getRelativeLocaleUrl(locale, "archives") |
| 3 | Post | Archives | published posts with their dates | legge | src/pages/archives/index.astro:32 | await getCollection("posts") |
| 4 | Archives | Post page | address of the post | chiama | src/pages/archives/index.astro:92 | <Card {...data} /> |

### Search in the posts

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Page layout, Search, Search index, Back address |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | click on Search in the menu and text typed in the search field |

**Effects**

| node | what |
| --- | --- |
| Search | the results shown and the term in the q parameter of the address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page layout | click on the Search icon in the menu | attiva | src/components/Header.astro:129 | href={getRelativeLocaleUrl(locale, "search")} |
| 2 | Page layout | Search | address of the search page | chiama | src/components/Header.astro:129 | getRelativeLocaleUrl(locale, "search") |
| 3 | Reader | Search | text to search | attiva | src/pages/search.astro:82 | processTerm: function (term: string) { |
| 4 | Search index | Search | matching post results from the static index | legge | src/pages/search.astro:79 | bundlePath, |
| 5 | Search | Back address | address of the search with the q parameter | scrive | src/pages/search.astro:88 | sessionStorage.setItem("backUrl", `${backUrl}?${params.toString()}`); |

### Reading of the About page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Page layout, About, Page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | click on About in the menu |

**Effects**

| node | what |
| --- | --- |
| About | the text of the page shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page layout | click on About in the menu | attiva | src/components/Header.astro:95 | href={getRelativeLocaleUrl(locale, "about")} |
| 2 | Page layout | About | address of the page | chiama | src/components/Header.astro:95 | getRelativeLocaleUrl(locale, "about") |
| 3 | Page | About | title, description and text of the about entry | legge | src/pages/about.astro:10 | await getEntry("pages", "about") |

### Switch between light and dark theme

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Page layout, Theme |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | click on the theme button in the header |

**Effects**

| node | what |
| --- | --- |
| Theme | the choice saved in localStorage |
| Page layout | the data-theme attribute and the dark class on the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Page layout | click on the theme button | attiva | src/scripts/theme.ts:39 | document.querySelector("#theme-btn")?.addEventListener("click" |
| 2 | Page layout | Theme | chosen theme | scrive | src/scripts/theme.ts:19 | localStorage.setItem(THEME_KEY, themeValue); |
| 3 | Theme | Page layout | saved theme, read before the page is painted | legge | src/layouts/Layout.astro:102 | const stored = localStorage.getItem("theme"); |

### Return to the page the reader came from

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Reader, Home, Posts, Post page, Back address |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | click on Go back in the page of a post |
| avvio di un processo | Home | the astro:page-load event of Home |
| avvio di un processo | Posts | the astro:page-load event of a page that uses Main |

**Effects**

| node | what |
| --- | --- |
| Post page | the Go back link points at the page the reader came from |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Home | Back address | address of Home | scrive | src/pages/index.astro:135 | sessionStorage.setItem("backUrl", indexLayout.homePath ?? baseRoot); |
| 2 | Posts | Back address | address of the page of the list | scrive | src/components/Main.astro:35 | sessionStorage.setItem("backUrl", backUrl); |
| 3 | Reader | Post page | click on Go back | attiva | src/pages/posts/[...slug]/_components/BackButton.astro:16 | id="back-button" |
| 4 | Back address | Post page | saved address, put in the Go back link | legge | src/pages/posts/[...slug]/_components/BackButton.astro:32 | const backUrl = sessionStorage.getItem("backUrl"); |

### Sharing of a post

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Post page, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | click on WhatsApp, Facebook, X, Telegram, Pinterest or mail below the post |

**Effects**

| node | what |
| --- | --- |
| Browser | the platform's share page opened in a new tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Post page | click on a share icon | attiva | src/pages/posts/[...slug]/_components/ShareLinks.astro:40 | href={`${url}${pageUrl}`} |
| 2 | Post page | Browser | share address of the platform with the address of the post | trasferisce | src/pages/posts/[...slug]/_components/ShareLinks.astro:40 | href={`${url}${pageUrl}`} |

### Suggestion of a change to a post

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Post page, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | click on Edit page beside the date of the post |

**Effects**

| node | what |
| --- | --- |
| Browser | the edit page of the file on GitHub opened in a new tab |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Post page | click on Edit page | attiva | src/pages/posts/[...slug]/_components/EditPost.astro:34 | {t.post.editPage} |
| 2 | Post page | Browser | edit address of the post's file in the repository | trasferisce | src/pages/posts/[...slug]/_components/EditPost.astro:16 | `${editPost.url}${post.filePath}` |

### Table of contents of a post

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Post page, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | click on an entry of the table of contents beside the post, or on the button that opens it on narrow screens |

**Effects**

| node | what |
| --- | --- |
| Post page | the page scrolls to the chosen heading and the table of contents marks the section being read |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Post | Post page | h2 and h3 headings of the post | legge | src/pages/posts/[...slug]/index.astro:80 | config.features.toc && !hideToc ? headings : [] |
| 2 | Reader | Post page | click on an entry of the table of contents or on its button | attiva | src/pages/posts/[...slug]/_components/TocList.astro:13 | <a href={`#${item.slug}`}>{item.text}</a> |

### Subscription to the RSS feed

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Reader, Home, Page layout, RSS feed, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Reader | click on the RSS icon of Home |
| rotta | RSS feed | GET /rss.xml |

**Effects**

| node | what |
| --- | --- |
| RSS feed | the feed with one item for every published post |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Reader | Home | click on the RSS icon | attiva | src/pages/index.astro:44 | aria-label="RSS Feed" |
| 2 | Home | RSS feed | address of the feed | chiama | src/pages/index.astro:42 | rss.xml |
| 3 | Page layout | RSS feed | address of the feed for feed readers | usa | src/layouts/Layout.astro:76 | type="application/rss+xml" |
| 4 | Post | RSS feed | title, description, date and address of every post | legge | src/pages/rss.xml.ts:8 | await getCollection("posts") |

### Preview image of a post in shares

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Post page, Page layout, Open Graph images, Post |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Open Graph images | GET /posts/[...slug]/index.png and GET /og.png |

**Effects**

| node | what |
| --- | --- |
| Open Graph images | a 1200×630 PNG per post (title, author, site name) and for the site (title, description, hostname) |
| Page layout | the og:image and twitter:image meta tags of the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Post page | Open Graph images | address of the image of the post | usa | src/pages/posts/[...slug]/index.astro:95 | ogImageUrl = `${postUrl}/index.png`; |
| 2 | Page layout | Open Graph images | address of the image of the site, where the static one is missing | usa | src/layouts/Layout.astro:23 | ogImage = resolveDefaultOgImagePath(config), |
| 3 | Post | Open Graph images | title and author of the posts without an image of their own | legge | src/pages/posts/[...slug]/index.png.ts:17 | p.filter(post => postFilter(post) && !post.data.ogImage) |

### Publication of a post

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Author, Post, Posts, RSS feed |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Author | a file added or changed in src/content/posts |

**Effects**

| node | what |
| --- | --- |
| Posts | the post in the list from the first build made on or after its publication day |
| RSS feed | the post in the feed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Author | Post | Markdown or MDX file with its frontmatter | scrive | src/content.config.ts:9 | loader: glob({ pattern: "**/[^_]*.{md,mdx}" |
| 2 | Post | Posts | posts that are not drafts and whose publication day is not in the future (getSortedPosts applies postFilter) | legge | src/pages/posts/[...page].astro:17 | paginate(getSortedPosts(posts) |
| 3 | Post | RSS feed | the same filtered posts | legge | src/pages/rss.xml.ts:9 | getSortedPosts(posts) |

### Rewrite to the 404 page

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Archives, Search, 404 Not Found |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Archives | GET /archives |
| rotta | Search | GET /search |

**Effects**

| node | what |
| --- | --- |
| 404 Not Found | the 404 page in place of the one that is off |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Archives | 404 Not Found | request rewritten when showArchives is off | chiama | src/pages/archives/index.astro:27 | return Astro.rewrite(notFoundUrl); |
| 2 | Search | 404 Not Found | request rewritten when search is off | chiama | src/pages/search.astro:18 | return Astro.rewrite(notFoundUrl); |

### Hints for search engines

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, tecnico |
| nodes | Page layout, Robots and sitemap |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Robots and sitemap | GET /robots.txt |

**Effects**

| node | what |
| --- | --- |
| Robots and sitemap | a robots.txt that allows every agent and points at sitemap-index.xml |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Page layout | Robots and sitemap | address of the sitemap in the head of every page | usa | src/layouts/Layout.astro:56 | <link rel="sitemap" href={getAssetPath("sitemap-index.xml")} /> |

### Post content in the search index

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Post, Post page, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Post page | pagefind --site dist, inside the build |

**Effects**

| node | what |
| --- | --- |
| Search index | the text of every post indexed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Post | Post page | text of the post | legge | src/pages/posts/[...slug]/index.astro:151 | <Content /> |
| 2 | Post page | Search index | text of the post, inside the element marked for Pagefind | stessa informazione | src/pages/posts/[...slug]/index.astro:118 | data-pagefind-body |

### Verification of the site's ownership

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Google Search Console, Page layout |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Google Search Console | Google's request of a page of the site |

**Effects**

| node | what |
| --- | --- |
| Page layout | the meta tag in every page when the value is set |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Page layout | Google Search Console | verification value in the meta tag google-site-verification | legge | src/layouts/Layout.astro:91 | name="google-site-verification" |

### Typeface from Google Fonts

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico, devops |
| nodes | Blog site, Google Fonts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Blog site | astro dev or astro build |

**Effects**

| node | what |
| --- | --- |
| Blog site | the typeface available to the pages and to the Open Graph images |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Blog site | Google Fonts | family Google Sans Code, with its weights, styles and formats | usa | astro.config.ts:73 | provider: fontProviders.google(), |

### Build of the static site

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Author, Blog site, Post, Page, Generated site, Search index |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Author | pnpm run build |

**Effects**

| node | what |
| --- | --- |
| Generated site | the dist folder with the whole site |
| Search index | the index in dist/pagefind and in public/pagefind |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Author | Blog site | command pnpm run build | attiva | package.json:10 | "build": "astro check && astro build |
| 2 | Post | Blog site | files of the posts, read and validated with the schema | legge | src/content.config.ts:9 | loader: glob({ |
| 3 | Page | Blog site | files of the pages collection, read and validated with the schema | legge | src/content.config.ts:33 | base: "./src/content/pages" |
| 4 | Blog site | Generated site | HTML pages, feed, robots.txt, sitemap and images | scrive | package.json:10 | astro build |
| 5 | Blog site | Search index | index of the generated pages, then copied to public/pagefind | scrive | copy-pagefind.mjs:7 | cpSync("dist/pagefind", "public/pagefind", { recursive: true, force: true }); |

### Check of pull requests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Blog site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | a pull request opened, edited, synchronized or reopened, or called by another workflow (workflow_call) |

**Effects**

| node | what |
| --- | --- |
| Github Actions | the outcome of the job Code standards & build |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Blog site | lint of the code | attiva | .github/workflows/ci.yml:40 | run: pnpm run lint |
| 2 | Github Actions | Blog site | format check | attiva | .github/workflows/ci.yml:43 | run: pnpm run format:check |
| 3 | Github Actions | Blog site | build of the site | attiva | .github/workflows/ci.yml:46 | run: pnpm run build |

### Update of the dependencies

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependabot, Blog site |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | every week for the npm packages, every month for the GitHub Actions |

**Effects**

| node | what |
| --- | --- |
| Blog site | a pull request that updates package.json and pnpm-lock.yaml or .github/workflows/ci.yml |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependabot | Blog site | pull request with the new versions of the npm packages | trasferisce | .github/dependabot.yml:3 | package-ecosystem: npm |
| 2 | Dependabot | Blog site | pull request with the new versions of the GitHub Actions | trasferisce | .github/dependabot.yml:19 | package-ecosystem: github-actions |

### Production Docker image

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Author, Nginx container, Blog site, Generated site, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Author | the build of the image from the Dockerfile |

**Effects**

| node | what |
| --- | --- |
| Nginx container | an image that serves the static site on port 80 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Author | Nginx container | build of the image | attiva | Dockerfile:2 | FROM node:lts AS base |
| 2 | Nginx container | Blog site | build of the site in the Node stage | attiva | Dockerfile:12 | RUN pnpm run build |
| 3 | Generated site | Nginx container | files of dist copied into Nginx's root | legge | Dockerfile:16 | COPY --from=base /app/dist /usr/share/nginx/html |
| 4 | Browser | Nginx container | HTTP requests on port 80 | chiama | Dockerfile:17 | EXPOSE 80 |

### Start of the development environment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Author, Blog site, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Author | pnpm run dev, the service app of compose.yaml or the VS Code configuration |

**Effects**

| node | what |
| --- | --- |
| Blog site | Astro's development server listening on port 4321 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Author | Blog site | command astro dev | attiva | package.json:9 | "dev": "astro dev" |
| 2 | Author | Blog site | service app of Docker Compose, which installs the dependencies and runs pnpm run dev | attiva | compose.yaml:12 | pnpm run dev --host 0.0.0.0 |
| 3 | Author | Blog site | VS Code configuration Development server | attiva | .vscode/launch.json:5 | "command": "./node_modules/.bin/astro dev" |
| 4 | Browser | Blog site | HTTP requests on port 4321 | chiama | compose.yaml:5 | - 4321:4321 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | test | lint | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| astro-paper-v6 | module | app | web | yes | . | pnpm | package.json | pnpm-lock.yaml | typescript, astro, javascript, css, markdown, mdx | `[{"tool": "node", "version": ">=22.23.4", "declared_in": "package.json"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/ci.yml"}, {"tool": "pnpm", "version": "11.3.0", "declared_in": ".github/workflows/ci.yml"}, {"tool": "node", "version": "lts", "declared_in": "Dockerfile"}, {"tool": "pnpm", "version": "latest", "declared_in": "Dockerfile"}, {"tool": "node", "version": "24", "declared_in": "compose.yaml"}, {"tool": "pnpm", "version": "11.3.0", "declared_in": "compose.yaml"}]` | astro, mdx, vite, tailwind, tailwindcss-typography, typescript, zod, shiki, unified, rehype-callouts, pagefind, satori, sharp, dayjs, slugify, lodash, svgo, eslint, prettier, commitizen, pnpm, nodejs, docker, docker-compose, nginx | `{"command": "astro dev", "declared_in": "package.json", "port": 4321, "port_in": "compose.yaml:5"}` | `{"command": "astro check && astro build && pagefind --site dist && node copy-pagefind.mjs", "declared_in": "package.json"}` |  | `{"command": "eslint .", "declared_in": "package.json"}` | Static Astro blog theme with Markdown posts, tags, Pagefind search and generated OG images. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | used_by | note | registry |
| --- | --- | --- | --- | --- | --- |
| Google Fonts | servizio o API | astro.config.ts:73 | src/layouts/Layout.astro:46, src/styles/theme.css:10, src/pages/og.png.ts:9, src/pages/posts/[...slug]/index.png.ts:31 | the only binding is the font provider of the Astro configuration; the four users read the font Astro prepared (the Font component, the CSS variable, fontData), none of them names Google |  |
| Google Search Console | servizio o API | astro.config.ts:82, src/types/config.ts:20 | src/config.ts:21, src/layouts/Layout.astro:91 | no call: the site carries the verification meta tag; the value comes from site.googleVerification or from the variable PUBLIC_GOOGLE_SITE_VERIFICATION |  |
|  | servizio o API | .github/workflows/ci.yml |  |  | github.actions |
|  | servizio o API | .github/dependabot.yml |  |  | dependabot |

## 9. Entry points

### route

| kind | module | method | path | handler | at | prerendered | rewrites_to | rewrite_at | literal | static_paths | params |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| page | astro-paper-v6 | GET | / | src/pages/index.astro | src/pages/index.astro | yes |  |  |  |  |  |
| page | astro-paper-v6 | GET | /404 | src/pages/404.astro | src/pages/404.astro | yes |  |  |  |  |  |
| page | astro-paper-v6 | GET | /about | src/pages/about.astro | src/pages/about.astro | yes |  |  |  |  |  |
| page | astro-paper-v6 | GET | /search | src/pages/search.astro | src/pages/search.astro | yes | /404 | src/pages/search.astro:18 |  |  |  |
| page | astro-paper-v6 | GET | /archives | src/pages/archives/index.astro | src/pages/archives/index.astro | yes | /404 | src/pages/archives/index.astro:27 |  |  |  |
| page | astro-paper-v6 | GET | /posts/[...page] | src/pages/posts/[...page].astro | src/pages/posts/[...page].astro:15 | yes |  |  | getStaticPaths | src/pages/posts/[...page].astro::getStaticPaths | page |
| page | astro-paper-v6 | GET | /posts/[...slug] | src/pages/posts/[...slug]/index.astro | src/pages/posts/[...slug]/index.astro:21 | yes |  |  | getStaticPaths | src/pages/posts/[...slug]/index.astro::getStaticPaths | slug |
| page | astro-paper-v6 | GET | /tags | src/pages/tags/index.astro | src/pages/tags/index.astro | yes |  |  |  |  |  |
| page | astro-paper-v6 | GET | /tags/[tag]/[...page] | src/pages/tags/[tag]/[...page].astro | src/pages/tags/[tag]/[...page].astro:17 | yes |  |  | getStaticPaths | src/pages/tags/[tag]/[...page].astro::getStaticPaths | tag, page |
| endpoint | astro-paper-v6 | GET | /og.png | src/pages/og.png.ts::GET | src/pages/og.png.ts:8 | yes |  |  | GET |  |  |
| endpoint | astro-paper-v6 | GET | /posts/[...slug]/index.png | src/pages/posts/[...slug]/index.png.ts::GET | src/pages/posts/[...slug]/index.png.ts:26 | yes |  |  | GET | src/pages/posts/[...slug]/index.png.ts::getStaticPaths | slug |
| endpoint | astro-paper-v6 | GET | /robots.txt | src/pages/robots.txt.ts::GET | src/pages/robots.txt.ts:10 | yes |  |  | GET |  |  |
| endpoint | astro-paper-v6 | GET | /rss.xml | src/pages/rss.xml.ts::GET | src/pages/rss.xml.ts:7 | yes |  |  | GET |  |  |
| written by the integration @astrojs/sitemap | astro-paper-v6 | GET | /sitemap-index.xml |  | astro.config.ts:29 |  |  |  | sitemap( |  |  |
| static files written by the build (pagefind, then copy-pagefind.mjs) | astro-paper-v6 | GET | /pagefind/* |  | copy-pagefind.mjs:7 |  |  |  | public/pagefind |  |  |

### page

| module | template | rendered_by | route | layout | title |
| --- | --- | --- | --- | --- | --- |
| astro-paper-v6 | src/pages/index.astro | src/pages/index.astro | / | src/layouts/Layout.astro | {site.title} |
| astro-paper-v6 | src/pages/posts/[...page].astro | src/pages/posts/[...page].astro | /posts/[...page] | src/layouts/Layout.astro | {t.pages.postsTitle} \| {config.site.title} |
| astro-paper-v6 | src/pages/posts/[...slug]/index.astro | src/pages/posts/[...slug]/index.astro | /posts/[...slug] | src/layouts/PostLayout.astro | {title} \| {config.site.title} |
| astro-paper-v6 | src/pages/tags/index.astro | src/pages/tags/index.astro | /tags | src/layouts/Layout.astro | {t.pages.tagsTitle} \| {config.site.title} |
| astro-paper-v6 | src/pages/tags/[tag]/[...page].astro | src/pages/tags/[tag]/[...page].astro | /tags/[tag]/[...page] | src/layouts/Layout.astro | {t.pages.tagTitle}: {tagName} \| {config.site.title} |
| astro-paper-v6 | src/pages/about.astro | src/pages/about.astro | /about | src/layouts/Layout.astro | {about.data.title} \| {config.site.title} |
| astro-paper-v6 | src/pages/archives/index.astro | src/pages/archives/index.astro | /archives | src/layouts/Layout.astro | {t.pages.archivesTitle} \| {config.site.title} |
| astro-paper-v6 | src/pages/search.astro | src/pages/search.astro | /search | src/layouts/Layout.astro | {t.pages.searchTitle} \| {config.site.title} |
| astro-paper-v6 | src/pages/404.astro | src/pages/404.astro | /404 | src/layouts/Layout.astro | {t.notFound.title} \| {config.site.title} |

### action

| label | in | at | does | when |
| --- | --- | --- | --- | --- |
| Skip to content | src/components/Header.astro | src/components/Header.astro:39 | focus and scroll to #main-content (handler at src/components/Header.astro:195) |  |
| site title | src/components/Header.astro | src/components/Header.astro:52 | GET / |  |
| menu button | src/components/Header.astro | src/components/Header.astro:62 | opens or closes the menu on narrow screens (handler at src/components/Header.astro:179) |  |
| Posts | src/components/Header.astro | src/components/Header.astro:79 | GET /posts/[...page] |  |
| Tags | src/components/Header.astro | src/components/Header.astro:87 | GET /tags |  |
| About | src/components/Header.astro | src/components/Header.astro:95 | GET /about |  |
| Archives | src/components/Header.astro | src/components/Header.astro:105 | GET /archives | features.showArchives |
| Search | src/components/Header.astro | src/components/Header.astro:129 | GET /search | features.search is not false |
| Toggle theme | src/components/Header.astro | src/components/Header.astro:150 | switches light and dark and writes localStorage theme (handler at src/scripts/theme.ts:39) | features.lightAndDarkMode |
| Home (breadcrumb) | src/components/Breadcrumb.astro | src/components/Breadcrumb.astro:65 | GET / |  |
| breadcrumb segment | src/components/Breadcrumb.astro | src/components/Breadcrumb.astro:85 | GET /<segment of the current path>: in practice GET /tags from a tag page |  |
| RSS Feed | src/pages/index.astro | src/pages/index.astro:42 | GET /rss.xml, in a new tab |  |
| README | src/pages/index.astro | src/pages/index.astro:65 | opens https://github.com/satnaing/astro-paper#readme: a link out, not a route |  |
| All Posts | src/pages/index.astro | src/pages/index.astro:120 | GET /posts/[...page] |  |
| post title (card) | src/components/Card.astro | src/components/Card.astro:18 | GET /posts/[...slug] |  |
| tag | src/components/Tag.astro | src/components/Tag.astro:19 | GET /tags/[tag]/[...page] |  |
| Prev | src/components/Pagination.astro | src/components/Pagination.astro:27 | GET page.url.prev: the previous page of /posts/[...page] or of /tags/[tag]/[...page] |  |
| Next | src/components/Pagination.astro | src/components/Pagination.astro:37 | GET page.url.next: the next page of /posts/[...page] or of /tags/[tag]/[...page] |  |
| social link | src/components/Socials.astro | src/components/Socials.astro:29 | opens the url of each entry of socials (astro-paper.config.ts:31): links out to GitHub, X, LinkedIn and a mailto |  |
| Go back home | src/pages/404.astro | src/pages/404.astro:26 | GET / |  |
| Go back | src/pages/posts/[...slug]/_components/BackButton.astro | src/pages/posts/[...slug]/_components/BackButton.astro:17 | GET /, replaced in the browser by the address in sessionStorage backUrl (src/pages/posts/[...slug]/_components/BackButton.astro:35) | features.showBackButton |
| Edit page | src/pages/posts/[...slug]/_components/EditPost.astro | src/pages/posts/[...slug]/_components/EditPost.astro:25 | opens features.editPost.url followed by the post's file path, in a new tab: a link out to GitHub | features.editPost.enabled and not hideEditPost |
| share link | src/pages/posts/[...slug]/_components/ShareLinks.astro | src/pages/posts/[...slug]/_components/ShareLinks.astro:40 | opens the url of each entry of shareLinks followed by the page's URL, in a new tab (astro-paper.config.ts:37): links out to WhatsApp, Facebook, X, Telegram, Pinterest and a mailto |  |
| Previous Post | src/pages/posts/[...slug]/_components/AdjacentPostNav.astro | src/pages/posts/[...slug]/_components/AdjacentPostNav.astro:28 | GET /posts/[...slug] |  |
| Next Post | src/pages/posts/[...slug]/_components/AdjacentPostNav.astro | src/pages/posts/[...slug]/_components/AdjacentPostNav.astro:42 | GET /posts/[...slug] |  |
| table of contents entry | src/pages/posts/[...slug]/_components/TocList.astro | src/pages/posts/[...slug]/_components/TocList.astro:13 | scrolls to the heading (#slug) in the same page |  |
| Skip table of contents | src/pages/posts/[...slug]/_components/PostToc.astro | src/pages/posts/[...slug]/_components/PostToc.astro:19 | jumps to #article |  |
| Back to top (side table of contents) | src/pages/posts/[...slug]/_components/PostToc.astro | src/pages/posts/[...slug]/_components/PostToc.astro:27 | scrolls to the top (handler at src/pages/posts/[...slug]/_components/PostToc.astro:104) |  |
| floating button | src/pages/posts/[...slug]/_components/BackToTopButton.astro | src/pages/posts/[...slug]/_components/BackToTopButton.astro:19 | opens the popover with the table of contents, or scrolls to the top where the post has none (handler at src/pages/posts/[...slug]/_components/BackToTopButton.astro:130) |  |
| Back to top (popover) | src/pages/posts/[...slug]/_components/BackToTopButton.astro | src/pages/posts/[...slug]/_components/BackToTopButton.astro:47 | scrolls to the top and closes the popover (handler at src/pages/posts/[...slug]/_components/BackToTopButton.astro:131) |  |
| heading link (#) | src/pages/posts/[...slug]/index.astro | src/pages/posts/[...slug]/index.astro:225 | anchor to the heading, added by the inline script |  |
| Copy (code block) | src/pages/posts/[...slug]/index.astro | src/pages/posts/[...slug]/index.astro:261 | copies the code to the clipboard (src/pages/posts/[...slug]/index.astro:270) |  |
| image of the article | src/pages/posts/[...slug]/index.astro | src/pages/posts/[...slug]/index.astro:632 | opens the image in a lightbox with zoom and drag |  |
| search field (PagefindUI) | src/pages/search.astro | src/pages/search.astro:82 | searches the static index, writes the term in the query parameter q and the address in sessionStorage backUrl |  |

### static_paths

| module | symbol | at | route | gives |
| --- | --- | --- | --- | --- |
| astro-paper-v6 | src/pages/posts/[...page].astro::getStaticPaths | src/pages/posts/[...page].astro:15 | /posts/[...page] | one page of config.posts.perPage posts per path, from the posts that are not drafts, filtered and sorted by getSortedPosts |
| astro-paper-v6 | src/pages/posts/[...slug]/index.astro::getStaticPaths | src/pages/posts/[...slug]/index.astro:21 | /posts/[...slug] | one path per post of getSortedPosts, slug from getPostSlug (the subfolders that do not start with _ and the post id), with the previous and the next post as props |
| astro-paper-v6 | src/pages/posts/[...slug]/index.png.ts::getStaticPaths | src/pages/posts/[...slug]/index.png.ts:11 | /posts/[...slug]/index.png | one path per listed post without an ogImage; none where features.dynamicOgImage is false |
| astro-paper-v6 | src/pages/tags/[tag]/[...page].astro::getStaticPaths | src/pages/tags/[tag]/[...page].astro:17 | /tags/[tag]/[...page] | for each unique tag slug, the pages of its posts |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| astro-paper-v6 | src/utils/rehypeInlineToc.js::inlineTocDeprecation | src/utils/rehypeInlineToc.js:131 | astro:config:setup of the project's own integration (astro.config.ts:33): once per astro dev or astro build, reads the post files and warns about a hand-written table of contents heading |
| astro-paper-v6 | src/utils/rehypeInlineToc.js::rehypeInlineToc | astro.config.ts:49 | rehype plugin, for every Markdown or MDX file Astro renders |
| astro-paper-v6 | src/utils/rehypeTableWrapper.js::rehypeTableWrapper | astro.config.ts:51 | rehype plugin, for every Markdown or MDX file Astro renders |
| astro-paper-v6 | src/utils/transformers/fileName.js::transformerFileName | astro.config.ts:59 | Shiki transformer, for every code block |
| astro-paper-v6 | src/content.config.ts::collections | src/content.config.ts:42 | content collections: Astro loads and validates every file of src/content/posts and src/content/pages when it syncs, in dev and in build |
| astro-paper-v6 | src/layouts/Layout.astro | src/layouts/Layout.astro:100 | inline script in the head of every page, before the first paint: reads localStorage theme and sets data-theme |

### event

| module | event | in | at | does |
| --- | --- | --- | --- | --- |
| astro-paper-v6 | astro:after-swap | src/scripts/theme.ts | src/scripts/theme.ts:48 | binds the theme button again after a client-side navigation |
| astro-paper-v6 | astro:before-swap | src/scripts/theme.ts | src/scripts/theme.ts:52 | carries the theme-color meta to the new document |
| astro-paper-v6 | change of prefers-color-scheme | src/scripts/theme.ts | src/scripts/theme.ts:66 | follows the theme of the operating system and writes it to localStorage theme |
| astro-paper-v6 | astro:after-swap | src/components/Header.astro | src/components/Header.astro:222 | binds the menu button again |
| astro-paper-v6 | astro:after-swap | src/components/Header.astro | src/components/Header.astro:225 | binds the skip link again |
| astro-paper-v6 | astro:page-load | src/components/Main.astro | src/components/Main.astro:30 | writes the page's address to sessionStorage backUrl |
| astro-paper-v6 | astro:page-load | src/pages/index.astro | src/pages/index.astro:130 | writes the home address to sessionStorage backUrl |
| astro-paper-v6 | astro:after-swap | src/pages/search.astro | src/pages/search.astro:114 | starts PagefindUI again unless its form is already there |
| astro-paper-v6 | astro:page-load | src/pages/posts/[...slug]/_components/BackButton.astro | src/pages/posts/[...slug]/_components/BackButton.astro:39 | reads sessionStorage backUrl into the Go back link |
| astro-paper-v6 | astro:page-load | src/pages/posts/[...slug]/_components/BackToTopButton.astro | src/pages/posts/[...slug]/_components/BackToTopButton.astro:147 | starts the floating button: scroll progress, popover, back to top |
| astro-paper-v6 | astro:before-swap | src/pages/posts/[...slug]/_components/BackToTopButton.astro | src/pages/posts/[...slug]/_components/BackToTopButton.astro:148 | removes the listeners of the floating button |
| astro-paper-v6 | astro:page-load | src/pages/posts/[...slug]/_components/PostToc.astro | src/pages/posts/[...slug]/_components/PostToc.astro:117 | starts the scroll spy of the table of contents |
| astro-paper-v6 | astro:before-swap | src/pages/posts/[...slug]/_components/PostToc.astro | src/pages/posts/[...slug]/_components/PostToc.astro:118 | removes the listeners of the table of contents |
| astro-paper-v6 | script of the post page (is:inline, data-astro-rerun) | src/pages/posts/[...slug]/index.astro | src/pages/posts/[...slug]/index.astro:183 | at every visit of a post: progress bar, heading links, copy buttons, image lightbox |
| astro-paper-v6 | astro:before-swap | src/pages/posts/[...slug]/index.astro | src/pages/posts/[...slug]/index.astro:651 | closes the lightbox before leaving the page |
| astro-paper-v6 | astro:after-swap | src/pages/posts/[...slug]/index.astro | src/pages/posts/[...slug]/index.astro:656 | scrolls the new page to the top |

### main

| module | symbol | at | runs |
| --- | --- | --- | --- |
| astro-paper-v6 | copy-pagefind.mjs | copy-pagefind.mjs:7 | node copy-pagefind.mjs, the last step of the build script (package.json:10): copies dist/pagefind to public/pagefind |

### ci

| module | event | at | runs |
| --- | --- | --- | --- |
|  | pull_request (opened, edited, synchronize, reopened) and workflow_call | .github/workflows/ci.yml:7 | job build: pnpm install --frozen-lockfile, pnpm run lint, pnpm run format:check, pnpm run build |

### scheduled

| module | schedule | at | runs |
| --- | --- | --- | --- |
|  | weekly | .github/dependabot.yml:6 | Dependabot, outside the project: pull requests for the npm packages |
|  | monthly | .github/dependabot.yml:22 | Dependabot, outside the project: pull requests for the GitHub Actions |

### static

| module | path | static | used_by |
| --- | --- | --- | --- |
| astro-paper-v6 | /favicon.svg | public/favicon.svg | src/layouts/Layout.astro:40 |
| astro-paper-v6 | /default-og.jpg | public/default-og.jpg | src/utils/resolveDefaultOgImagePath.ts:40, astro-paper.config.ts:10 |

### test

None.

## 10. Routes and their callers

| kind | module | method | path | caller | handler | note | built_at |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | astro-paper-v6 | GET | / | src/components/Header.astro:52 | src/pages/index.astro |  |  |
|  | astro-paper-v6 | GET | / | src/components/Breadcrumb.astro:65 | src/pages/index.astro |  |  |
|  | astro-paper-v6 | GET | / | src/pages/404.astro:26 | src/pages/index.astro |  |  |
|  | astro-paper-v6 | GET | / | src/pages/posts/[...slug]/_components/BackButton.astro:17 | src/pages/index.astro | the rendered href; the browser replaces it with sessionStorage backUrl |  |
|  | astro-paper-v6 | GET | /posts/[...page] | src/components/Header.astro:79 | src/pages/posts/[...page].astro |  |  |
|  | astro-paper-v6 | GET | /posts/[...page] | src/pages/index.astro:120 | src/pages/posts/[...page].astro |  |  |
|  | astro-paper-v6 | GET | /posts/[...page] | src/components/Pagination.astro:27 | src/pages/posts/[...page].astro | page.url.prev, given by Astro's paginate; mounted at src/pages/posts/[...page].astro:37 |  |
|  | astro-paper-v6 | GET | /posts/[...page] | src/components/Pagination.astro:37 | src/pages/posts/[...page].astro | page.url.next, given by Astro's paginate; mounted at src/pages/posts/[...page].astro:37 |  |
|  | astro-paper-v6 | GET | /tags | src/components/Header.astro:87 | src/pages/tags/index.astro |  |  |
|  | astro-paper-v6 | GET | /tags | src/components/Breadcrumb.astro:85 | src/pages/tags/index.astro | the href is a segment of the current path: tags, on a tag page |  |
|  | astro-paper-v6 | GET | /about | src/components/Header.astro:95 | src/pages/about.astro |  |  |
|  | astro-paper-v6 | GET | /archives | src/components/Header.astro:105 | src/pages/archives/index.astro |  |  |
|  | astro-paper-v6 | GET | /search | src/components/Header.astro:129 | src/pages/search.astro |  |  |
|  | astro-paper-v6 | GET | /posts/[...slug] | src/components/Card.astro:18 | src/pages/posts/[...slug]/index.astro |  | src/utils/getPostPaths.ts:51 |
|  | astro-paper-v6 | GET | /posts/[...slug] | src/pages/posts/[...slug]/_components/AdjacentPostNav.astro:28 | src/pages/posts/[...slug]/index.astro |  | src/utils/getPostPaths.ts:51 |
|  | astro-paper-v6 | GET | /posts/[...slug] | src/pages/posts/[...slug]/_components/AdjacentPostNav.astro:42 | src/pages/posts/[...slug]/index.astro |  | src/utils/getPostPaths.ts:51 |
|  | astro-paper-v6 | GET | /posts/[...slug] | src/pages/rss.xml.ts:16 | src/pages/posts/[...slug]/index.astro | the link of each item of the feed | src/utils/getPostPaths.ts:51 |
|  | astro-paper-v6 | GET | /tags/[tag]/[...page] | src/components/Tag.astro:19 | src/pages/tags/[tag]/[...page].astro |  |  |
|  | astro-paper-v6 | GET | /tags/[tag]/[...page] | src/components/Pagination.astro:27 | src/pages/tags/[tag]/[...page].astro | page.url.prev; mounted at src/pages/tags/[tag]/[...page].astro:54 |  |
|  | astro-paper-v6 | GET | /tags/[tag]/[...page] | src/components/Pagination.astro:37 | src/pages/tags/[tag]/[...page].astro | page.url.next; mounted at src/pages/tags/[tag]/[...page].astro:54 |  |
|  | astro-paper-v6 | GET | /rss.xml | src/pages/index.astro:42 | src/pages/rss.xml.ts::GET |  |  |
|  | astro-paper-v6 | GET | /rss.xml | src/layouts/Layout.astro:78 | src/pages/rss.xml.ts::GET | link rel=alternate for feed readers, in every page |  |
|  | astro-paper-v6 | GET | /sitemap-index.xml | src/layouts/Layout.astro:56 |  | link rel=sitemap in every page |  |
|  | astro-paper-v6 | GET | /sitemap-index.xml | src/pages/robots.txt.ts:11 |  | the Sitemap line of robots.txt |  |
|  | astro-paper-v6 | GET | /og.png | src/utils/resolveDefaultOgImagePath.ts:41 | src/pages/og.png.ts::GET | og:image of a page without its own image, only where public/{site.ogImage} is missing; used at src/layouts/Layout.astro:23 |  |
|  | astro-paper-v6 | GET | /posts/[...slug]/index.png | src/pages/posts/[...slug]/index.astro:95 | src/pages/posts/[...slug]/index.png.ts::GET | og:image of a post without an ogImage |  |
| rewrite | astro-paper-v6 | GET | /404 | src/pages/archives/index.astro:27 | src/pages/404.astro | Astro.rewrite when features.showArchives is false |  |
| rewrite | astro-paper-v6 | GET | /404 | src/pages/search.astro:18 | src/pages/404.astro | Astro.rewrite when features.search is not pagefind |  |
|  | astro-paper-v6 | GET | /pagefind/* | src/pages/search.astro:79 |  | PagefindUI loads the index from bundlePath in the browser | src/pages/search.astro:25 |

## 11. Calls to external services

| to | what | caller | when | direction |
| --- | --- | --- | --- | --- |
| Google Fonts | Astro's Google font provider resolves the family Google Sans Code (weights 300 to 700, normal and italic, woff and ttf) when astro dev or astro build runs; Astro makes the request, no line of the project does | astro.config.ts:73 | dev and build |  |
| Google Search Console | no call from the project: every page carries the meta tag google-site-verification when a value is set, and Google reads it from the published page | src/layouts/Layout.astro:91 |  | inbound |

## 12. Stores

| store | kind | declared_in | node_type | holds | writes | reads |
| --- | --- | --- | --- | --- | --- | --- |
| content/posts | Astro content collection: Markdown and MDX files under src/content/posts, loaded by glob; files and folders that start with _ are left out of the collection or of the path | src/content.config.ts:8 | entità | the posts: author, pubDatetime, modDatetime, title, featured, draft, tags, ogImage, description, canonicalURL, hideEditPost, hideToc, timezone, and the body |  | src/pages/index.astro:21, src/pages/posts/[...page].astro:16, src/pages/posts/[...slug]/index.astro:22, src/pages/posts/[...slug]/index.png.ts:16, src/pages/tags/index.astro:13, src/pages/tags/[tag]/[...page].astro:18, src/pages/archives/index.astro:32, src/pages/rss.xml.ts:8, src/utils/rehypeInlineToc.js:144 |
| content/pages | Astro content collection: Markdown and MDX files under src/content/pages | src/content.config.ts:32 | entità | the text pages (today about): title, description, ogImage, canonicalURL, and the body |  | src/pages/about.astro:10 |
| localStorage/theme | browser localStorage |  | entità | light or dark, the reader's choice | src/scripts/theme.ts:19 | src/layouts/Layout.astro:102, src/scripts/theme.ts:6 |
| sessionStorage/backUrl | browser sessionStorage |  | entità | the address of the last list page visited (home, posts, tags, archives, about, search with its query), for the Go back link of a post | src/pages/index.astro:135, src/components/Main.astro:35, src/pages/search.astro:88 | src/pages/posts/[...slug]/_components/BackButton.astro:32 |
| window/__theme | global of the page (window) |  | entità | the theme the inline script chose, so that theme.ts does not detect it again | src/layouts/Layout.astro:111 | src/scripts/theme.ts:15 |
| files/dist | build output folder, not tracked (.gitignore:2) |  | filesystem | the generated site: pages, feed, robots.txt, sitemap, images and dist/pagefind | package.json:10 | package.json:10, package.json:11, copy-pagefind.mjs:7, Dockerfile:16 |
| files/public/pagefind | generated folder, not tracked (.gitignore:27) |  | filesystem | the static search index of Pagefind, copied from dist/pagefind so that astro dev and the next builds serve it | copy-pagefind.mjs:7 | src/pages/search.astro:79 |

## 13. Configuration

| kind | declared_in | key | value | reads |
| --- | --- | --- | --- | --- |
| environment variable, declared in Astro's env schema (public, client, optional) | astro.config.ts:82 | PUBLIC_GOOGLE_SITE_VERIFICATION |  | src/config.ts:9, src/config.ts:21 |
| theme configuration, optional and not set; wins over the environment variable | src/types/config.ts:21 | site.googleVerification |  | src/config.ts:21, src/layouts/Layout.astro:88 |
| theme configuration | astro-paper.config.ts:5 | site.url | https://astro-paper.pages.dev/ | astro.config.ts:26, src/pages/rss.xml.ts:14, src/pages/og.png.ts:138 |
| theme configuration | astro-paper.config.ts:10 | site.ogImage | default-og.jpg | src/utils/resolveDefaultOgImagePath.ts:27 |
| theme configuration | astro-paper.config.ts:12 | site.timezone | Asia/Bangkok | src/utils/postFilter.ts:27, src/components/Datetime.astro:34, src/pages/archives/index.astro:40 |
| theme configuration | astro-paper.config.ts:16 | posts.perPage | 4 | src/pages/posts/[...page].astro:17, src/pages/tags/[tag]/[...page].astro:29 |
| theme configuration | astro-paper.config.ts:17 | posts.perIndex | 4 | src/pages/index.astro:111 |
| theme configuration | astro-paper.config.ts:20 | features.lightAndDarkMode | yes | src/components/Header.astro:147 |
| theme configuration | astro-paper.config.ts:21 | features.dynamicOgImage | yes | src/pages/posts/[...slug]/index.png.ts:12, src/pages/posts/[...slug]/index.png.ts:27, src/pages/posts/[...slug]/index.astro:90, src/utils/resolveDefaultOgImagePath.ts:38 |
| theme configuration | astro-paper.config.ts:22 | features.showArchives | yes | astro.config.ts:31, src/components/Header.astro:102, src/pages/archives/index.astro:26 |
| theme configuration | astro-paper.config.ts:23 | features.showBackButton | yes | src/pages/posts/[...slug]/_components/BackButton.astro:13, src/components/Main.astro:14, src/pages/search.astro:21, src/pages/posts/[...slug]/index.astro:117 |
| theme configuration | astro-paper.config.ts:24 | features.editPost | `{"enabled": true, "url": "https://github.com/satnaing/astro-paper/edit/main/"}` | src/pages/posts/[...slug]/_components/EditPost.astro:15, src/pages/posts/[...slug]/index.astro:133 |
| theme configuration | astro-paper.config.ts:28 | features.search | pagefind | src/pages/search.astro:17, src/components/Header.astro:126 |
| theme configuration | astro-paper.config.ts:29 | features.toc | yes | src/pages/posts/[...slug]/index.astro:80 |
| theme configuration: links out | astro-paper.config.ts:31 | socials | github, x, linkedin, mail | src/components/Socials.astro:12, src/pages/index.astro:72 |
| theme configuration: links out | astro-paper.config.ts:37 | shareLinks | whatsapp, facebook, x, telegram, pinterest, mail | src/pages/posts/[...slug]/_components/ShareLinks.astro:19 |
| framework configuration | astro.config.ts:71 | fonts[--font-google-sans-code] | Google Sans Code, provider google | src/layouts/Layout.astro:47, src/styles/theme.css:10, src/pages/og.png.ts:9, src/pages/posts/[...slug]/index.png.ts:31 |
| framework configuration | astro.config.ts:36 | i18n.locales | en | src/i18n/index.ts:22 |
| literal constant | src/content.config.ts:6 | BLOG_PATH | src/content/posts | src/content.config.ts:9, src/utils/getPostPaths.ts:9 |
| Vite built-in, from Astro's base option, which astro.config.ts does not set |  | import.meta.env.BASE_URL |  | src/utils/withBase.ts:1, src/pages/index.astro:42, src/pages/index.astro:133 |
| Vite built-in: true under astro dev |  | import.meta.env.DEV |  | src/utils/postFilter.ts:25, src/pages/search.astro:67 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | port | port_in | surface | needs | note | in_daodan | whole_system | before | launcher | also_in | from_docs | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | astro-paper-v6 | Blog site |  | . | astro, dev | project | dichiarato | package.json:9 | "dev": "astro dev" | Starts Astro's development server, which serves the site and reloads it at every change. | 4321 | README.md:150 | web | `{"commands": [{"name": "pnpm install", "at": "README.md:121"}], "tools": [{"name": "node >=22.23.4", "at": "package.json:6"}]}` | It is the dev script of package.json: it is run with pnpm run dev (pnpm dev in README.md:124). Port 4321 is Astro's own: in the project compose.yaml:5 and README.md:150 name it. The Search page shows results only after a build, which writes public/pagefind (src/pages/search.astro:70). | not measured |  |  |  |  |  |  |
| starts | astro-paper-v6 | Blog site |  | . | astro, preview | project | dichiarato | package.json:11 | "preview": "astro preview" | Serves locally the site already built in the dist folder. |  |  | web | `{"commands": [{"name": "pnpm run build", "at": "README.md:152"}], "tools": [{"name": "node >=22.23.4", "at": "package.json:6"}]}` | It is the preview script of package.json: it is run with pnpm run preview (pnpm preview in README.md:152). | not measured |  |  |  |  |  |  |
| starts |  | Blog site |  | . | docker, compose, up | convention | dichiarato | compose.yaml:2 | app: | Starts the one service of compose.yaml, app: a container with pnpm that installs the dependencies and runs the development server on port 4321. | 4321 | compose.yaml:5 | web | `{"tools": [{"name": "docker compose", "at": "compose.yaml:1"}]}` | No file of the project writes docker compose up: it is Docker Compose's own command for the file that is there. The service mounts the project's folder on /app and keeps node_modules in a volume of its own (compose.yaml:19-21). | not measured | yes |  |  |  |  |  |
| starts | astro-paper-v6 | Blog site | compose.yaml | . | pnpm, run, dev, --host, 0.0.0.0 | project | dichiarato | compose.yaml:12 | pnpm run dev --host 0.0.0.0 | The command of the service app of compose.yaml: sets Node 24, installs the dependencies from the lockfile, prunes the extraneous ones and runs pnpm run dev listening on every interface. | 4321 | compose.yaml:5 | web | `{"tools": [{"name": "pnpm 11.3.0 (image ghcr.io/pnpm/pnpm:11.3.0)", "at": "compose.yaml:3"}]}` | It is written over five lines (compose.yaml:8-12) as one folded YAML scalar; it runs inside the container, in the folder /app. | not measured |  | `[{"root": ".", "argv": ["pnpm", "runtime", "set", "node", "24", "-g"], "declared_in": "compose.yaml:9"}, {"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": "compose.yaml:10"}, {"root": ".", "argv": ["pnpm", "prune"], "declared_in": "compose.yaml:11"}]` |  |  |  |  |
| debug | astro-paper-v6 | Blog site |  | . | ./node_modules/.bin/astro, dev | project | dichiarato | .vscode/launch.json:5 | "command": "./node_modules/.bin/astro dev" | VS Code configuration that runs Astro's development server in a terminal with the Node debugger attached. |  |  | web | `{"commands": [{"name": "pnpm install", "at": "README.md:121"}]}` |  | not measured |  |  | `{"tool": "vscode", "type": "node-terminal", "request": "launch", "name": "Development server"}` |  |  |  |
| builds | astro-paper-v6 |  |  | . | pnpm, run, build | project | dichiarato | package.json:10 | "build": "astro check && astro build && pagefind --site dist && node copy-pagefind.mjs" | Checks the types, builds the site into dist, indexes dist with Pagefind and copies the index to public/pagefind. |  |  |  | `{"commands": [{"name": "pnpm install", "at": "README.md:121"}], "tools": [{"name": "node >=22.23.4", "at": "package.json:6"}]}` | It is the build script of package.json: pnpm run build calls it in the workflow and in the Dockerfile. The font provider of astro.config.ts:73 is Google's: what the build asks of Google Fonts is inside Astro. | not measured |  |  |  |  |  |  |
| builds | astro-paper-v6 |  |  | . | pnpm, run, build | ci | dichiarato | .github/workflows/ci.yml:46 | run: pnpm run build | The last step of the job Code standards & build: builds the site at every pull request. |  |  |  | `{"tools": [{"name": "pnpm 11.3.0", "at": ".github/workflows/ci.yml:26"}, {"name": "node 24", "at": ".github/workflows/ci.yml:31"}]}` |  | not measured |  | `[{"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": ".github/workflows/ci.yml:37"}, {"root": ".", "argv": ["pnpm", "run", "lint"], "declared_in": ".github/workflows/ci.yml:40"}, {"root": ".", "argv": ["pnpm", "run", "format:check"], "declared_in": ".github/workflows/ci.yml:43"}]` |  |  |  |  |
| builds | astro-paper-v6 |  |  | . | pnpm, run, build | project | dichiarato | Dockerfile:12 | RUN pnpm run build | The build of the site in the Node stage of the Dockerfile, from which the Nginx stage copies dist. |  |  |  | `{"tools": [{"name": "node lts (image node:lts)", "at": "Dockerfile:2"}]}` | It runs in /app inside the image, on what COPY . . copies (Dockerfile:11); .dockerignore:2 holds the pattern *.astro, and which files it leaves out was not established. | not measured |  | `[{"root": ".", "argv": ["corepack", "enable"], "declared_in": "Dockerfile:6"}, {"root": ".", "argv": ["corepack", "prepare", "pnpm@latest", "--activate"], "declared_in": "Dockerfile:6"}, {"root": ".", "argv": ["pnpm", "install", "--frozen-lockfile"], "declared_in": "Dockerfile:9"}]` |  |  |  |  |
| prepares | astro-paper-v6 |  |  | . | pnpm, install, --frozen-lockfile | ci | dichiarato | .github/workflows/ci.yml:37 | run: pnpm install --frozen-lockfile | Installs the dependencies exactly as pnpm-lock.yaml pins them. |  |  |  | `{"tools": [{"name": "pnpm 11.3.0", "at": ".github/workflows/ci.yml:26"}, {"name": "node 24", "at": ".github/workflows/ci.yml:31"}]}` |  | not measured |  |  |  |  |  |  |
| prepares | astro-paper-v6 |  |  | . | pnpm, install, --frozen-lockfile | project | dichiarato | Dockerfile:9 | RUN pnpm install --frozen-lockfile | Installs the dependencies from the lockfile, in the Docker image and in the development container. |  |  |  |  | pnpm-workspace.yaml:3-5 allows the install scripts of esbuild and sharp. | not measured |  |  |  | compose.yaml:10 |  |  |
| prepares | astro-paper-v6 |  |  | . | pnpm, install | project | dichiarato | README.md:121 | pnpm install | Installs the dependencies for local work, as the README says. |  |  |  |  |  | not measured |  |  |  | README.md:149 | yes | pnpm-workspace.yaml:3 |
| prepares | astro-paper-v6 |  |  | . | corepack, prepare, pnpm@latest, --activate | project | dichiarato | Dockerfile:6 | RUN corepack enable && corepack prepare pnpm@latest --activate | Activates pnpm with corepack in the Node image of the Dockerfile. |  |  |  |  |  | not measured |  | `[{"root": ".", "argv": ["corepack", "enable"], "declared_in": "Dockerfile:6"}]` |  |  |  |  |
| prepares | astro-paper-v6 |  |  | . | astro, sync | project | dichiarato | package.json:12 | "sync": "astro sync" | Generates the TypeScript types of Astro's modules, as README.md:153 says. |  |  |  |  | It is the sync script of package.json (pnpm sync in README.md:153). No other command of the project calls it. | not measured |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | rests_on | before | port | port_in | surface | needs | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | astro-paper-v6 | Blog site | . | docker, run, -p, 80:80, astro-paper | proposal | proposto | Builds the production image and serves the static site with Nginx on port 80. | The Dockerfile has no CMD and no ENTRYPOINT: its final stage is the Nginx image with dist copied into its root and port 80 exposed, so it starts with the image's own command. | Dockerfile:15, Dockerfile:16, Dockerfile:17 | `[{"root": ".", "argv": ["docker", "build", "-t", "astro-paper", "."]}]` | 80 | Dockerfile:17 | web | `{"tools": [{"name": "docker", "at": "Dockerfile:2"}]}` | The image name astro-paper and the host port 80 are the proposal's. .dockerignore:2 holds the pattern *.astro: which files it leaves out of the context, and so whether the image builds, is not established. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PUBLIC_GOOGLE_SITE_VERIFICATION | The value of the meta tag google-site-verification, used when site.googleVerification is not set in astro-paper.config.ts. | no | astro-paper-v6 | builds, starts | astro.config.ts:82, src/config.ts:21 | no | verification on Google Search Console |  |  | Astro reads it through its env schema (astro.config.ts:80-87) and the code uses it at src/config.ts:21. No file of the project gives it a value: a post of the documentation shows how to write it in a .env file, with a sample value (src/content/posts/_releases/astro-paper-6.md:177). It is public: it ends in the HTML of every page. |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Where the site is published in production | The README names Cloudflare Pages (README.md:95) and site.url is astro-paper.pages.dev (astro-paper.config.ts:5), but no configuration file or workflow publishes it: the CI workflow only builds. Cloudflare Pages is not a node. |
| The platforms of the share links, of the social links and of the Edit page link (WhatsApp, Facebook, X, Telegram, Pinterest, LinkedIn, GitHub, mail) | They are addresses the browser opens in another tab (astro-paper.config.ts:26 and 31-44): the program does not call them and exchanges no data with them. The two flows end on Browser; none is an external node. |
| What Astro does with the typeface of Google Fonts: when it downloads it, where it keeps it, whether the reader's browser contacts Google | The project declares only the provider (astro.config.ts:73) and uses the Font component and fontData of astro:assets; the download is inside Astro, a dependency outside the checkout. The fetches of src/pages/og.png.ts:18 and of src/pages/posts/[...slug]/index.png.ts:40 go to an address that experimental_getFontFileURL gives over the site's own URL, not to Google. |
| Who reads the verification meta tag | The code writes the meta tag google-site-verification (src/layouts/Layout.astro:88-93) and a comment binds it to Google Search Console (src/types/config.ts:20); that Google reads it by requesting a page is how the service works, not a line of the project. |
| The route of the sitemap and the files it holds | The integration @astrojs/sitemap declared in astro.config.ts:29 writes it: no file of the project defines it; the name sitemap-index.xml appears only where it is linked (src/pages/robots.txt.ts:11, src/layouts/Layout.astro:56). |
| The step from the search results to the page of a post | PagefindUI (@pagefind/default-ui) draws the links of the results from the index: no line of the project writes them, so the arrow Search → Post page is not drawn. |
| Which of the two rest-parameter routes answers under /posts (src/pages/posts/[...page].astro and src/pages/posts/[...slug]/index.astro) | Astro's priority rules and the paths the two getStaticPaths return in the build decide it: it shows only by running. |
| The file public/favicon.ico | src/layouts/Layout.astro:41 links it, but public holds only favicon.svg and default-og.jpg. |
| Which files the pattern *.astro of .dockerignore:2 leaves out of the Docker build context, and so whether the image builds | The Dockerfile does COPY . . (Dockerfile:11) before pnpm run build; how Docker matches the pattern (only the generated .astro folder at the root, or also the .astro pages under src) was not established: it shows only by running. |
| The folders .github and .vscode and the root files README.md, CHANGELOG.md, LICENSE, AstroPaper-lighthouse-score.svg, cz.yaml, eslint.config.js, .gitignore, .prettierrc, .prettierignore, tsconfig.json, package.json, pnpm-lock.yaml, pnpm-workspace.yaml, compose.yaml | Tooling, package manifest/lockfile and documentation: no depth-1 internal node has them among its members (package.json is in packages). The workflow and dependabot.yml are the evidence of the external nodes Github Actions and Dependabot; compose.yaml and .vscode/launch.json are cited by the flow of the development environment. |
| Automated tests | The project has none (.github/CONTRIBUTING.md:74): no test flow. |
| The warning about posts with a hand-written table of contents and the rehype plugin that transforms it (src/utils/rehypeInlineToc.js) | A detail of the build that the project itself deprecates: it stays among the members of Blog site, without a node or a flow of its own. |

### Of the graph

| what | class |
| --- | --- |
| the routes are files under src/pages: no line of the project writes a path; a page without getStaticPaths has no line that declares its route, so its `at` is the file | file_based_routing |
| the site is static: every page and every endpoint (GET in og.png.ts, index.png.ts, robots.txt.ts, rss.xml.ts) runs once in astro build, or on request only under astro dev; in production the routes are files that a static server gives | build_time |
| the concrete paths of /posts/[...page], /posts/[...slug], /posts/[...slug]/index.png and /tags/[tag]/[...page] come from getStaticPaths over the content files (slugs from folder names and post ids, tag slugs, page numbers): they are known only by running the build | dynamic_path |
| src/pages/posts/[...page].astro and src/pages/posts/[...slug]/index.astro are two rest routes under /posts: which answers a path is Astro's priority and the two lists of static paths | dynamic_path |
| the post URL is built by getPostUrl (src/utils/getPostPaths.ts:51) with getRelativeLocaleUrl and the slug; every list link, the feed and the adjacent posts go through it | wrapper_call |
| the hrefs of Pagination (page.url.prev, page.url.next), of Breadcrumb (a segment of the current path) and of the Go back link (sessionStorage backUrl) are values known only at build or in the browser | dynamic_target |
| /sitemap-index.xml is written by the integration @astrojs/sitemap (astro.config.ts:29) and /pagefind/ by the pagefind command of the build script: neither has a file under src/pages | generated_route |
| pages read the content through the virtual module astro:content (getCollection, getEntry, render) and the configuration through astro:env/client and the alias @/config: no call of the project joins the files of src/content to their readers | framework_data |
| ClientRouter (src/layouts/Layout.astro:115) turns every link into a client-side navigation: scripts run again on astro:page-load and astro:after-swap, and the search block survives with transition:persist | framework_behaviour |
| the share links, the social links, the Edit page link and the README link are addresses of other systems that the browser opens (astro-paper.config.ts:26, 31-44; src/pages/index.astro:65): none is a route of the app nor a call of the program, and none is in externals | forbidden_link |
| the fetch of src/pages/og.png.ts:18 and :21 and of src/pages/posts/[...slug]/index.png.ts:40 and :43 takes its address from experimental_getFontFileURL over the site's own URL: a font file that Astro holds, not a route of the project and not a call to Google Fonts | framework_data |
| the social icons, the translations and the files of public are found with import.meta.glob and a name from the configuration (src/components/Socials.astro:13, src/pages/posts/[...slug]/_components/ShareLinks.astro:20, src/i18n/index.ts:5, src/utils/resolveDefaultOgImagePath.ts:4): which file is used is a value, not an import | dynamic_import |
| the links from the search results to the posts are drawn by PagefindUI (@pagefind/default-ui) from the index: no line of the project writes them | third_party_ui |
| src/layouts/Layout.astro:41 links favicon.ico, which is not in public | note |
| Vite is configured under the vite key (astro.config.ts:66) and paired with @tailwindcss/vite (package.json:23); @astrojs/mdx, @astrojs/sitemap and @astrojs/rss are Astro integrations and helpers; remark-toc and remark-collapse stay in package.json (package.json:28-29) as deprecated compatibility dependencies and nothing imports them (astro.config.ts:43) | note |
| Giscus, GitHub Pages and the other services named in src/content/posts are content of the blog, not configuration; Cloudflare Pages is named only by README.md:95 and by the address of site.url | note |
| the images node:lts, nginx:mainline-alpine-slim and ghcr.io/pnpm/pnpm:11.3.0 (Dockerfile:2, Dockerfile:15, compose.yaml:3) come from registries; Nginx is the container that serves the app's own build and its start command is the image's, not the project's | note |
| .dockerignore:2 holds the pattern *.astro and the Dockerfile builds from COPY . . (Dockerfile:11): which files the pattern leaves out of the context, and so whether the image builds, was not established | note |
| the project has no tests (.github/CONTRIBUTING.md:74) | no_tests |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| astro-paper-v6 | The module has no tests: no runner among the dependencies, no test file, no test script. | The project says so itself (.github/CONTRIBUTING.md:74); the CI workflow only lints, checks the format and builds. | no_tests |
| astro-paper-v6 | The interface Blog site has no tests driven by a browser. | No configuration of Playwright, Cypress or the like is in the repository. | no_ui_tests |
|  | The system has no login: it is a read-only static site, without accounts. | No page, route or configuration of access; the content is written as files in the repository. | no_login |
| astro-paper-v6 | Declared commands that are not tests, starts, builds, prepares or debug: lint (eslint ., package.json:16; pnpm run lint in .github/workflows/ci.yml:40), format:check (prettier --check ., package.json:14; pnpm run format:check in .github/workflows/ci.yml:43), format (prettier --write ., package.json:15), astro (the pass-through to Astro's CLI, package.json:13). | Lint, format and an alias of the CLI are none of the five kinds. cz.yaml configures Commitizen for versions and the changelog, but no file writes its command. | other_kind |
| astro-paper-v6 | The port of astro preview. | No file of the project names it: compose.yaml and the README speak only of the development server. | port_not_declared |
| astro-paper-v6 | The command the production image starts with. | The Dockerfile has no CMD: it is the one of the image nginx:mainline-alpine-slim (Dockerfile:15), outside the repository. | outside_repository |
| astro-paper-v6 | Whether the build of the Docker image succeeds. | .dockerignore:2 holds the pattern *.astro and the Dockerfile builds from COPY . . (Dockerfile:11-12): which files the pattern leaves out of the context shows only by running. | not_established |
| astro-paper-v6 | How the site is published in production. | The README names Cloudflare Pages (README.md:95) and no file writes a command or a workflow that publishes. | not_established |
| astro-paper-v6 | The version of pnpm for local work. | package.json has no packageManager: 11.3.0 is written only in the workflow and in compose.yaml (.github/workflows/ci.yml:28, compose.yaml:3), latest in the Dockerfile (Dockerfile:6). | not_established |
