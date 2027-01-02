# Changelog

## [1.1.3] - 2027-01-02

Engine release: the Grafeo backend moves to grafeo 0.6.5 in Python and in the browser, which fixes many queries that returned wrong rows. Some queries that ran on 0.6.3 now fail or return other rows; to keep the older browser engine, stay on anywidget-vector 1.1.2.

### Dependencies

- **grafeo 0.6.5** (requires `>=0.6.5,<0.7`): the `grafeo` extra needs grafeo 0.6.5, and the `wasm` mode loads `@grafeo-db/wasm` 0.6.5. In GQL, a repeated pattern without an upper limit (`-[:KNOWS]->+`) needs `TRAIL`, `ACYCLIC`, `SIMPLE` or `ANY SHORTEST`, and a misspelled name in a subquery is an error; [its changelog](https://github.com/GrafeoDB/grafeo/blob/main/CHANGELOG.md) lists the rest.
- **grafeo-datasets 0.6.5** (requires `>=0.6.5`): the `demo` extra needs it, and the `wasm` demo loads `@grafeo-db/datasets` 0.6.5 from jsDelivr.

## [1.1.2] - 2026-12-27

Maintenance release: updates the dependencies this package ships. The last full release is [1.1.0](https://github.com/GrafeoDB/anywidget-vector/releases/tag/v1.1.0).

### Dependencies

- **three 0.188.0**: updated from 0.187.0.

## [1.1.1] - 2026-12-15

Security patch release: fixes security problems in the dependencies this package ships. The last full release is [1.1.0](https://github.com/GrafeoDB/anywidget-vector/releases/tag/v1.1.0).

### Security

- **chromadb is switched off**: the `chroma` and `all` extras no longer install it, because every release has open security advisories without a fix. It comes back once a fixed version exists.

## [1.1.0] - 2026-11-16

Python 3.13 release: anywidget-vector needs Python 3.13 or later and is marked stable, `demo_vector()` shows grafeo's Silicon Valley demo dataset, and the Grafeo backend moves to grafeo 0.6.3 in Python and in the browser. Every extra needs the latest release of its packages, and the `demo` extra now installs `grafeo-datasets` and numpy. On Python 3.12, or to keep grafeo 0.6.2 or an older backend client, stay on anywidget-vector 1.0.0.

### Changed

- **Python 3.13 or later is required**: `requires-python` is `>=3.13` (was `>=3.12`), and CI runs the suite on Python 3.13 to 3.15. On Python 3.12, pip and uv keep installing anywidget-vector 1.0.0.
- **The demo is the Silicon Valley dataset**: `demo_vector()` shows the 64 nodes of grafeo's Silicon Valley demo dataset (`grafeo-datasets` 0.6.3), placed by a PCA of their MiniLM description embeddings and coloured by node label, and `demo_points()` returns them. Run sends the starting query, the 12 nodes nearest to middle-out compression, to Grafeo WASM, which loads `@grafeo-db/datasets` 0.6.3 from jsDelivr on the first Run.
- **Marked stable**: the package's classifier is `Development Status :: 5 - Production/Stable` (was `3 - Alpha`).

### Removed

- **`DEMO_POINTS`**: the emoji points of the old demo are gone from `anywidget_vector.demo`; `demo_points()` returns the demo's points.

### Fixed

- **Run with a backend only sends the query**: it also filtered the shown points by the query text, so a count such as `0/64` stayed next to the results and a theme switch afterwards hid them. Without a backend, Run still filters the points by the text.
- **The explorer names the Grafeo mode in use**: with no collection set, it says "Grafeo WASM, in the browser" or "Grafeo server" in those modes (it said "Grafeo embedded" in every mode).
- **The WASM smoke test loads the package it is given**: `tests/js/wasm_smoke.ts`, also run by the `grafeo-latest` workflow, imported `@grafeo-db/wasm` from jsDelivr instead of the unpacked package and failed in Node. `connect()` in `backends/grafeo/embed.ts` now takes the same base URL as `loadWasmBindings()`.

### Dependencies

- **grafeo 0.6.3** (requires `>=0.6.3,<0.7`): the `grafeo` and `dev` extras need grafeo 0.6.3, and the `wasm` mode loads `@grafeo-db/wasm` 0.6.3 (`GRAFEO_WASM_VERSION` in `backends/grafeo/embed.ts`).
- **grafeo-datasets 0.6.3** (requires `>=0.6.3`): the `demo` extra needs it, with numpy, and the `wasm` demo loads `@grafeo-db/datasets` 0.6.3 from jsDelivr (`GRAFEO_DATASETS_VERSION` in `backends/grafeo/embed.ts`).
- **Three.js 0.187.0**: the bundled Three.js moves from 0.186.1, with `@types/three` 0.187.0; exported pages render the same pixels as with 0.186.1.
- **Extras need the latest releases**: `pandas>=3.1.1`, `numpy>=2.5.5`, `qdrant-client>=1.20.0`, `weaviate-client>=4.24.1`, `lancedb>=0.41.0`, `pinecone-client>=6.0.0`, `scikit-learn>=1.9.1` and `umap-learn>=0.6.0`. `chromadb` stays pinned at 1.5.8, as 1.5.9, the latest release, has security issues.
- **Locked versions refreshed**: 17 packages, among them ruff 0.17.5, ty 0.0.104, prek 0.5.11, numpy 2.5.5, onnxruntime 1.32.0 and umap-learn 0.6.0.

## [1.0.0] - 2026-11-14

Shared look release: the widget takes the look of the anywidgets family (graphite chrome, ink points, an eight-colour palette), opens framed on the whole cloud and, with no height given, is 16:10 of its width instead of square. No trait, method or CSS variable is removed; to keep a colour, set `color` on a point or the `--avs-*` variables, and pass `height` for a fixed height.

### Added

- **Cluster swatches**: the explorer's cluster list shows each cluster's colour; clusters beyond the eight largest are marked "Other".
- **Query errors in view**: a failed query shows its message in a banner under the toolbar (before, only inside Settings).
- **Empty state**: an empty widget shows "Nothing to show yet. Pass points from Python, or run a query."
- **Keyboard focus**: buttons, menus, checkboxes and the explorer's cluster rows show a focus ring, and the dark mode switch can be reached with the keyboard. A cluster row selects its points with Enter or Space, and Tab skips the controls of a closed side panel.

### Changed

- **Default look**: the chrome is green-tinted graphite with hairline borders, labels and values use JetBrains Mono (falling back to `ui-monospace`), and the tooltip follows the theme instead of black. Controls take the new `--avs-radius-control` (5px); `--avs-radius` stays and now sets the frame (3px, `--avs-radius-box`).
- **Data palette**: `color_field` categories take eight colours in a fixed order, given to the eight largest by count; the rest are "Other" and recede towards the background. A category keeps its colour while the shown points have it; points with none of the coloured categories (another query) get the eight colours afresh, and `to_html()` pages use the light or dark palette of the widget.
- **Ink points**: a point's body is its colour at 38% over the background and its silhouette the full colour, also in `to_html()` pages; shapes, `shape_field` and `shape_map` are unchanged.
- **Camera**: the view opens framed on the whole cloud from an angle (before, the camera started inside it), also in `to_html()` pages and when points arrive in an empty view. Selected points are framed the same way, never closer than a quarter of the whole view.
- **Point size**: points are drawn 1.67 times larger for the same `size_range`, to suit the framed view.
- **Size**: with `height` 0 (the default) the widget is 16:10 of its width, at least 360px and at most 80% of the screen high (was as tall as wide).
- **Axes and grid**: grey axes with mono letters and a faint hairline grid replace the red, green and blue axes, also in `to_html()` pages, whose tooltip follows the theme too. Switching the theme recolours the points, axes and grid and keeps the camera, the selection and the toolbar filter.
- **Canvas controls**: the selection modes and zoom buttons are one floating card at the bottom right, as in anywidget-graph. Under 480px wide the card leaves out zoom in and out (pinch or the mouse wheel still zooms).
- **Properties panel**: opens when points are selected and closes when the selection clears, instead of opening empty on load; a selection set before the widget is shown opens it on that point's details. `show_properties=False` still keeps it out.
- **One side panel in a narrow widget**: under 800px wide, opening a panel closes the open one on the other side, so the canvas stays in view (picking a cluster in the explorer opens Properties and closes the explorer).
- **Toggles look pressed**: the active selection mode and the chosen collection look pressed instead of filled, so only Run is a filled button.
- **Settings**: each field sits under its label at full width.

### Fixed

- **Run button in dark mode**: its play icon was white on the near-white button; it now uses the dark text colour.
- **Browser controls follow the widget's theme**: scrollbars, checkboxes and menus are drawn in the widget's light or dark theme instead of the page's.
- **Pinch zooms on touch screens**: a two-finger pinch on the canvas did nothing; it now zooms, as the mouse wheel does.
- **A selection mode given in Python shows**: `selection_mode="box"` or `"lasso"` in the constructor now presses its button and turns on its overlay; before, Click looked active and box or lasso selection did nothing until a mode button was clicked. `"multi"` keeps the camera controls.
- **Background colours in any CSS form**: a `background` such as `#fff`, `rgb(...)` or `white` now tints the grid (before, only six-digit hex did). A colour the browser cannot read stays a solid fill instead of being mixed as black, and a malformed `rgb()` is no longer read as a colour.
- **Run with nothing to query says so**: with no database connected and no points, Run shows "No database connected: pass points from Python or call set_backend()." in the query banner; before, it did nothing.
- **Fields and close buttons are named**: every Settings field and the explorer's metric and K fields are named by their labels, and each panel's close button by its panel, for screen readers.
- **Tooltip after a selection**: the hover tooltip hides when the camera frames a selection or the cloud, instead of pointing at empty canvas.

## [0.4.1] - 2026-11-12

Grafeo 0.6.2 release: the Grafeo backend moves to grafeo 0.6.2 in Python and in the browser, and the front end is TypeScript, bundled by esbuild. An environment with the `grafeo` extra upgrades grafeo to 0.6.2 or later; to keep grafeo 0.6.0 or 0.6.1, stay on anywidget-vector 0.4.0 and pin grafeo.

### Changed

- **Front end in TypeScript**: The widget loads `ui/dist/widget.js`, built by esbuild from the modules in `ui/` and `backends/` (`npm run build`), instead of the JavaScript modules joined as text. `to_html()` uses its own bundle, `ui/dist/export.js`, with the page template in `ui/export.html`.
- **Release checks**: CI type-checks the front end with `tsc` (`npm run typecheck`), runs the JavaScript tests (`npm test`), and fails when a committed bundle is stale.
- **grafeo-server version**: The README says the `server` Grafeo mode needs grafeo-server 0.6.0 or later, the Grafeo 0.6 engine, which sends decimals as `{"$decimal": "..."}` (the widget turns them into numbers).
- **Exported pages draw points in one call**: `to_html()` and `save_html()` draw every point as an instance of one mesh instead of one mesh per point.

### Fixed

- **Exported point sizes match the widget**: `to_html()` scales `size_range` by the data extent, as the live view does.
- **An exported single point is in view**: A page with one point, or with points that share a position, places the camera away from them instead of on them.
- **The exported tooltip hides on leave**: Moving the pointer off an exported page hides the tooltip.
- **Pinecone fetches by id show their points**: A `{"ids": [...]}` query reads the fetched records (previously it showed no points), sends the configured `namespace`, and encodes each id, so ids with `&` or `#` resolve.
- **WASM mode creates one database**: Queries started while `@grafeo-db/wasm` loads share one database instead of each creating one.
- **The Run button shows Python-side queries**: For backends that run in Python (Grafeo embedded, Chroma, LanceDB), the button stays in its loading state until the result arrives.
- **A widget without WebGL leaves no listeners**: When the 3D canvas cannot be created, the view removes the model and theme listeners it had added.
- **Neighbor names fall back to the id**: The sidebar's distance list shows the id for a point whose `label` is empty.

### Dependencies

- **grafeo 0.6.2** (requires `>=0.6.2,<0.7`): The `grafeo` and `dev` extras need grafeo 0.6.2, and the `wasm` mode loads `@grafeo-db/wasm` 0.6.2 (`GRAFEO_WASM_VERSION` in `backends/grafeo/embed.ts`).
- **Locked versions refreshed**: 35 packages, among them ty 0.0.100, typer 0.29.0, pandas 3.1.1, lancedb 0.41.0, ruff 0.17.4 and python-dateutil 4.0.0. Front-end build tools: esbuild 0.28.2, TypeScript 7.0.2 and `@types/three` 0.186.0.

## [0.4.0] - 2026-10-28

Requires Python 3.12 or later; the Grafeo backend requires grafeo 0.6. See "Upgrading to 0.4" in the README.

### Breaking

- **Grafeo 0.6**: The `grafeo` extra requires `grafeo>=0.6.0,<0.7`; grafeo 0.5.x is no longer supported. Grafeo 0.6 changes query results and files, and these reach the widget's Grafeo backend:
  - Every database is a single file. The first read-write open of a 0.5.x database migrates it and keeps the old file as `<file>.pre-0.6`, which 0.5.x needs to go back; opening a directory that is not a 0.5.x database fails
  - A GQL number with a point is an exact decimal, so `0.0/0.0` and `1/0` fail the query (division by zero) where they gave NaN or null, and so does integer overflow. Use exponent literals (`0.0e0/0.0e0`) for IEEE floats
  - A `WHERE` right after `INSERT`, `CREATE`, `MERGE` or `DELETE` is an error, and an `INSERT` alone returns no rows, so running one from the toolbar clears the scene
  - GQL `ORDER BY` puts nulls last in both directions
- **Theme follows the page until you choose**: `dark_mode` reports the theme in use. The widget follows the host page until a theme is chosen (`VectorSpace(dark_mode=...)`, `widget.dark_mode = ...` before or after display, even to the value it already reports, or the settings toggle) and then keeps the choice, also in later views; before, the page theme overwrote `dark_mode` passed from Python, and the widget stopped following the page after its first automatic change. The canvas `background` follows the theme unless chosen the same way; before, the theme overwrote it. Same contract as anywidget-graph and anywidget-archimate (`_theme_explicit`, `_background_explicit`)
- **Compact toolbar in a narrow widget**: The toolbar tightens when the widget itself is narrower than 600 px (a container query), not only when the window is narrow, as in anywidget-graph. Panels over the canvas (window narrower than 768 px) now cover the canvas's zoom and selection controls instead of sitting under them
- **WASM engine 0.6**: The browser-side Grafeo backend loads `@grafeo-db/wasm` 0.6.0 (was 0.5.0 in 0.3.2) from jsDelivr. The version is set once, `GRAFEO_WASM_VERSION` in `backends/grafeo/embed.js`, and a test keeps it in lockstep with the Python pin (npm and PyPI spellings of a pre-release, such as `0.6.1-rc.2` and `0.6.1rc2`, compare as the same version)

### Improvements

- **Decimals become numbers**: Grafeo 0.6 returns decimals (`decimal.Decimal` in Python, `{"$decimal": "1.50"}` in WASM). The widget turns them into floats in every Grafeo mode, also inside lists, maps and node properties, so `RETURN 0.5 AS score` maps to color and size, `1.5 AS x` places a point, and a plain list `[1.0, 0.0, 0.0]` still gives a vector. Without this, Python points could not be sent to the browser as JSON and WASM points landed at the origin
- **Vector search errors**: A query vector of the wrong size or with NaN is a regular `grafeo.GrafeoError` in Grafeo 0.6 (0.5.44 panicked, and its WASM build trapped), shown in the widget with the sizes it names. The panic guard stays for any other engine bug
- **Three.js 0.186.1, bundled**: The widget and `to_html()` use Three.js 0.186.1 (was 0.160.0 from esm.sh), bundled with the package (`ui/vendor/three.min.js` with its license, built by `scripts/vendor`), so both work offline and under a strict Content Security Policy. Only the `wasm` Grafeo mode loads code from a CDN. Three.js dropped WebGL 1 in 0.163, so a browser needs WebGL 2
- **Theme detection**: A `data-theme="dark"` or `"light"` on the widget's closest ancestor wins, then on `<html>` and `<body>`, then a `dark` or `light` class, then the operating system. `data-theme="light"` no longer loses to a dark operating system, and other `data-theme` values (design-system names) are ignored
- **Release safety**: The PyPI workflow runs the full CI suite first and stops when the release tag is not `v` plus the `pyproject.toml` version. CI also runs on `release/**` and `support/**` branches
- **Credentials documented**: The README says where backend credentials end up (the browser and saved notebook widget state) and how to limit that
- **Dependencies**: Requires anywidget 0.11 or later (was 0.9.21). The `chroma` and `all` extras pin `chromadb==1.5.8`, because 1.5.9 has security issues. All locked dependencies refreshed (`uv lock --upgrade`), and the dev tools need current releases (pytest 9.2, ruff 0.17.3, ty 0.0.94, prek 0.5.7, marimo 0.25.2); the `dev` extra includes grafeo, numpy and packaging so the full test suite runs everywhere. CI and the release workflow use uv (`uv lock --check`, `uv sync --locked`, `uv build`) and current GitHub Actions (checkout v7, setup-uv v10.3.3 pinned by commit since setup-uv publishes no moving major tag, setup-node v7, upload-artifact v7, download-artifact v8). The `tool.uv.dev-dependencies` table moved to `[dependency-groups]`, and ruff leaves Markdown files alone
- **Engine contract tests**: The tests that pin Grafeo behavior now cover 0.6: error classes and messages for unknown metrics, zero dimensions, wrong-size and NaN query vectors and NaN in an indexed vector, filter operators (`$in`, `$ne`), tied distances, decimal literals and an `INSERT` without rows. `tests/js/wasm_smoke.mjs` checks decimals and the wrong-size error in WASM
- **Same points in every Grafeo mode**: Embedded, server and WASM results go through the same rules: node values (`RETURN n`) contribute their properties, labels and id, unaliased columns such as `n.embedding` or `id(n)` are recognized, and explicit `x`/`y`/`z` win over the first vector components
- **Server errors**: grafeo-server error responses show their `detail` text instead of raw JSON
- **Scheduled engine check**: A weekly workflow runs the suite against the newest grafeo on PyPI (pre-releases included) and a smoke test against the pinned and the newest `@grafeo-db/wasm`
- **Python 3.15**: Tested on Python 3.15; CI runs the suite on 3.12 to 3.15 and the classifiers list 3.12 to 3.15

### Bug Fixes

- **Embedded Grafeo queries**: Queries failed with "'QueryBuilder' object is not iterable" because the client called `GrafeoDB.query()`, which returns a query builder. It now calls `execute()`
- **WASM mode**: `@grafeo-db/wasm` is published for bundlers since 0.5.x, so importing it from esm.sh no longer yields a working `Database`. The loader now imports the JS glue and instantiates the binary itself. WASM vectors (`Float32Array`) are converted to arrays, so they place points and sync to Python
- **Engine panics**: A Grafeo panic (for example a vector search with the wrong number of dimensions) escaped the query callback because pyo3 raises it as a `BaseException`. It is now reported as a query error
- **Query status**: A Python-side query with an empty result left the status at "connecting" and kept the old points. The result now replaces the points and the status becomes "connected"; a new query clears the previous error
- **NaN and infinity in points**: These values are not valid JSON and one NaN coordinate broke camera framing for the whole scene. Top-level non-finite values are now replaced with `None` (with a `RuntimeWarning`), and distance and focus methods treat `None` coordinates as 0
- **HTML injection**: Point labels and values from a database were inserted as HTML in the tooltip, the properties panel and the exported HTML page. They are now set as text. `to_html()` also escapes the title and keeps a `</script>` inside the data from ending the script
- **Vector edge cases**: `add_numpy()` with a single high-dimensional row, a 1-D or one-column array, or ids/labels/metadata of the wrong length raised an unrelated `IndexError`; it now works (single row) or raises a clear `ValueError`. `project()` handles a single point and reports ragged or non-finite vectors clearly. `compute_distances(vector_field=...)` leaves out points without that vector instead of returning infinity, and raises on vectors of different lengths instead of truncating them
- **Version**: `anywidget_vector.__version__` reported 0.2.5; it now reads the installed package version
- **Removed views kept running**: A removed or re-rendered widget kept its model listeners, its theme observers and its dark-mode media listener, so old views went on updating `dark_mode` and `background`. Removing a view now detaches all of them
- **WASM engine loaded twice**: Two copies of the widget module on one page (a cell run again, a marimo reconnect, anywidget-graph next to it) each instantiated the cached `@grafeo-db/wasm` glue, which broke the databases of the first copy. The loading promise now lives on `globalThis`, keyed by the glue URL
- **Stale query results**: A slower, older browser-side query could overwrite the result of a newer one. Only the newest query per widget now sets points, errors and the loading state
- **HTML export sizes**: `to_html(width=..., height=...)` placed the values in the page's `<style>` unchecked; a value that is not a plain CSS size now raises `ValueError`
- **Source distribution**: A local `uv build` packed local tool files into the sdist; they are now excluded

## [0.3.2] - 2026-03-16

### Improvements

- **Marimo reactivity fix**: Removed camera and hover JS-to-Python sync to prevent continuous cell re-execution. Only user-initiated actions (selection, mode change) now trigger marimo reactive updates
- **Custom scroll zoom**: Replaced OrbitControls zoom with a custom wheel handler for much finer granularity
- **Selection hides completely**: Lasso/box selection now fully hides non-selected points (scale-to-zero for instanced meshes) instead of dimming
- **Auto zoom-to-fit on selection**: Camera automatically frames the selected points after lasso/box selection
- **Search filter modes**: Typing in the search bar dims non-matching points as a preview, pressing Run/Enter hides them completely
- **Hover via callback**: Properties panel hover now uses a direct JS callback instead of model sync, eliminating unnecessary Python round-trips

### Bug Fixes

- **setSelection scoping**: Moved `setSelection` helper to `createCanvas` scope so lasso/box/click handlers can access it
- **Camera debounce variable**: Fixed `_cameraDebounce` lexical declaration error by moving it to the correct scope

## [0.3.1] - 2026-03-16

### New Features

- **Lasso selection**: New lasso mode for freehand point selection in the 3D canvas, with point-in-polygon hit testing
- **Selection highlighting**: Selected points show wireframe highlight rings and non-selected points are dimmed to 15% brightness
- **Auto-sizing**: Width defaults to 100% (fill container), height defaults to 1:1 aspect ratio. Both can still be set to fixed pixel values

### Bug Fixes

- **Properties panel**: Panel is now always created (previously skipped when `show_properties=False`), so the toolbar button always works. Starts closed unless `show_properties=True`
- **Distance metric feedback**: Changing the metric now auto-enables k=5 connections when a point is selected, giving immediate visual feedback

### Improvements

- Reduced scroll zoom sensitivity (`zoomSpeed` halved to 0.5)
- Search filter dimming increased from 12% to 6% opacity for clearer visual contrast
- Camera no longer resets on every point update (only on initial load)
- Cross-widget filtering: example updated so VectorSpace lasso selection feeds back into ParallelCoordinates dimming via marimo reactivity

## [0.3.0] - 2026-03-16

### New Features

- **Distance metrics sidebar**: Distance section with metric selector (euclidean, cosine, manhattan, dot product), configurable k-neighbors (0-50) and live nearest-neighbor display for the selected point
- **Dimension mapping display**: Sidebar now shows active visual mapping fields: color field, size range, shape field and unique shape count

### Improvements

- Improved sidebar styling and layout

## [0.2.8] - 2026-03-15

### New Features

- **6D parallel coordinates example**: Fashion-MNIST demo with PCA across 6+ dimensions, interactive axis mapping and shape mapping to categorical labels

## [0.2.7] - 2026-03-15

### New Features

- **Dark/light mode toggle**: `dark_mode` trait with real-time CSS color scheme switching and theme-aware styling across all panels

## [0.2.6] - 2026-03-15

### New Features

- **NumPy array support**: `add_numpy()` method for adding points from arrays with automatic PCA projection for high-dimensional data (D > 3)
- **Dimensionality reduction**: `project()` method with PCA, t-SNE and UMAP support; `set_vectors()` for storing high-dimensional vectors separately
- **Example scripts**: Projection demo and numpy integration examples

### Improvements

- High-dimensional vector storage without syncing to JavaScript
- Coordinate normalization after projection
- Added demo screenshot to README

## [0.2.5] - 2026-03-04

### Bug Fixes

- Fixed lasso selection stability issues
- Removed problematic custom traitlets implementation

### Improvements

- Added keyboard shortcuts: F to fit view, Escape to clear selection
- Better visual feedback for selection modes
- Cleaner toolbar layout with integrated mode controls

## [0.2.4] - 2026-03-02

### New Features

- **Zoom and pan controls**: Zoom in, zoom out and fit-to-view buttons in the toolbar
- **Box selection mode**: New selection mode alongside click and multi-select, with visual feedback during selection
- **HTML export**: `to_html()` and `save_html()` methods for self-contained HTML output with embedded data and Three.js

### Improvements

- Improved camera fitting algorithm for better initial view framing
- Updated README with comprehensive usage examples
- Updated dependencies

## [0.2.3] - 2026-02-12

### New Features

- **Sidebar explorer**: Three collapsible sections: collections browser, dimensions explorer (point count, dimensionality, axis ranges) and clusters explorer (grouped by color field with sizes)
- **Browser-side Grafeo backend**: JavaScript client for Grafeo server and WASM-embedded queries
- **Demo module**: Reference implementation showing various widget features

### Improvements

- Consistency pass across all backend modules
- Ruff configuration tuned for marimo compatibility

## [0.2.2] - 2026-02-07

### New Features

- **Streaming factory methods**: `from_numpy()`, `from_umap()` and `from_arrays()` constructors for various data formats

### Improvements

- Added Apache 2.0 license
- Expanded test suite with 194 additional test cases
- ESM bundle aggregation for widget JavaScript

## [0.2.1] - 2026-02-03

### New Features

- **Multi-backend architecture**: Six backends: Qdrant, Pinecone, Weaviate (browser-side REST), Chroma, LanceDB, Grafeo (Python-side)
- **Modular UI**: Separated rendering into canvas, settings, properties and toolbar components
- **Backend factory methods**: `from_qdrant()`, `from_pinecone()`, `from_weaviate()`, `from_chroma()`, `from_lancedb()`, `from_grafeo()`
- **Event system**: `on_click()`, `on_hover()` and `on_selection()` decorators with callback signatures
- **CI/CD**: GitHub Actions pipelines for testing and PyPI publishing

### Improvements

- Refactored monolithic widget into modular component architecture
- Added README with usage examples

## [0.1.0] - 2026-02-03

- Initial release: Three.js-based interactive 3D vector visualization with instanced rendering, six shape types, continuous and categorical color mapping, orbit controls, hover tooltips, axes/grid display and raycast-based selection
