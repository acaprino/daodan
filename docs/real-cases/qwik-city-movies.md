# Qwik City Movies (`qwik-city-movies`)

Written by `python tests/references/case_pages.py` from the references in `examples/qwik-city-movies/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/wmalarski/qwik-city-movies |
| commit | c7f122ff9f1aba07f33c8d00ab36201123bd74b9 |
| licence | MIT |
| why | Real-world Qwik City + Vite + pnpm resumable SSR movie and TV show browser calling the TMDB API (via routeLoader$ and server$ RPCs) with a Cloudflare Pages edge adapter. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 25 |
| flows | 12 |
| flow steps | 95 |
| modules | 1 |
| entry points | 85 |
| routes joined to callers | 30 |
| external calls | 22 |
| stores | 2 |
| declared commands | 11 |
| proposed commands | 0 |
| environment variables | 1 |
| of which secret | 1 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwik City Movies | altro |  |  |  | Resumable server-rendered movie, TV show, and person catalog built with Qwik City and Vite, reading live data from the TMDB API and deploying to Cloudflare Pages. | . | `[{"at": "package.json:2", "has": "\"name\": \"qwik-city-movies\""}, {"at": "README.md:1", "has": "Qwik City Movies"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Qwik City Movies | Browser, Cloudflare Pages | Single Qwik City SSR web application serving catalog pages, server$ infinite-scroll endpoints, a prefetching service worker, and static assets. | src, public, adapters, vite.config.ts, tailwind.config.js, postcss.config.js | `[{"at": "src/root.tsx:21", "has": "<QwikCityProvider>"}, {"at": "vite.config.ts:8", "has": "qwikCity()"}]` |  |  |  |  |  |  |
| Home | schermata |  | Web app | Browser | Landing screen displaying a randomly selected trending movie or TV hero and horizontal carousels for trending movies and trending TV shows. | src/routes/index.tsx | `[{"at": "src/routes/index.tsx:17", "has": "useContentLoader"}, {"at": "src/routes/index.tsx:73", "has": "title: \"Qwik City Movies\""}]` | GET / |  |  |  |  |  |
| Movies | schermata |  | Web app | Browser | Movies hub screen featuring a random movie hero and carousels for popular, top-rated, and now-playing movies. | src/routes/movie/(all)/index.tsx | `[{"at": "src/routes/movie/(all)/index.tsx:10", "has": "useAllMoviesLoader"}, {"at": "src/utils/paths.ts:12", "has": "movies: \"/movie/\""}]` | GET /movie/ |  |  |  |  |  |
| Movie category | schermata |  | Web app | Browser | Infinite-scrolling movie grid for a named category (trending, popular, top_rated, upcoming, now_playing), fetching extra pages through a server$ RPC function. | src/routes/movie/categories/[name]/index.tsx | `[{"at": "src/routes/movie/categories/[name]/index.tsx:15", "has": "useCategoryLoader"}, {"at": "src/routes/movie/categories/[name]/index.tsx:38", "has": "export const getMore = server$"}]` | GET /movie/categories/[name]/ |  |  |  |  |  |
| Movie details | schermata |  | Web app | Browser | Movie detail view with a shared hero and tabbed Overview (metadata and cast), Videos (YouTube links and proxied thumbnails), and Photos (backdrops and posters) subpages. | src/routes/movie/[movieId] | `[{"at": "src/routes/movie/[movieId]/layout.tsx:9", "has": "useMovieLoader"}, {"at": "src/routes/movie/[movieId]/videos/index.tsx:13", "has": "youtube.com/watch"}, {"at": "src/routes/movie/[movieId]/photos/index.tsx:12", "has": "Backdrops"}]` | GET /movie/[movieId]/, GET /movie/[movieId]/videos/, GET /movie/[movieId]/photos/ |  |  |  |  |  |
| Movie genre | schermata |  | Web app | Browser | Infinite-scrolling grid of movies filtered by a TMDB genre identifier, paginating through a server$ RPC function. | src/routes/genre/[genreId]/movie/index.tsx | `[{"at": "src/routes/genre/[genreId]/movie/index.tsx:8", "has": "useGenreMovies"}, {"at": "src/routes/genre/[genreId]/movie/index.tsx:27", "has": "export const getMore = server$"}]` | GET /genre/[genreId]/movie/ |  |  |  |  |  |
| TV shows | schermata |  | Web app | Browser | TV shows hub screen featuring a random TV hero and carousels for popular, top-rated, on-the-air, and airing-today shows. | src/routes/tv/(all)/index.tsx | `[{"at": "src/routes/tv/(all)/index.tsx:10", "has": "useTvShowsLoader"}, {"at": "src/routes/tv/(all)/index.tsx:61", "has": "TV - Qwik City Movies"}]` | GET /tv/ |  |  |  |  |  |
| TV show category | schermata |  | Web app | Browser | Infinite-scrolling TV show grid for a named category (trending, popular, top_rated, on_the_air, airing_today), fetching extra pages through a server$ RPC function. | src/routes/tv/categories/[name]/index.tsx | `[{"at": "src/routes/tv/categories/[name]/index.tsx:15", "has": "useTvShowCategoryLoader"}, {"at": "src/routes/tv/categories/[name]/index.tsx:38", "has": "export const getMore = server$"}]` | GET /tv/categories/[name]/ |  |  |  |  |  |
| TV show details | schermata |  | Web app | Browser | TV show detail screen displaying the show hero, metadata card, external links, and cast carousel. | src/routes/tv/[tvId]/index.tsx | `[{"at": "src/routes/tv/[tvId]/index.tsx:10", "has": "useTvShowLoader"}, {"at": "src/routes/tv/[tvId]/index.tsx:37", "has": "<TvHero media={resource.value} />"}]` | GET /tv/[tvId]/ |  |  |  |  |  |
| TV show genre | schermata |  | Web app | Browser | Infinite-scrolling grid of TV shows filtered by a TMDB genre identifier, paginating through a server$ RPC function. | src/routes/genre/[genreId]/tv/index.tsx | `[{"at": "src/routes/genre/[genreId]/tv/index.tsx:8", "has": "useGenreTvShowsLoader"}, {"at": "src/routes/genre/[genreId]/tv/index.tsx:27", "has": "export const getMore = server$"}]` | GET /genre/[genreId]/tv/ |  |  |  |  |  |
| Person details | schermata |  | Web app | Browser | Person profile screen showing portrait, biography, life dates, external links, and combined cast and crew filmography grid. | src/routes/person/[personId]/index.tsx | `[{"at": "src/routes/person/[personId]/index.tsx:9", "has": "usePersonLoader"}, {"at": "src/routes/person/[personId]/index.tsx:33", "has": "<PersonHero person={resource.value} />"}]` | GET /person/[personId]/ |  |  |  |  |  |
| Search | schermata |  | Web app | Browser | Multi-media search screen submitting a URL query parameter and displaying an infinite-scrolling results grid paginated via a server$ RPC function. | src/routes/search/index.tsx | `[{"at": "src/routes/search/index.tsx:14", "has": "useSearchLoader"}, {"at": "src/routes/search/index.tsx:95", "has": "Search - Qwik City Movies"}]` | GET /search/ |  |  |  |  |  |
| App shell | funzionalità |  | Web app | Browser | Root document, navigation bar, footer, document head, HTTP cache-control hook (onGet), shared hero/grid/carousel/info UI modules, icons, and path/format helpers. | src/root.tsx, src/routes/layout.tsx, src/global.css, src/components, src/modules, src/media, src/utils | `[{"at": "src/routes/layout.tsx:5", "has": "export const onGet: RequestHandler"}, {"at": "src/modules/Navbar/Navbar.tsx:9", "has": "export const Navbar"}]` |  |  |  |  |  |  |
| TMDB client | servizio o API |  | Web app |  | Server-side TMDB v3 REST API client (reading VITE_TMDB_API_KEY via event.env.get), TMDB image CDN URL builders, and catalog TypeScript domain types. | src/services | `[{"at": "src/services/tmdb.ts:15", "has": "export const getTMDBContext"}, {"at": "src/services/images.ts:3", "has": "https://image.tmdb.org/t/p"}]` |  |  |  |  |  |  |
| SSR and runtime entries | servizio o API |  | Web app | Cloudflare Pages | Qwik streaming SSR renderer and runtime entry points for Vite dev, Node preview, and Cloudflare Pages edge deployment. | src/entry.ssr.tsx, src/entry.dev.tsx, src/entry.preview.tsx, src/entry.cloudflare-pages.tsx, adapters/cloudflare-pages/vite.config.ts, vite.config.ts | `[{"at": "src/entry.ssr.tsx:18", "has": "renderToStream(<Root />"}, {"at": "src/entry.cloudflare-pages.tsx:22", "has": "createQwikCity({ render, qwikCityPlan, manifest })"}]` |  |  |  |  |  |  |
| Prefetch service worker | funzionalità |  | Web app | Browser | Qwik City browser service worker registered by ServiceWorkerRegister to prefetch resumable JavaScript bundles. | src/routes/service-worker.ts | `[{"at": "src/routes/service-worker.ts:13", "has": "setupServiceWorker()"}, {"at": "src/root.tsx:29", "has": "<ServiceWorkerRegister />"}]` | GET /service-worker.js |  |  |  |  |  |
| Static assets and edge headers | filesystem |  | Web app | Cloudflare Pages | Public directory holding favicon.svg, manifest.json, robots.txt, and Cloudflare Pages _headers and _redirects files. | public | `[{"at": "public/_headers:4", "has": "Cache-Control: public, max-age=31536000"}, {"at": "public/manifest.json:3", "has": "\"name\": \"qwik-project-name\""}]` | GET /* |  |  |  |  |  |
| Visitor | attore | external |  |  | Person browsing movies, TV shows, genres, people, and search results in a web browser. |  | `[{"at": "src/routes/search/index.tsx:87", "has": "Type something to search..."}]` |  | src/modules/Navbar/Navbar.tsx:14, src/routes/search/index.tsx:67 |  |  |  |  |
| Developer | attore | external |  |  | Person running local development, preview, build, or Cloudflare Pages deployment commands. |  | `[{"at": "package.json:16", "has": "\"dev\": \"vite --mode ssr\""}]` |  | package.json:10, README.md:59 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering streamed Qwik HTML, running the prefetch service worker, loading remote images, and triggering server$ RPC calls. |  | `[{"at": "src/components/RouterHead/RouterHead.tsx:13", "has": "width=device-width"}]` |  | src/components/RouterHead/RouterHead.tsx:13, src/routes/service-worker.ts:13 |  |  |  |  |
| TMDb | servizio o API | external |  |  | The Movie Database REST API (api.themoviedb.org/3) and image CDN (image.tmdb.org/t/p) supplying all catalog metadata, credits, videos, and artwork. |  | `[{"at": "src/services/tmdb.ts:18", "has": "https://api.themoviedb.org/3"}, {"at": "src/services/images.ts:3", "has": "https://image.tmdb.org/t/p"}]` |  | src/services/tmdb.ts:18, src/services/images.ts:3 | tmdb | piattaforma di integrazione | source of movie, TV show, genre, and person catalog data and images | server-side HTTPS REST API calls with API key and browser image fetches from image.tmdb.org |
| Cloudflare Pages | servizio o API | external |  |  | Edge platform running the compiled Qwik City fetch worker, caching HTML via Cloudflare-CDN-Cache-Control, and serving public static assets. |  | `[{"at": "adapters/cloudflare-pages/vite.config.ts:1", "has": "cloudflarePagesAdapter"}, {"at": "src/routes/layout.tsx:21", "has": "Cloudflare-CDN-Cache-Control"}]` |  | adapters/cloudflare-pages/vite.config.ts:1, src/entry.cloudflare-pages.tsx:11, public/_headers:1, package.json:15 | cloudflare.pages | provider | edge SSR hosting, CDN caching, and static asset serving | Qwik City Cloudflare Pages Vite adapter deployed with Wrangler CLI and _headers/_redirects files |
| Vercel Movies Proxy | servizio o API | external |  |  | External Vercel-hosted IPX proxy (movies-proxy.vercel.app) serving WebP thumbnails for movie videos. |  | `[{"at": "src/routes/movie/[movieId]/videos/index.tsx:21", "has": "movies-proxy.vercel.app"}]` |  | src/routes/movie/[movieId]/videos/index.tsx:21 | vercel | provider | image proxy for YouTube video thumbnails | browser HTTPS image requests to movies-proxy.vercel.app |
| Google Fonts | servizio o API | external |  |  | Google Fonts hosts preconnected in RouterHead on every page, although global.css uses only system fonts and loads no font stylesheet. |  | `[{"at": "src/components/RouterHead/RouterHead.tsx:16", "has": "fonts.googleapis.com"}, {"at": "src/components/RouterHead/RouterHead.tsx:17", "has": "fonts.gstatic.com"}]` |  | src/components/RouterHead/RouterHead.tsx:16, src/components/RouterHead/RouterHead.tsx:17 |  | provider | preconnected web font origin (no stylesheet requested) | HTML link rel=preconnect hints in document head |

## 4. Flows

### Home catalog browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, App shell, Home, TMDB client, TMDb |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Home | GET / |
| controllo dell'interfaccia | App shell | Home link in Navbar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Home | featured trending hero and trending movie and TV carousels, or 302 redirect to /404/ on error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Home | request to open the home page | attiva | src/routes/index.tsx:17 | useContentLoader |
| 2 | App shell | Home | navigation from Home icon in Navbar | chiama | src/modules/Navbar/Navbar.tsx:14 | href={paths.index} |
| 3 | Home | TMDB client | parallel requests for weekly trending movies and TV shows | chiama | src/routes/index.tsx:22 | getTrendingMovie |
| 4 | TMDB client | TMDb | GET trending/movie/week and trending/tv/week with VITE_TMDB_API_KEY | chiama | src/services/tmdb.ts:41 | await fetch(url) |
| 5 | TMDb | TMDB client | trending movie and TV show collections | trasferisce | src/services/tmdb.ts:49 | response.json() |
| 6 | TMDB client | Home | trending collections and one randomly chosen hero title | trasferisce | src/routes/index.tsx:30 | return { movies, random, tv } |
| 7 | Home | App shell | hero item and trending collections for hero, carousels, and footer | chiama | src/routes/index.tsx:51 | <MediaCarousel |
| 8 | App shell | TMDb | browser image requests for hero backdrops and card posters | usa | src/services/images.ts:3 | https://image.tmdb.org/t/p |
| 9 | Home | Visitor | rendered home page with featured hero and trending carousels | trasferisce | src/routes/index.tsx:40 | overflow-y-scroll |

### Movies catalog browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, App shell, Movies, TMDB client, TMDb |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell | Movies link in Navbar |
| rotta | Movies | GET /movie/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Movies | featured movie hero and popular, top-rated, and now-playing movie carousels |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | App shell | click on Movies navigation icon | attiva | src/modules/Navbar/Navbar.tsx:20 | aria-label="Movies" |
| 2 | App shell | Movies | navigation to /movie/ | chiama | src/modules/Navbar/Navbar.tsx:19 | href={paths.movies} |
| 3 | Movies | TMDB client | parallel requests for popular, top-rated, and now-playing movies | chiama | src/routes/movie/(all)/index.tsx:14 | getMovies({ context, page: 1, query: "popular" }) |
| 4 | TMDB client | TMDb | GET movie/popular, movie/top_rated, and movie/now_playing | chiama | src/services/tmdb.ts:104 | path: `movie/${query}` |
| 5 | TMDb | TMDB client | popular, top-rated, and now-playing movie lists | trasferisce | src/services/tmdb.ts:49 | response.json() |
| 6 | TMDB client | Movies | movie collections and random featured movie | trasferisce | src/routes/movie/(all)/index.tsx:23 | return { nowPlaying, popular, random, topRated } |
| 7 | Movies | Visitor | rendered movies hub with hero and three carousels | trasferisce | src/routes/movie/(all)/index.tsx:33 | <MovieHero |

### Movie category browsing and infinite scroll

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, App shell, Movie category, TMDB client, TMDb |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Movie category | GET /movie/categories/[name]/ |
| controllo dell'interfaccia | App shell | Explore All link and document scroll in MediaGrid |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Movie category | infinite-scrolling movie grid, or 302 redirect to /404/ on invalid category or error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | App shell | click on Explore All on a movie carousel | attiva | src/modules/MediaGrid/MediaGrid.tsx:56 | Explore All |
| 2 | App shell | Movie category | navigation to /movie/categories/[name]/ | chiama | src/modules/MediaGrid/MediaGrid.tsx:54 | href={props.viewAllHref} |
| 3 | Movie category | TMDB client | initial page-1 request for trending or named movie category | chiama | src/routes/movie/categories/[name]/index.tsx:31 | getMovies({ context, page: 1, query: name }) |
| 4 | TMDB client | TMDb | GET trending/movie/week or movie/{name} with page parameter | chiama | src/services/tmdb.ts:102 | fetchTMDB<Collection<MovieBase>> |
| 5 | TMDb | TMDB client | paginated movie category collection | trasferisce | src/services/tmdb.ts:49 | response.json() |
| 6 | TMDB client | Movie category | page of category movies and total_pages | trasferisce | src/routes/movie/categories/[name]/index.tsx:32 | return movies; |
| 7 | Visitor | App shell | scroll near bottom of the media grid | attiva | src/modules/MediaGrid/MediaGrid.tsx:113 | document:onScroll$ |
| 8 | App shell | Movie category | onMore$ callback invoking server$ getMore RPC for next page | chiama | src/routes/movie/categories/[name]/index.tsx:81 | await getMore(currentPage.value + 1) |
| 9 | Movie category | TMDB client | paginated category fetch from server$ getMore | chiama | src/routes/movie/categories/[name]/index.tsx:51 | getMovies({ context, ...parseResult }) |
| 10 | Movie category | Visitor | movie category grid appended with newly loaded movie cards | trasferisce | src/routes/movie/categories/[name]/index.tsx:83 | collection.value = [...collection.value, ...newMedia] |

### Movie detail and media gallery viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, App shell, Movie details, TMDB client, TMDb, Vercel Movies Proxy |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Movie details | GET /movie/[movieId]/, /movie/[movieId]/videos/, and /movie/[movieId]/photos/ |
| controllo dell'interfaccia | Movie details | Overview, Videos, and Photos tabs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Movie details | tabbed movie detail page with overview, video links, and photo galleries, or 302 redirect to /404/ on error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | App shell | click on a movie card or featured movie hero | attiva | src/modules/MediaGrid/MediaGrid.tsx:19 | paths.media(props.media.media_type, props.media.id) |
| 2 | App shell | Movie details | navigation to /movie/[movieId]/ | chiama | src/modules/MediaGrid/MediaGrid.tsx:19 | paths.media(props.media.media_type, props.media.id) |
| 3 | Visitor | Movie details | click on Overview, Videos, or Photos tab | attiva | src/routes/movie/[movieId]/layout.tsx:58 | href={videoHref} |
| 4 | Movie details | TMDB client | validated numeric movieId for detail fetch | chiama | src/routes/movie/[movieId]/layout.tsx:21 | getMovie({ |
| 5 | TMDB client | TMDb | GET movie/{id} with videos, credits, images, and external_ids | chiama | src/services/tmdb.ts:88 | append_to_response: "videos,credits,images,external_ids" |
| 6 | TMDb | TMDB client | movie record with videos, credits, images, and external IDs | trasferisce | src/services/tmdb.ts:49 | response.json() |
| 7 | TMDB client | Movie details | movie details, credits, videos, images, and external IDs | trasferisce | src/routes/movie/[movieId]/layout.tsx:26 | return movie; |
| 8 | Movie details | TMDb | browser requests for backdrop and poster images on Photos tab | usa | src/routes/movie/[movieId]/photos/index.tsx:24 | getImageSet(backdrop, "500") |
| 9 | Movie details | Vercel Movies Proxy | browser requests for WebP YouTube thumbnails on Videos tab | usa | src/routes/movie/[movieId]/videos/index.tsx:21 | movies-proxy.vercel.app |
| 10 | Vercel Movies Proxy | Movie details | WebP YouTube video thumbnail images | trasferisce | src/routes/movie/[movieId]/videos/index.tsx:21 | movies-proxy.vercel.app |
| 11 | Movie details | Visitor | movie hero, Overview/Videos/Photos tabs, metadata, cast, video cards, and photo galleries | trasferisce | src/routes/movie/[movieId]/layout.tsx:55 | Overview |

### TV shows catalog and category browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, App shell, TV shows, TV show category, TMDB client, TMDb |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell | TV link in Navbar |
| rotta | TV shows | GET /tv/ |
| rotta | TV show category | GET /tv/categories/[name]/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | TV shows | TV shows hub with hero and four carousels |
| shown value | TV show category | infinite-scrolling TV category grid, or 302 redirect to /404/ on error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | App shell | click on TV navigation icon | attiva | src/modules/Navbar/Navbar.tsx:25 | aria-label="TV" |
| 2 | App shell | TV shows | navigation to /tv/ | chiama | src/modules/Navbar/Navbar.tsx:24 | href={paths.tv} |
| 3 | TV shows | TMDB client | parallel requests for popular, top-rated, on-the-air, and airing-today TV shows | chiama | src/routes/tv/(all)/index.tsx:14 | getTvShows({ context, page: 1, query: "popular" }) |
| 4 | TMDB client | TMDb | GET tv/{query} and trending/tv/week | chiama | src/services/tmdb.ts:140 | path: `tv/${query}` |
| 5 | TMDb | TMDB client | TV show category collections | trasferisce | src/services/tmdb.ts:49 | response.json() |
| 6 | TMDB client | TV shows | TV category collections and random featured TV show | trasferisce | src/routes/tv/(all)/index.tsx:24 | return { airingToday, onTheAir, popular, random, topRated } |
| 7 | TV shows | TV show category | Explore All link to /tv/categories/[name]/ | chiama | src/routes/tv/(all)/index.tsx:38 | paths.tvCategory("popular") |
| 8 | TV show category | TMDB client | initial load and server$ getMore paginated fetch | chiama | src/routes/tv/categories/[name]/index.tsx:51 | getTvShows({ context, ...parseResult }) |
| 9 | TMDB client | TV show category | paginated TV show list and total_pages | trasferisce | src/routes/tv/categories/[name]/index.tsx:32 | return movies; |
| 10 | TV shows | Visitor | featured TV hero and four category carousels | trasferisce | src/routes/tv/(all)/index.tsx:33 | <TvHero |
| 11 | TV show category | Visitor | infinite-scrolling TV category grid | trasferisce | src/routes/tv/categories/[name]/index.tsx:75 | <MediaGrid |

### TV show detail viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, App shell, TV show details, TMDB client, TMDb |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | TV show details | GET /tv/[tvId]/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | TV show details | TV show detail page, or 302 redirect to /404/ on invalid ID or error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | App shell | click on a TV show card or hero | attiva | src/modules/MediaGrid/MediaGrid.tsx:19 | paths.media(props.media.media_type, props.media.id) |
| 2 | App shell | TV show details | navigation to /tv/[tvId]/ | chiama | src/modules/MediaGrid/MediaGrid.tsx:19 | paths.media(props.media.media_type, props.media.id) |
| 3 | TV show details | TMDB client | validated numeric tvId for detail fetch | chiama | src/routes/tv/[tvId]/index.tsx:22 | getTvShow({ |
| 4 | TMDB client | TMDb | GET tv/{id} with credits and external_ids | chiama | src/services/tmdb.ts:124 | append_to_response: "credits,external_ids" |
| 5 | TMDb | TMDB client | TV show details record | trasferisce | src/services/tmdb.ts:49 | response.json() |
| 6 | TMDB client | TV show details | TV show details, credits, and external IDs | trasferisce | src/routes/tv/[tvId]/index.tsx:26 | return tvShow; |
| 7 | TV show details | Visitor | TV hero, metadata card, external links, and cast carousel | trasferisce | src/routes/tv/[tvId]/index.tsx:38 | <MovieInfoCard |

### Genre catalog browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, App shell, Movie genre, TV show genre, TMDB client, TMDb |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell | Genre link in MovieInfoCard |
| rotta | Movie genre | GET /genre/[genreId]/movie/ |
| rotta | TV show genre | GET /genre/[genreId]/tv/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Movie genre | paginated movie genre grid, or 302 redirect to /404/ on invalid genreId |
| shown value | TV show genre | paginated TV show genre grid, or 302 redirect to /404/ on invalid genreId |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | App shell | click on a genre link in MovieInfoCard | attiva | src/modules/MovieInfoCard/MovieInfoCard.tsx:99 | paths.genre(props.media.media_type, genre.id) |
| 2 | App shell | Movie genre | navigation to /genre/[genreId]/movie/ | chiama | src/utils/paths.ts:5 | `/genre/${id}/${mediaType}/` |
| 3 | App shell | TV show genre | navigation to /genre/[genreId]/tv/ | chiama | src/utils/paths.ts:5 | `/genre/${id}/${mediaType}/` |
| 4 | Movie genre | TMDB client | initial load and server$ getMore genre discovery for movies | chiama | src/routes/genre/[genreId]/movie/index.tsx:19 | getMediaByGenre({ |
| 5 | TV show genre | TMDB client | initial load and server$ getMore genre discovery for TV shows | chiama | src/routes/genre/[genreId]/tv/index.tsx:19 | getMediaByGenre({ |
| 6 | TMDB client | TMDb | GET discover/{media} with with_genres and follow-up GET {media}/{firstId} to resolve genre name | chiama | src/services/tmdb.ts:206 | path: `discover/${media}` |
| 7 | TMDb | TMDB client | discovered genre titles and first item genre metadata | trasferisce | src/services/tmdb.ts:224 | return { ...result, genre: found, results } |
| 8 | TMDB client | Movie genre | discovered movie collection and resolved genre label | trasferisce | src/routes/genre/[genreId]/movie/index.tsx:48 | const movies = useGenreMovies() |
| 9 | TMDB client | TV show genre | discovered TV show collection and resolved genre label | trasferisce | src/routes/genre/[genreId]/tv/index.tsx:48 | const tvShows = useGenreTvShowsLoader() |
| 10 | Movie genre | Visitor | infinite-scrolling movie genre grid | trasferisce | src/routes/genre/[genreId]/movie/index.tsx:61 | <MediaGrid |
| 11 | TV show genre | Visitor | infinite-scrolling TV show genre grid | trasferisce | src/routes/genre/[genreId]/tv/index.tsx:61 | <MediaGrid |

### Person profile viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, App shell, Person details, TMDB client, TMDb |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell | Director link in MovieInfoCard or cast card in PersonCarousel |
| rotta | Person details | GET /person/[personId]/ |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Person details | person biography and filmography grid, or 302 redirect to /404/ on invalid ID or error |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | App shell | click on a director link or cast carousel card | attiva | src/modules/PersonCarousel/PersonCarousel.tsx:13 | paths.person(props.media.id) |
| 2 | App shell | Person details | navigation to /person/[personId]/ | chiama | src/modules/MovieInfoCard/MovieInfoCard.tsx:71 | paths.person(person.id) |
| 3 | Person details | TMDB client | validated numeric personId for profile fetch | chiama | src/routes/person/[personId]/index.tsx:21 | getPerson({ context, id: parseResult.data.personId }) |
| 4 | TMDB client | TMDb | GET person/{id} with combined_credits and external_ids | chiama | src/services/tmdb.ts:160 | append_to_response: "combined_credits,external_ids" |
| 5 | TMDb | TMDB client | person biography, external IDs, and combined credits | trasferisce | src/services/tmdb.ts:49 | response.json() |
| 6 | TMDB client | Person details | person biography, external IDs, and cast/crew credits | trasferisce | src/routes/person/[personId]/index.tsx:22 | return person; |
| 7 | Person details | Visitor | person hero and combined filmography grid | trasferisce | src/routes/person/[personId]/index.tsx:33 | <PersonHero |

### Catalog search and infinite scroll

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, App shell, Search, TMDB client, TMDb |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | App shell | Search link in Navbar |
| rotta | Search | GET /search/?query= |
| controllo dell'interfaccia | Search | Search form submit button |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Search | infinite-scrolling multi-media search results grid |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | App shell | click on Search navigation icon | attiva | src/modules/Navbar/Navbar.tsx:30 | aria-label="Search" |
| 2 | App shell | Search | navigation to /search/ | chiama | src/modules/Navbar/Navbar.tsx:29 | href={paths.search} |
| 3 | Visitor | Search | submission of query string in search form | attiva | src/routes/search/index.tsx:67 | type="submit" |
| 4 | Search | TMDB client | query string and page number from useSearchLoader or server$ getMore | chiama | src/routes/search/index.tsx:23 | search({ context, page: 1, query }) |
| 5 | TMDB client | TMDb | GET search/multi with query and page | chiama | src/services/tmdb.ts:176 | path: "search/multi" |
| 6 | TMDb | TMDB client | multi-media search results collection | trasferisce | src/services/tmdb.ts:49 | response.json() |
| 7 | TMDB client | Search | matching titles and total page count | trasferisce | src/routes/search/index.tsx:25 | return { query, ...result } |
| 8 | App shell | Search | scroll-triggered onMore$ calling server$ getMore | chiama | src/routes/search/index.tsx:79 | await getMore(currentPage.value + 1) |
| 9 | Search | Visitor | rendered search results grid or search prompt | trasferisce | src/routes/search/index.tsx:73 | <MediaGrid |

### Document head preconnect and service worker prefetching

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Browser, App shell, Static assets and edge headers, Google Fonts, Prefetch service worker |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | App shell | every SSR page rendered through src/root.tsx |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Prefetch service worker | service worker installed and claiming browser clients for Qwik chunk prefetching |
| returned value | Static assets and edge headers | manifest.json and favicon.svg delivered to Browser |
| emitted event | Google Fonts | browser preconnect established without loading any font stylesheet |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | App shell | rendering of root HTML document and RouterHead | chiama | src/root.tsx:25 | <RouterHead /> |
| 2 | App shell | Static assets and edge headers | requests for /manifest.json and /favicon.svg | usa | src/root.tsx:24 | href="/manifest.json" |
| 3 | App shell | Google Fonts | preconnect hints to fonts.googleapis.com and fonts.gstatic.com | usa | src/components/RouterHead/RouterHead.tsx:16 | fonts.googleapis.com |
| 4 | App shell | Prefetch service worker | registration of Qwik prefetch service worker | attiva | src/root.tsx:29 | <ServiceWorkerRegister /> |
| 5 | Prefetch service worker | Browser | service worker installation, activation, and Qwik bundle prefetching | chiama | src/routes/service-worker.ts:13 | setupServiceWorker() |

### Server-side rendering and edge caching

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Cloudflare Pages, SSR and runtime entries, App shell, Static assets and edge headers |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | SSR and runtime entries | every HTTP request served on Cloudflare Pages |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Cloudflare Pages | streamed HTML response cached at edge and browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cloudflare Pages | SSR and runtime entries | incoming HTTP request routed to Cloudflare Pages fetch handler | chiama | src/entry.cloudflare-pages.tsx:22 | createQwikCity({ render, qwikCityPlan, manifest }) |
| 2 | SSR and runtime entries | App shell | streaming SSR of Root and execution of layout onGet handler | chiama | src/entry.ssr.tsx:18 | renderToStream(<Root /> |
| 3 | App shell | Cloudflare Pages | Cache-Control and Cloudflare-CDN-Cache-Control headers (1d maxAge, 7d stale-while-revalidate) | trasferisce | src/routes/layout.tsx:21 | Cloudflare-CDN-Cache-Control |
| 4 | Static assets and edge headers | Cloudflare Pages | immutable static cache headers and pages.dev noindex directive | legge | public/_headers:4 | Cache-Control: public, max-age=31536000 |

### Build and Cloudflare Pages deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, SSR and runtime entries, Static assets and edge headers, Cloudflare Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | SSR and runtime entries | qwik build and wrangler pages deploy ./dist |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Cloudflare Pages | compiled edge worker and static assets published to Cloudflare Pages |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | SSR and runtime entries | Qwik client, Cloudflare Pages server, and TypeScript build commands | attiva | package.json:10 | "build": "qwik build" |
| 2 | Static assets and edge headers | SSR and runtime entries | static files and Cloudflare _headers/_redirects copied into dist | legge | adapters/cloudflare-pages/vite.config.ts:13 | cloudflarePagesAdapter() |
| 3 | SSR and runtime entries | Cloudflare Pages | compiled ./dist client, server worker, and static assets bundle | trasferisce | package.json:15 | wrangler pages deploy ./dist |
| 4 | Developer | Cloudflare Pages | deployment of ./dist bundle through Wrangler CLI | attiva | package.json:15 | wrangler pages deploy ./dist |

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

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | lint | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwik-city-movies | module | app | web | yes | . | pnpm | package.json | pnpm-lock.yaml | typescript, javascript, css | `[{"tool": "node", "version": ">=18.0.0", "declared_in": "package.json:5"}, {"tool": "pnpm", "version": "lockfile 6.0", "declared_in": "pnpm-lock.yaml:1"}]` | qwikjs, qwik-city, vite, typescript, tailwind, postcss, autoprefixer, clsx, zod, cloudflare.pages, wrangler, eslint, prettier, pnpm, node-fetch, undici | `{"command": "vite --mode ssr", "declared_in": "package.json:16", "port": null}` | `{"command": "qwik build", "declared_in": "package.json:10"}` | `{"command": "eslint \"src/**/*.ts*\"", "declared_in": "package.json:20"}` |  | Qwik City server-rendered web app for browsing and searching movies and TV shows from the TMDB API, deployable to Cloudflare Pages. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | url | image_url | used_by | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TMDb | servizio o API | src/services/tmdb.ts:18, src/services/images.ts:3 | tmdb | https://api.themoviedb.org/3 | https://image.tmdb.org/t/p | src/services/tmdb.ts::fetchTMDB, src/services/images.ts::getBackdrop, src/services/images.ts::getPoster, src/services/images.ts::getImage, src/services/images.ts::getProfile |  |
| Cloudflare Pages | servizio o API | adapters/cloudflare-pages/vite.config.ts:1, src/entry.cloudflare-pages.tsx:11, public/_headers:1, public/_redirects:1, package.json:15, package.json:22 | cloudflare.pages |  |  | src/entry.cloudflare-pages.tsx::fetch, src/routes/layout.tsx::onGet |  |
| Vercel Movies Proxy | servizio o API | src/routes/movie/[movieId]/videos/index.tsx:21 | vercel | https://movies-proxy.vercel.app |  | src/routes/movie/[movieId]/videos/index.tsx |  |
| Google Fonts | servizio o API | src/components/RouterHead/RouterHead.tsx:16, src/components/RouterHead/RouterHead.tsx:17 |  | https://fonts.googleapis.com |  | src/components/RouterHead/RouterHead.tsx::RouterHead | preconnect hints only; no font stylesheet is loaded |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | loader | middleware | static |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| page | qwik-city-movies | GET | / | src/routes/index.tsx | src/routes/index.tsx:36 | export default component$ | src/routes/index.tsx::useContentLoader | src/routes/layout.tsx::onGet |  |
| page | qwik-city-movies | GET | /movie/ | src/routes/movie/(all)/index.tsx | src/routes/movie/(all)/index.tsx:26 | export default component$ | src/routes/movie/(all)/index.tsx::useAllMoviesLoader | src/routes/layout.tsx::onGet |  |
| page | qwik-city-movies | GET | /movie/categories/[name]/ | src/routes/movie/categories/[name]/index.tsx | src/routes/movie/categories/[name]/index.tsx:56 | export default component$ | src/routes/movie/categories/[name]/index.tsx::useCategoryLoader | src/routes/layout.tsx::onGet |  |
| page | qwik-city-movies | GET | /movie/[movieId]/ | src/routes/movie/[movieId]/(overview)/index.tsx | src/routes/movie/[movieId]/(overview)/index.tsx:7 | export default component$ | src/routes/movie/[movieId]/layout.tsx::useMovieLoader | src/routes/layout.tsx::onGet |  |
| page | qwik-city-movies | GET | /movie/[movieId]/videos/ | src/routes/movie/[movieId]/videos/index.tsx | src/routes/movie/[movieId]/videos/index.tsx:5 | export default component$ | src/routes/movie/[movieId]/layout.tsx::useMovieLoader | src/routes/layout.tsx::onGet |  |
| page | qwik-city-movies | GET | /movie/[movieId]/photos/ | src/routes/movie/[movieId]/photos/index.tsx | src/routes/movie/[movieId]/photos/index.tsx:6 | export default component$ | src/routes/movie/[movieId]/layout.tsx::useMovieLoader | src/routes/layout.tsx::onGet |  |
| page | qwik-city-movies | GET | /tv/ | src/routes/tv/(all)/index.tsx | src/routes/tv/(all)/index.tsx:27 | export default component$ | src/routes/tv/(all)/index.tsx::useTvShowsLoader | src/routes/layout.tsx::onGet |  |
| page | qwik-city-movies | GET | /tv/categories/[name]/ | src/routes/tv/categories/[name]/index.tsx | src/routes/tv/categories/[name]/index.tsx:56 | export default component$ | src/routes/tv/categories/[name]/index.tsx::useTvShowCategoryLoader | src/routes/layout.tsx::onGet |  |
| page | qwik-city-movies | GET | /tv/[tvId]/ | src/routes/tv/[tvId]/index.tsx | src/routes/tv/[tvId]/index.tsx:32 | export default component$ | src/routes/tv/[tvId]/index.tsx::useTvShowLoader | src/routes/layout.tsx::onGet |  |
| page | qwik-city-movies | GET | /genre/[genreId]/movie/ | src/routes/genre/[genreId]/movie/index.tsx | src/routes/genre/[genreId]/movie/index.tsx:45 | export default component$ | src/routes/genre/[genreId]/movie/index.tsx::useGenreMovies | src/routes/layout.tsx::onGet |  |
| page | qwik-city-movies | GET | /genre/[genreId]/tv/ | src/routes/genre/[genreId]/tv/index.tsx | src/routes/genre/[genreId]/tv/index.tsx:45 | export default component$ | src/routes/genre/[genreId]/tv/index.tsx::useGenreTvShowsLoader | src/routes/layout.tsx::onGet |  |
| page | qwik-city-movies | GET | /person/[personId]/ | src/routes/person/[personId]/index.tsx | src/routes/person/[personId]/index.tsx:28 | export default component$ | src/routes/person/[personId]/index.tsx::usePersonLoader | src/routes/layout.tsx::onGet |  |
| page | qwik-city-movies | GET | /search/ | src/routes/search/index.tsx | src/routes/search/index.tsx:43 | export default component$ | src/routes/search/index.tsx::useSearchLoader | src/routes/layout.tsx::onGet |  |
| service worker | qwik-city-movies | GET | /service-worker.js | src/routes/service-worker.ts | src/routes/service-worker.ts:13 | setupServiceWorker |  |  |  |
| static files | qwik-city-movies | GET | /* |  | public |  |  |  | public |

### page

| module | template | route | title | layout | components | rendered_by |
| --- | --- | --- | --- | --- | --- | --- |
| qwik-city-movies | src/routes/index.tsx | / | Qwik City Movies | src/routes/layout.tsx | TvHero, MovieHero, MediaCarousel, Footer | src/routes/index.tsx |
| qwik-city-movies | src/routes/movie/(all)/index.tsx | /movie/ | Qwik City Movies | src/routes/layout.tsx | MovieHero, MediaCarousel, Footer | src/routes/movie/(all)/index.tsx |
| qwik-city-movies | src/routes/movie/categories/[name]/index.tsx | /movie/categories/[name]/ | Qwik City Movies | src/routes/layout.tsx | MediaGrid | src/routes/movie/categories/[name]/index.tsx |
| qwik-city-movies | src/routes/movie/[movieId]/(overview)/index.tsx | /movie/[movieId]/ | Qwik City Movies | src/routes/movie/[movieId]/layout.tsx | MovieInfoCard, PersonCarousel | src/routes/movie/[movieId]/(overview)/index.tsx |
| qwik-city-movies | src/routes/movie/[movieId]/videos/index.tsx | /movie/[movieId]/videos/ | Qwik City Movies | src/routes/movie/[movieId]/layout.tsx |  | src/routes/movie/[movieId]/videos/index.tsx |
| qwik-city-movies | src/routes/movie/[movieId]/photos/index.tsx | /movie/[movieId]/photos/ | Qwik City Movies | src/routes/movie/[movieId]/layout.tsx |  | src/routes/movie/[movieId]/photos/index.tsx |
| qwik-city-movies | src/routes/tv/(all)/index.tsx | /tv/ | TV - Qwik City Movies | src/routes/layout.tsx | TvHero, MediaCarousel, Footer | src/routes/tv/(all)/index.tsx |
| qwik-city-movies | src/routes/tv/categories/[name]/index.tsx | /tv/categories/[name]/ | Qwik City Movies | src/routes/layout.tsx | MediaGrid | src/routes/tv/categories/[name]/index.tsx |
| qwik-city-movies | src/routes/tv/[tvId]/index.tsx | /tv/[tvId]/ | Qwik City Movies | src/routes/layout.tsx | TvHero, MovieInfoCard, PersonCarousel, Footer | src/routes/tv/[tvId]/index.tsx |
| qwik-city-movies | src/routes/genre/[genreId]/movie/index.tsx | /genre/[genreId]/movie/ | {genre.name} Tv Shows - Qwik City Movies (source typo) | src/routes/layout.tsx | MediaGrid | src/routes/genre/[genreId]/movie/index.tsx |
| qwik-city-movies | src/routes/genre/[genreId]/tv/index.tsx | /genre/[genreId]/tv/ | {genre.name} Tv Shows - Qwik City Movies | src/routes/layout.tsx | MediaGrid | src/routes/genre/[genreId]/tv/index.tsx |
| qwik-city-movies | src/routes/person/[personId]/index.tsx | /person/[personId]/ | Qwik City Movies | src/routes/layout.tsx | PersonHero, MediaGrid, Footer | src/routes/person/[personId]/index.tsx |
| qwik-city-movies | src/routes/search/index.tsx | /search/ | Search - Qwik City Movies | src/routes/layout.tsx | MediaGrid | src/routes/search/index.tsx |

### layout

| module | template | at | components |
| --- | --- | --- | --- |
| qwik-city-movies | src/root.tsx | src/root.tsx:11 | QwikCityProvider, RouterHead, RouterOutlet, ServiceWorkerRegister |
| qwik-city-movies | src/routes/layout.tsx | src/routes/layout.tsx:25 | Navbar |
| qwik-city-movies | src/routes/movie/[movieId]/layout.tsx | src/routes/movie/[movieId]/layout.tsx:32 | MovieHero, Footer |

### route_loader

| module | symbol | at | route |
| --- | --- | --- | --- |
| qwik-city-movies | src/routes/index.tsx::useContentLoader | src/routes/index.tsx:17 | / |
| qwik-city-movies | src/routes/movie/(all)/index.tsx::useAllMoviesLoader | src/routes/movie/(all)/index.tsx:10 | /movie/ |
| qwik-city-movies | src/routes/movie/[movieId]/layout.tsx::useMovieLoader | src/routes/movie/[movieId]/layout.tsx:9 | /movie/[movieId]/* |
| qwik-city-movies | src/routes/movie/categories/[name]/index.tsx::useCategoryLoader | src/routes/movie/categories/[name]/index.tsx:15 | /movie/categories/[name]/ |
| qwik-city-movies | src/routes/tv/(all)/index.tsx::useTvShowsLoader | src/routes/tv/(all)/index.tsx:10 | /tv/ |
| qwik-city-movies | src/routes/tv/[tvId]/index.tsx::useTvShowLoader | src/routes/tv/[tvId]/index.tsx:10 | /tv/[tvId]/ |
| qwik-city-movies | src/routes/tv/categories/[name]/index.tsx::useTvShowCategoryLoader | src/routes/tv/categories/[name]/index.tsx:15 | /tv/categories/[name]/ |
| qwik-city-movies | src/routes/genre/[genreId]/movie/index.tsx::useGenreMovies | src/routes/genre/[genreId]/movie/index.tsx:8 | /genre/[genreId]/movie/ |
| qwik-city-movies | src/routes/genre/[genreId]/tv/index.tsx::useGenreTvShowsLoader | src/routes/genre/[genreId]/tv/index.tsx:8 | /genre/[genreId]/tv/ |
| qwik-city-movies | src/routes/person/[personId]/index.tsx::usePersonLoader | src/routes/person/[personId]/index.tsx:9 | /person/[personId]/ |
| qwik-city-movies | src/routes/search/index.tsx::useSearchLoader | src/routes/search/index.tsx:14 | /search/ |

### server_function

| module | symbol | at | used_by |
| --- | --- | --- | --- |
| qwik-city-movies | src/routes/movie/categories/[name]/index.tsx::getMore | src/routes/movie/categories/[name]/index.tsx:38 | src/routes/movie/categories/[name]/index.tsx:81 |
| qwik-city-movies | src/routes/tv/categories/[name]/index.tsx::getMore | src/routes/tv/categories/[name]/index.tsx:38 | src/routes/tv/categories/[name]/index.tsx:81 |
| qwik-city-movies | src/routes/genre/[genreId]/movie/index.tsx::getMore | src/routes/genre/[genreId]/movie/index.tsx:27 | src/routes/genre/[genreId]/movie/index.tsx:67 |
| qwik-city-movies | src/routes/genre/[genreId]/tv/index.tsx::getMore | src/routes/genre/[genreId]/tv/index.tsx:27 | src/routes/genre/[genreId]/tv/index.tsx:67 |
| qwik-city-movies | src/routes/search/index.tsx::getMore | src/routes/search/index.tsx:28 | src/routes/search/index.tsx:79 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| qwik-city-movies | src/routes/layout.tsx::onGet | src/routes/layout.tsx:5 | sets Cache-Control and Cloudflare-CDN-Cache-Control on every GET page request |

### action

| label | in | at | does |
| --- | --- | --- | --- |
| Home | src/modules/Navbar/Navbar.tsx | src/modules/Navbar/Navbar.tsx:14 | GET / |
| Movies | src/modules/Navbar/Navbar.tsx | src/modules/Navbar/Navbar.tsx:19 | GET /movie/ |
| TV | src/modules/Navbar/Navbar.tsx | src/modules/Navbar/Navbar.tsx:24 | GET /tv/ |
| Search | src/modules/Navbar/Navbar.tsx | src/modules/Navbar/Navbar.tsx:29 | GET /search/ |
| Featured TV hero | src/routes/index.tsx | src/routes/index.tsx:42 | GET /tv/[tvId]/ |
| Featured movie hero | src/routes/index.tsx | src/routes/index.tsx:47 | GET /movie/[movieId]/ |
| Featured movie hero (Movies hub) | src/routes/movie/(all)/index.tsx | src/routes/movie/(all)/index.tsx:32 | GET /movie/[movieId]/ |
| Featured TV hero (TV hub) | src/routes/tv/(all)/index.tsx | src/routes/tv/(all)/index.tsx:32 | GET /tv/[tvId]/ |
| Media card | src/modules/MediaGrid/MediaGrid.tsx | src/modules/MediaGrid/MediaGrid.tsx:18 | GET /movie/[movieId]/ or GET /tv/[tvId]/ |
| Explore All (carousel header) | src/modules/MediaGrid/MediaGrid.tsx | src/modules/MediaGrid/MediaGrid.tsx:52 | GET /movie/categories/[name]/ or GET /tv/categories/[name]/ |
| Explore All (carousel tail) | src/modules/MediaGrid/MediaGrid.tsx | src/modules/MediaGrid/MediaGrid.tsx:67 | GET /movie/categories/[name]/ or GET /tv/categories/[name]/ |
| Infinite scroll pagination | src/modules/MediaGrid/MediaGrid.tsx | src/modules/MediaGrid/MediaGrid.tsx:113 | invokes onMore$ callback calling route server$ getMore |
| Overview tab | src/routes/movie/[movieId]/layout.tsx | src/routes/movie/[movieId]/layout.tsx:45 | GET /movie/[movieId]/ |
| Videos tab | src/routes/movie/[movieId]/layout.tsx | src/routes/movie/[movieId]/layout.tsx:57 | GET /movie/[movieId]/videos/ |
| Photos tab | src/routes/movie/[movieId]/layout.tsx | src/routes/movie/[movieId]/layout.tsx:69 | GET /movie/[movieId]/photos/ |
| Watch video on YouTube | src/routes/movie/[movieId]/videos/index.tsx | src/routes/movie/[movieId]/videos/index.tsx:11 | opens https://www.youtube.com/watch?v={video.key} |
| Director link | src/modules/MovieInfoCard/MovieInfoCard.tsx | src/modules/MovieInfoCard/MovieInfoCard.tsx:71 | GET /person/[personId]/ |
| Genre link | src/modules/MovieInfoCard/MovieInfoCard.tsx | src/modules/MovieInfoCard/MovieInfoCard.tsx:98 | GET /genre/[genreId]/movie/ or GET /genre/[genreId]/tv/ |
| Cast member card | src/modules/PersonCarousel/PersonCarousel.tsx | src/modules/PersonCarousel/PersonCarousel.tsx:13 | GET /person/[personId]/ |
| Search submit | src/routes/search/index.tsx | src/routes/search/index.tsx:67 | GET /search/?query= |
| Twitter account | src/modules/ExternalLinks/ExternalLinks.tsx | src/modules/ExternalLinks/ExternalLinks.tsx:43 | opens https://twitter.com/{twitter_id} |
| Facebook account | src/modules/ExternalLinks/ExternalLinks.tsx | src/modules/ExternalLinks/ExternalLinks.tsx:50 | opens https://facebook.com/{facebook_id} |
| Instagram account | src/modules/ExternalLinks/ExternalLinks.tsx | src/modules/ExternalLinks/ExternalLinks.tsx:57 | opens https://instagram.com/{instagram_id} |
| IMDb account | src/modules/ExternalLinks/ExternalLinks.tsx | src/modules/ExternalLinks/ExternalLinks.tsx:64 | opens https://www.imdb.com/{name\|title}/{imdb_id} |
| Homepage | src/modules/ExternalLinks/ExternalLinks.tsx | src/modules/ExternalLinks/ExternalLinks.tsx:73 | opens external homepage URL from TMDB record |
| Qwik link | src/modules/Footer/Footer.tsx | src/modules/Footer/Footer.tsx:12 | opens https://qwik.builder.io/ |
| Nuxt Movies link | src/modules/Footer/Footer.tsx | src/modules/Footer/Footer.tsx:21 | opens https://movies.nuxt.space/ |
| TMDB API link | src/modules/Footer/Footer.tsx | src/modules/Footer/Footer.tsx:25 | opens https://www.themoviedb.org/documentation/api |
| GitHub repository link | src/modules/Footer/Footer.tsx | src/modules/Footer/Footer.tsx:31 | opens https://github.com/wmalarski/qwik-city-movies |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| qwik-city-movies | src/entry.ssr.tsx | src/entry.ssr.tsx:17 | streaming SSR entry point called by dev, preview, and Cloudflare Pages adapters |
| qwik-city-movies | src/entry.cloudflare-pages.tsx::fetch | src/entry.cloudflare-pages.tsx:22 | Cloudflare Pages worker fetch handler built by adapters/cloudflare-pages/vite.config.ts |
| qwik-city-movies | src/entry.preview.tsx | src/entry.preview.tsx:20 | Node middleware entry point for vite preview |
| qwik-city-movies | src/entry.dev.tsx | src/entry.dev.tsx:15 | client-only development render entry point |
| qwik-city-movies | src/root.tsx | src/root.tsx:11 | root QwikCityProvider document component |

### event

| module | what | symbol | at |
| --- | --- | --- | --- |
| qwik-city-movies | service worker install event calling self.skipWaiting() | src/routes/service-worker.ts | src/routes/service-worker.ts:15 |
| qwik-city-movies | service worker activate event calling self.clients.claim() | src/routes/service-worker.ts | src/routes/service-worker.ts:17 |
| qwik-city-movies | throttled document scroll listener triggering infinite scroll onMore$ | src/modules/MediaGrid/MediaGrid.tsx::MediaGrid | src/modules/MediaGrid/MediaGrid.tsx:113 |

## 10. Routes and their callers

| module | method | path | caller | handler | how | address | static |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qwik-city-movies | GET | / | src/modules/Navbar/Navbar.tsx:14 | src/routes/index.tsx |  |  |  |
| qwik-city-movies | GET | /movie/ | src/modules/Navbar/Navbar.tsx:19 | src/routes/movie/(all)/index.tsx |  |  |  |
| qwik-city-movies | GET | /tv/ | src/modules/Navbar/Navbar.tsx:24 | src/routes/tv/(all)/index.tsx |  |  |  |
| qwik-city-movies | GET | /search/ | src/modules/Navbar/Navbar.tsx:29 | src/routes/search/index.tsx |  |  |  |
| qwik-city-movies | GET | /search/ | src/routes/search/index.tsx:58 | src/routes/search/index.tsx | HTML form GET submission with query input |  |  |
| qwik-city-movies | GET | /tv/[tvId]/ | src/routes/index.tsx:42 | src/routes/tv/[tvId]/index.tsx |  |  |  |
| qwik-city-movies | GET | /movie/[movieId]/ | src/routes/index.tsx:47 | src/routes/movie/[movieId]/(overview)/index.tsx |  |  |  |
| qwik-city-movies | GET | /movie/categories/[name]/ | src/routes/index.tsx:54 | src/routes/movie/categories/[name]/index.tsx |  | /movie/categories/trending/ |  |
| qwik-city-movies | GET | /tv/categories/[name]/ | src/routes/index.tsx:59 | src/routes/tv/categories/[name]/index.tsx |  | /tv/categories/trending/ |  |
| qwik-city-movies | GET | /movie/[movieId]/ | src/routes/movie/(all)/index.tsx:32 | src/routes/movie/[movieId]/(overview)/index.tsx |  |  |  |
| qwik-city-movies | GET | /movie/categories/[name]/ | src/routes/movie/(all)/index.tsx:39 | src/routes/movie/categories/[name]/index.tsx |  | /movie/categories/popular/ |  |
| qwik-city-movies | GET | /movie/categories/[name]/ | src/routes/movie/(all)/index.tsx:44 | src/routes/movie/categories/[name]/index.tsx |  | /movie/categories/top_rated/ |  |
| qwik-city-movies | GET | /movie/categories/[name]/ | src/routes/movie/(all)/index.tsx:49 | src/routes/movie/categories/[name]/index.tsx |  | /movie/categories/now_playing/ |  |
| qwik-city-movies | GET | /tv/[tvId]/ | src/routes/tv/(all)/index.tsx:32 | src/routes/tv/[tvId]/index.tsx |  |  |  |
| qwik-city-movies | GET | /tv/categories/[name]/ | src/routes/tv/(all)/index.tsx:38 | src/routes/tv/categories/[name]/index.tsx |  | /tv/categories/popular/ |  |
| qwik-city-movies | GET | /tv/categories/[name]/ | src/routes/tv/(all)/index.tsx:43 | src/routes/tv/categories/[name]/index.tsx |  | /tv/categories/top_rated/ |  |
| qwik-city-movies | GET | /tv/categories/[name]/ | src/routes/tv/(all)/index.tsx:48 | src/routes/tv/categories/[name]/index.tsx |  | /tv/categories/on_the_air/ |  |
| qwik-city-movies | GET | /tv/categories/[name]/ | src/routes/tv/(all)/index.tsx:53 | src/routes/tv/categories/[name]/index.tsx |  | /tv/categories/airing_today/ |  |
| qwik-city-movies | GET | /movie/[movieId]/ | src/modules/MediaGrid/MediaGrid.tsx:19 | src/routes/movie/[movieId]/(overview)/index.tsx | when media.media_type is movie |  |  |
| qwik-city-movies | GET | /tv/[tvId]/ | src/modules/MediaGrid/MediaGrid.tsx:19 | src/routes/tv/[tvId]/index.tsx | when media.media_type is tv |  |  |
| qwik-city-movies | GET | /movie/[movieId]/ | src/routes/movie/[movieId]/layout.tsx:46 | src/routes/movie/[movieId]/(overview)/index.tsx |  |  |  |
| qwik-city-movies | GET | /movie/[movieId]/videos/ | src/routes/movie/[movieId]/layout.tsx:58 | src/routes/movie/[movieId]/videos/index.tsx |  |  |  |
| qwik-city-movies | GET | /movie/[movieId]/photos/ | src/routes/movie/[movieId]/layout.tsx:70 | src/routes/movie/[movieId]/photos/index.tsx |  |  |  |
| qwik-city-movies | GET | /person/[personId]/ | src/modules/MovieInfoCard/MovieInfoCard.tsx:71 | src/routes/person/[personId]/index.tsx |  |  |  |
| qwik-city-movies | GET | /person/[personId]/ | src/modules/PersonCarousel/PersonCarousel.tsx:13 | src/routes/person/[personId]/index.tsx |  |  |  |
| qwik-city-movies | GET | /genre/[genreId]/movie/ | src/modules/MovieInfoCard/MovieInfoCard.tsx:99 | src/routes/genre/[genreId]/movie/index.tsx | when media.media_type is movie |  |  |
| qwik-city-movies | GET | /genre/[genreId]/tv/ | src/modules/MovieInfoCard/MovieInfoCard.tsx:99 | src/routes/genre/[genreId]/tv/index.tsx | when media.media_type is tv |  |  |
| qwik-city-movies | GET | /* | src/root.tsx:24 |  |  | /manifest.json | public/manifest.json |
| qwik-city-movies | GET | /* | src/components/RouterHead/RouterHead.tsx:14 |  |  | /favicon.svg | public/favicon.svg |
| qwik-city-movies | GET | /service-worker.js | src/root.tsx:29 | src/routes/service-worker.ts | registered by Qwik City ServiceWorkerRegister |  |  |

## 11. Calls to external services

| method | path | to | what | caller | used_by | built_at |
| --- | --- | --- | --- | --- | --- | --- |
| GET | /3/trending/tv/week | tmdb | weekly trending TV shows | src/services/tmdb.ts:58 | src/routes/index.tsx:23, src/routes/tv/categories/[name]/index.tsx:30, src/routes/tv/categories/[name]/index.tsx:50 |  |
| GET | /3/trending/movie/week | tmdb | weekly trending movies | src/services/tmdb.ts:71 | src/routes/index.tsx:22, src/routes/movie/categories/[name]/index.tsx:30, src/routes/movie/categories/[name]/index.tsx:50 |  |
| GET | /3/movie/{id} | tmdb | movie details with videos, credits, images, and external_ids | src/services/tmdb.ts:84 | src/routes/movie/[movieId]/layout.tsx:21 |  |
| GET | /3/movie/{query} | tmdb | movie list for a category (popular, top_rated, now_playing, upcoming) | src/services/tmdb.ts:102 | src/routes/movie/(all)/index.tsx:14, src/routes/movie/(all)/index.tsx:15, src/routes/movie/(all)/index.tsx:16, src/routes/movie/categories/[name]/index.tsx:31, src/routes/movie/categories/[name]/index.tsx:51 |  |
| GET | /3/tv/{id} | tmdb | TV show details with credits and external_ids | src/services/tmdb.ts:120 | src/routes/tv/[tvId]/index.tsx:22 |  |
| GET | /3/tv/{query} | tmdb | TV show list for a category (popular, top_rated, on_the_air, airing_today) | src/services/tmdb.ts:138 | src/routes/tv/(all)/index.tsx:14, src/routes/tv/(all)/index.tsx:15, src/routes/tv/(all)/index.tsx:16, src/routes/tv/(all)/index.tsx:17, src/routes/tv/categories/[name]/index.tsx:31, src/routes/tv/categories/[name]/index.tsx:51 |  |
| GET | /3/person/{id} | tmdb | person profile with combined_credits and external_ids | src/services/tmdb.ts:156 | src/routes/person/[personId]/index.tsx:21 |  |
| GET | /3/search/multi | tmdb | multi-media search results by query string and page | src/services/tmdb.ts:174 | src/routes/search/index.tsx:23, src/routes/search/index.tsx:38 |  |
| GET | /3/discover/{media} | tmdb | movies or TV shows discovered by with_genres id | src/services/tmdb.ts:204 | src/routes/genre/[genreId]/movie/index.tsx:19, src/routes/genre/[genreId]/movie/index.tsx:37, src/routes/genre/[genreId]/tv/index.tsx:19, src/routes/genre/[genreId]/tv/index.tsx:37 |  |
| GET | /3/{media}/{firstId} | tmdb | first discovered item details used to resolve the genre display name | src/services/tmdb.ts:217 | src/services/tmdb.ts::getMediaByGenre |  |
| GET | /3/genre/{media}/list | tmdb | genre list endpoint (unused helper getGenreList) | src/services/tmdb.ts:233 |  |  |
| GET | /t/p/{size}{backdrop_path} | tmdb | movie backdrop image loaded by the browser from image.tmdb.org | src/modules/MovieHero/MovieHero.tsx:22 |  | src/services/images.ts:11 |
| GET | /t/p/{size}{backdrop_path} | tmdb | TV show backdrop image loaded by the browser from image.tmdb.org | src/modules/TvHero/TvHero.tsx:21 |  | src/services/images.ts:11 |
| GET | /t/p/w{size}{poster_path} | tmdb | media card poster image loaded by the browser from image.tmdb.org | src/modules/MediaGrid/MediaGrid.tsx:28 |  | src/services/images.ts:30 |
| GET | /t/p/w{size}{poster_path} | tmdb | detail page poster image loaded by the browser from image.tmdb.org | src/modules/MovieInfoCard/MovieInfoCard.tsx:38 |  | src/services/images.ts:30 |
| GET | /t/p/{size}{profile_path} | tmdb | cast portrait image loaded by the browser from image.tmdb.org | src/modules/PersonCarousel/PersonCarousel.tsx:20 |  | src/services/images.ts:71 |
| GET | /t/p/{size}{profile_path} | tmdb | person hero portrait image loaded by the browser from image.tmdb.org | src/modules/PersonHero/PersonHero.tsx:32 |  | src/services/images.ts:71 |
| GET | /t/p/w{size}{file_path} | tmdb | movie backdrop gallery images loaded by the browser from image.tmdb.org | src/routes/movie/[movieId]/photos/index.tsx:23 |  | src/services/images.ts:48 |
| GET | /t/p/w{size}{file_path} | tmdb | movie poster gallery images loaded by the browser from image.tmdb.org | src/routes/movie/[movieId]/photos/index.tsx:44 |  | src/services/images.ts:48 |
| GET | /ipx/f_webp,s_400x600/youtube/vi/{key}/maxresdefault.jpg | vercel | WebP YouTube video thumbnail fetched by the browser through movies-proxy.vercel.app | src/routes/movie/[movieId]/videos/index.tsx:21 |  |  |
|  |  | Google Fonts | browser preconnect hint to https://fonts.googleapis.com | src/components/RouterHead/RouterHead.tsx:16 |  |  |
|  |  | Google Fonts | browser preconnect hint to https://fonts.gstatic.com | src/components/RouterHead/RouterHead.tsx:17 |  |  |

## 12. Stores

| store | kind | declared_in | node_type | holds | writes | reads | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| http_cache/pages | HTTP and Cloudflare CDN response cache headers | src/routes/layout.tsx:6, public/_headers:4 | entità | cached SSR HTML responses (1d maxAge, 7d stale-while-revalidate) and immutable static public assets | src/routes/layout.tsx::onGet |  | Read by Cloudflare Pages CDN and the browser; no application code reads cached responses. |
| url/query | URL search parameter ?query= | src/routes/search/index.tsx:15, src/routes/search/index.tsx:64 | entità | current catalog search query string | src/routes/search/index.tsx:58 | src/routes/search/index.tsx::useSearchLoader, src/routes/search/index.tsx::getMore, src/routes/search/index.tsx:65 |  |

## 13. Configuration

| kind | declared_in | key | reads | note | value |
| --- | --- | --- | --- | --- | --- |
|  |  | VITE_TMDB_API_KEY | src/services/tmdb.ts:17 | TMDB v3 API key read from Qwik City event.env.get; no .env.example or default exists in the repository |  |
| literal constant | src/services/tmdb.ts:18 | baseURL | src/services/tmdb.ts:40 |  | https://api.themoviedb.org/3 |
| literal constant | src/services/images.ts:3 | imageBase | src/services/images.ts:11, src/services/images.ts:30, src/services/images.ts:48, src/services/images.ts:71 |  | https://image.tmdb.org/t/p |
| Vite preview configuration | vite.config.ts:11 | preview.headers.Cache-Control |  |  | public, max-age=600 |
| Qwik City onGet cache control | src/routes/layout.tsx:13 | Cloudflare-CDN-Cache-Control |  |  |  |
| Cloudflare Pages static header rule | public/_headers:4 | public/_headers Cache-Control |  |  | public, max-age=31536000, s-maxage=31536000, immutable |
| Cloudflare Pages preview header rule | public/_headers:7 | public/_headers X-Robots-Tag |  |  | noindex |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | needs | note | in_daodan | configured_in | port | surface | shell | port_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | qwik-city-movies |  | . | pnpm, install | convention | dichiarato | package.json:2 | "name": "qwik-city-movies" | Installs the Node.js dependencies locked in pnpm-lock.yaml. | `{"files": [{"name": "pnpm-lock.yaml", "at": "pnpm-lock.yaml:1"}], "tools": [{"name": "node", "at": "package.json:5"}, {"name": "pnpm", "at": "pnpm-lock.yaml:1"}]}` | No script or CI workflow writes the install command; pnpm is indicated by pnpm-lock.yaml (lockfileVersion 6.0), though README.md mentions yarn and npm for running scripts. | not measured |  |  |  |  |  |
| starts | qwik-city-movies | Web app | . | pnpm, dev | project | dichiarato | package.json:16 | "dev": "vite --mode ssr" | Starts the Vite development server in Qwik SSR mode for the single-module web application. | `{"services": [{"name": "TMDb", "at": "src/services/tmdb.ts:18"}], "env": [{"name": "VITE_TMDB_API_KEY", "at": "src/services/tmdb.ts:17"}], "commands": [{"name": "pnpm install", "at": "pnpm-lock.yaml:1"}], "tools": [{"name": "node", "at": "package.json:5"}]}` | No file declares Vite's listen port; this single process is the whole local application (only the external TMDb API is required). | not measured | vite.config.ts:6 |  | web |  |  |
| starts | qwik-city-movies | Web app | . | pnpm, start | project | dichiarato | package.json:23 | "start": "vite --open --mode ssr" | Starts the Vite SSR development server and opens the site in the default browser. | `{"services": [{"name": "TMDb", "at": "src/services/tmdb.ts:18"}], "env": [{"name": "VITE_TMDB_API_KEY", "at": "src/services/tmdb.ts:17"}], "commands": [{"name": "pnpm install", "at": "pnpm-lock.yaml:1"}], "tools": [{"name": "node", "at": "package.json:5"}]}` |  | not measured | vite.config.ts:6 |  | web |  |  |
| starts | qwik-city-movies | Web app | . | pnpm, preview | project | dichiarato | package.json:21 | "preview": "qwik build preview && vite preview --open" | Builds the client and Node preview bundles and starts the Vite preview server. | `{"services": [{"name": "TMDb", "at": "src/services/tmdb.ts:18"}], "env": [{"name": "VITE_TMDB_API_KEY", "at": "src/services/tmdb.ts:17"}], "commands": [{"name": "pnpm install", "at": "pnpm-lock.yaml:1"}], "tools": [{"name": "node", "at": "package.json:5"}]}` | vite.config.ts:9 sets preview Cache-Control headers but declares no port. | not measured | vite.config.ts:9 |  | web | yes |  |
| starts | qwik-city-movies | Web app | . | pnpm, serve | project | dichiarato | package.json:22 | "serve": "wrangler pages dev ./dist --compatibility-flags=nodejs_als" | Serves the production Cloudflare Pages ./dist build locally with Wrangler Pages dev on port 8787. | `{"services": [{"name": "TMDb", "at": "src/services/tmdb.ts:18"}], "env": [{"name": "VITE_TMDB_API_KEY", "at": "src/services/tmdb.ts:17"}], "commands": [{"name": "qwik build", "at": "package.json:10"}], "tools": [{"name": "node", "at": "package.json:5"}]}` |  | not measured |  | 8787 | web |  | README.md:88 |
| builds | qwik-city-movies |  | . | pnpm, build | project | dichiarato | package.json:10 | "build": "qwik build" | Runs the full production build: client bundle, Cloudflare Pages server bundle, and TypeScript type check. | `{"commands": [{"name": "pnpm install", "at": "pnpm-lock.yaml:1"}], "tools": [{"name": "node", "at": "package.json:5"}]}` |  | not measured |  |  |  |  |  |
| builds | qwik-city-movies |  | . | pnpm, build.client | project | dichiarato | package.json:11 | "build.client": "vite build" | Builds the client-side Qwik bundles and manifest with Vite. | `{"commands": [{"name": "pnpm install", "at": "pnpm-lock.yaml:1"}], "tools": [{"name": "node", "at": "package.json:5"}]}` |  | not measured | vite.config.ts:6 |  |  |  |  |
| builds | qwik-city-movies |  | . | pnpm, build.preview | project | dichiarato | package.json:12 | "build.preview": "vite build --ssr src/entry.preview.tsx" | Builds the Node.js SSR preview bundle from src/entry.preview.tsx. | `{"commands": [{"name": "pnpm install", "at": "pnpm-lock.yaml:1"}], "tools": [{"name": "node", "at": "package.json:5"}]}` |  | not measured | vite.config.ts:6 |  |  |  |  |
| builds | qwik-city-movies |  | . | pnpm, build.server | project | dichiarato | package.json:13 | "build.server": "vite build -c adapters/cloudflare-pages/vite.config.ts" | Builds the Cloudflare Pages SSR worker bundle from src/entry.cloudflare-pages.tsx. | `{"commands": [{"name": "pnpm install", "at": "pnpm-lock.yaml:1"}], "tools": [{"name": "node", "at": "package.json:5"}]}` |  | not measured | adapters/cloudflare-pages/vite.config.ts:5 |  |  |  |  |
| builds | qwik-city-movies |  | . | pnpm, build.types | project | dichiarato | package.json:14 | "build.types": "tsc --incremental --noEmit" | Runs incremental TypeScript type checking without emitting files. | `{"commands": [{"name": "pnpm install", "at": "pnpm-lock.yaml:1"}], "tools": [{"name": "node", "at": "package.json:5"}]}` |  | not measured | tsconfig.json:1 |  |  |  |  |
| debug | qwik-city-movies | Web app | . | pnpm, dev.debug | project | dichiarato | package.json:17 | "dev.debug": "node --inspect-brk ./node_modules/vite/bin/vite.js --mode ssr --force" | Starts the Vite SSR development server paused under Node.js inspector for debugging. | `{"services": [{"name": "TMDb", "at": "src/services/tmdb.ts:18"}], "env": [{"name": "VITE_TMDB_API_KEY", "at": "src/services/tmdb.ts:17"}], "commands": [{"name": "pnpm install", "at": "pnpm-lock.yaml:1"}], "tools": [{"name": "node", "at": "package.json:5"}]}` |  | not measured | vite.config.ts:6 |  | web |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VITE_TMDB_API_KEY | TMDB v3 API key passed as the api_key query parameter on server-side requests to api.themoviedb.org/3. | yes | qwik-city-movies | starts, debug | src/services/tmdb.ts:17 | yes |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Error redirects to /404/ have no route target in the repository. | src/utils/paths.ts:13 defines notFound as /404/ and several route loaders redirect there on invalid params or TMDB failures, but no src/routes/404/index.tsx file exists. |
| getGenreList in src/services/tmdb.ts:232 is never called. | The helper queries TMDB genre/{media}/list, while genre pages instead resolve a genre name from the first discovered media item in getMediaByGenre. |
| Outbound hyperlinks to YouTube, IMDb, X (Twitter), Facebook, Instagram, movie/person homepages, GitHub, Qwik docs, Nuxt Movies, and TMDB docs are not modeled as external service nodes. | They are plain anchor links navigated by the visitor (src/routes/movie/[movieId]/videos/index.tsx:13, src/modules/ExternalLinks/ExternalLinks.tsx, src/modules/Footer/Footer.tsx), not APIs or resources loaded by the application. |
| Google Fonts preconnect links load no stylesheet. | src/components/RouterHead/RouterHead.tsx:16-17 preconnects to fonts.googleapis.com and fonts.gstatic.com, while src/global.css uses only system UI fonts. |
| DaisyUI CSS utility classes are referenced without DaisyUI installed. | src/root.tsx:27, src/modules/MediaGrid/MediaGrid.tsx:26, and src/routes/search/index.tsx:58-67 use classes such as bg-base-200, bg-base-300, border-base-300, input, and btn, and .vscode/settings.json lists daisyui, but package.json and tailwind.config.js do not include daisyui. |
| No .env.example or Wrangler configuration file documents VITE_TMDB_API_KEY. | Only src/services/tmdb.ts:17 reads event.env.get("VITE_TMDB_API_KEY"), and .gitignore excludes .env and .env.*. |
| Root configuration, documentation, lockfile, and editor settings (.eslintrc.cjs, .eslintignore, .prettierrc, .prettierignore, .gitignore, .vscode/, tsconfig.json, pnpm-lock.yaml, README.md, LICENSE) have no runtime node of their own. | They are owned by the whole-system node Qwik City Movies as tooling and documentation. |
| No automated tests or CI workflows exist in the repository. | There is no test runner dependency, test script, test file, or .github/workflows directory. |

### Of the graph

| what | class |
| --- | --- |
| All 13 page routes and /service-worker.js are declared by Qwik City file-based routing under src/routes/, including pathless route groups (all) and (overview) that strip from the URL path. | file_based_routing |
| Five routes export server$ RPC functions named getMore whose HTTP endpoint URLs are generated by the Qwik City Vite optimizer rather than written as literal paths; callers are joined by imported/local symbol. | server_function |
| Eight route loaders redirect invalid parameters or TMDB API failures to paths.notFound (/404/) (src/routes/index.tsx:32, src/routes/movie/[movieId]/layout.tsx:15, src/routes/movie/[movieId]/layout.tsx:28, src/routes/movie/categories/[name]/index.tsx:21, src/routes/movie/categories/[name]/index.tsx:34, src/routes/tv/[tvId]/index.tsx:16, src/routes/tv/[tvId]/index.tsx:28, src/routes/tv/categories/[name]/index.tsx:21, src/routes/tv/categories/[name]/index.tsx:34, src/routes/genre/[genreId]/movie/index.tsx:14, src/routes/genre/[genreId]/tv/index.tsx:14, src/routes/person/[personId]/index.tsx:15, src/routes/person/[personId]/index.tsx:24), but no src/routes/404/index.tsx route exists. | missing_route_target |
| src/services/tmdb.ts::getGenreList (line 232) is exported and never called anywhere in the repository. | unused |
| node-fetch and undici are declared in package.json devDependencies but never imported in src/; tmdb.ts calls global fetch. | unused |
| MediaCard links (src/modules/MediaGrid/MediaGrid.tsx:19) and MovieInfoCard genre links (src/modules/MovieInfoCard/MovieInfoCard.tsx:99) compute paths dynamically via paths.media and paths.genre based on media_type, dispatching to either movie or tv routes (note: Person details passes mixed cast/crew items whose media_type is movie or tv, while Search multi-search may also return person items whose paths.media generates /person/[id]/). | dynamic_url |
| Five distinct route modules each export a server$ function named getMore; joining by symbol name alone would conflate them. | forbidden_link |
| The application has no database, no cookies, no localStorage/sessionStorage, and no authentication; all catalog data is read live from TMDB. | no_persistence |
| src/routes/genre/[genreId]/movie/index.tsx:80 sets DocumentHead title to '{genre.name} Tv Shows - Qwik City Movies' instead of Movies. | note |
| src/components/RouterHead/RouterHead.tsx:16-17 emits preconnect hints to fonts.googleapis.com and fonts.gstatic.com even though src/global.css loads no Google Fonts stylesheet. | unused |
| Markup references DaisyUI utility classes (bg-base-200, bg-base-300, border-base-300, input, btn) without daisyui installed in package.json or tailwind.config.js. | configuration_missing |
| Observing live routes requires a valid TMDB v3 API key in VITE_TMDB_API_KEY and network access to api.themoviedb.org, image.tmdb.org, and movies-proxy.vercel.app. | needs_live_service |
| No automated tests or CI workflows exist in the repository. | no_tests |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| qwik-city-movies | The module has no automated unit, integration, or browser tests. | package.json declares no test runner dependency or test script, and no test files exist in the repository. | no_tests |
| qwik-city-movies | The Web app interface has no automated UI or browser tests. | No Playwright, Cypress, or Vitest browser test suite is present in the repository. | no_ui_tests |
| qwik-city-movies | The application has no user sign-in or authentication. | All catalog pages and search endpoints are public and read-only. | no_login |
| qwik-city-movies | Running catalog pages or search locally requires a TMDb API key. | src/services/tmdb.ts:17 reads VITE_TMDB_API_KEY and passes it to api.themoviedb.org/3; without a valid key, TMDB rejects requests and loaders redirect to /404/. | external_account_required |
| qwik-city-movies | Listen ports of dev, start, preview, and dev.debug are not declared in any file. | Only wrangler pages dev (serve) names a port (8787 at README.md:88); Vite's default dev and preview ports are not configured in vite.config.ts or package.json. | port_not_declared |
| qwik-city-movies | Declared scripts outside the five command kinds: deploy (wrangler pages deploy ./dist, package.json:15), fmt (prettier --write ., package.json:18), fmt.check (prettier --check ., package.json:19), lint (eslint "src/**/*.ts*", package.json:20), and qwik (qwik, package.json:24). | Deployment, formatting, linting, and generic framework CLI wrapper commands are outside tests, starts, builds, prepares, and debug. | other_kind |
| qwik-city-movies | Cloudflare Pages project configuration and production VITE_TMDB_API_KEY binding. | No wrangler.toml or CI deployment workflow is committed; Cloudflare Pages settings live in the Cloudflare dashboard as described in README.md:92-96. | outside_repository |
| qwik-city-movies | How VITE_TMDB_API_KEY is stored locally for Vite dev and Wrangler Pages dev. | .gitignore:9-10 ignores .env and .env.*, and no .env.example or .dev.vars template file is committed in the repository. | not_established |
