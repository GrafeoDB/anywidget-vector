"""Tests for the ESM bundle built by ``anywidget_vector.ui``.

The front end is TypeScript (src/**/*.ts), bundled by esbuild (scripts/build-esm.mjs) into
ui/dist/widget.js, which the Python side inlines after the vendored Three.js. These tests
check the produced string (and parse it with Node.js), the single pinned WASM engine
version, and run the shipped backend modules (imported as .ts, Node strips the types)
in Node against engine-shaped results.
"""

from __future__ import annotations

import json
import re
import subprocess
import tomllib
from collections import Counter
from pathlib import Path

import pytest
from packaging.requirements import Requirement
from packaging.version import Version

from anywidget_vector.ui import get_esm, get_vendor_js
from tests.support import NODE, NODE_RUNS_TS, run_node_module

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "src" / "anywidget_vector"
needs_node = pytest.mark.skipif(not NODE_RUNS_TS, reason="Node.js 22.18 or later is not installed")

TOP_LEVEL_FUNCTION = re.compile(r"^(?:async\s+)?function\s+(\w+)\s*\(", re.MULTILINE)
TOP_LEVEL_BINDING = re.compile(r"^(?:const|let|var)\s+(\w+)", re.MULTILINE)


def _src_uri(*parts: str) -> str:
    return PACKAGE.joinpath(*parts).as_uri()


@pytest.fixture(scope="module")
def esm() -> str:
    return get_esm()


def _wasm_version() -> str:
    match = re.search(
        r'^export const GRAFEO_WASM_VERSION = "([^"]+)";$',
        (PACKAGE / "backends" / "grafeo" / "embed.ts").read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    assert match, "GRAFEO_WASM_VERSION is not defined in backends/grafeo/embed.ts"
    return match.group(1)


def _datasets_version() -> str:
    match = re.search(
        r'^export const GRAFEO_DATASETS_VERSION = "([^"]+)";$',
        (PACKAGE / "backends" / "grafeo" / "embed.ts").read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    assert match, "GRAFEO_DATASETS_VERSION is not defined in backends/grafeo/embed.ts"
    return match.group(1)


def _run_node(*args: str) -> str:
    assert NODE is not None
    proc = subprocess.run([NODE, *args], capture_output=True, text=True, encoding="utf-8", cwd=ROOT, check=False)
    assert proc.returncode == 0, f"node {' '.join(args)} failed:\n{proc.stdout}\n{proc.stderr}"
    return proc.stdout


class TestBundleStructure:
    def test_get_esm_no_imports_and_one_default_export(self, esm):
        imports = [line for line in esm.splitlines() if line.lstrip().startswith("import ")]
        assert imports == []
        assert not re.search(r"""\bfrom\s*["']https?://""", esm)
        assert re.search(r"export \{\s*\w+ as default\s*\};", esm)
        assert esm.count("export ") == 1

    def test_the_module_loads_no_code_from_a_cdn(self, esm):
        # Three.js is bundled; the only remote code is the Grafeo WASM engine and, for demo_vector(), the
        # Silicon Valley dataset, both loaded in WASM mode
        assert "https://esm.sh" not in esm
        assert not re.search(r"""\bimport\s*(?:[\w{}*\s,]+from\s*)?["']https?://""", esm)
        assert re.findall(r"https://cdn\.[\w./-]+", esm) == ["https://cdn.jsdelivr.net/npm/"] * 2

    def test_get_esm_top_level_names_unique(self, esm):
        # The vendored bundle is one `var` (its GLSL strings hold lines such as `const float ...`)
        own = esm.replace(get_vendor_js(), "")
        names = TOP_LEVEL_FUNCTION.findall(own) + TOP_LEVEL_BINDING.findall(own)
        duplicates = [name for name, count in Counter(names).items() if count > 1]
        assert duplicates == []

    @pytest.mark.parametrize(
        "name",
        [
            "createCanvas",
            "createToolbar",
            "createSidebar",
            "createSettingsPanel",
            "createPropertiesPanel",
            "followHostTheme",
            "trackModelListeners",
            "startQuery",
            "isLatestQuery",
            "executeBackendQuery",
            "render",
        ],
    )
    def test_get_esm_defines_function(self, esm, name):
        assert name in TOP_LEVEL_FUNCTION.findall(esm)

    @needs_node
    def test_get_esm_parses_as_module(self, esm, tmp_path):
        bundle = tmp_path / "bundle.mjs"
        bundle.write_text(esm, encoding="utf-8")
        _run_node("--check", str(bundle))

    @needs_node
    def test_bundle_is_built_from_the_current_sources(self):
        """The bundles are what esbuild makes of the TypeScript modules now (CI installs the root devDependencies)."""
        if not (ROOT / "node_modules" / "esbuild").exists():
            pytest.skip("esbuild is not installed: npm ci in the package root")
        _run_node("scripts/build-esm.mjs", "--check")

    @needs_node
    def test_typecheck_passes(self):
        """tsc --noEmit is clean over src/ and tests/js (CI installs the root devDependencies)."""
        if not (ROOT / "node_modules" / "typescript").exists():
            pytest.skip("typescript is not installed: npm ci in the package root")
        _run_node("node_modules/typescript/bin/tsc", "--noEmit")

    @needs_node
    def test_javascript(self):
        """The JavaScript tests (tests/js/*.test.ts) pass: they mount the front end in jsdom with a plain model."""
        tests = sorted(str(path) for path in (ROOT / "tests" / "js").glob("*.test.ts"))
        assert tests, "no JavaScript tests found in tests/js"
        if not (ROOT / "tests" / "js" / "node_modules" / "jsdom").exists():
            pytest.skip("jsdom is not installed: npm ci --prefix tests/js")
        _run_node("--test", *tests)

    @needs_node
    def test_bundle_loads_without_a_network(self, esm, tmp_path):
        """Node imports the module as the widget ships it, vendored Three.js included, with no stub.

        It imports no https: URL, so the module loading at all shows nothing comes from a CDN, and the
        bundle finds the vendored ``anywidgetVectorVendor`` binding inlined in front of it.
        """
        bundle = tmp_path / "widget.mjs"
        bundle.write_text(esm, encoding="utf-8")
        script = f"const m = await import({json.dumps(bundle.as_uri())}); console.log(typeof m.default.render)"
        out = _run_node("--input-type=module", "-e", script)
        assert out.strip() == "function"

    @needs_node
    def test_export_page_script_finds_the_vendored_three(self, tmp_path):
        """The export page's module script (vendored Three.js, DATA/OPTIONS, dist/export.js) runs up to the DOM.

        Node has no DOM, so ``document.getElementById`` throws a sentinel: reaching it shows the renderer
        resolved ``anywidgetVectorVendor`` from the vendored code in the same module.
        """
        from anywidget_vector import VectorSpace

        page = VectorSpace(points=[{"id": "a", "x": 0, "y": 0, "z": 0}]).to_html()
        match = re.search(r'<script type="module">\n(.*)</script>', page, re.DOTALL)
        assert match, "the export page has one module script"
        script = tmp_path / "page.mjs"
        script.write_text(
            'globalThis.document = { getElementById() { throw new Error("reached the DOM"); } };\n' + match.group(1),
            encoding="utf-8",
        )
        assert NODE is not None
        proc = subprocess.run([NODE, str(script)], capture_output=True, text=True, encoding="utf-8", check=False)
        assert "reached the DOM" in proc.stderr, proc.stderr


class TestWasmPin:
    def test_wasm_package_referenced_once(self, esm):
        assert esm.count("@grafeo-db/wasm@") == 1
        assert "esm.sh/@grafeo-db" not in esm
        cdn_re = r"\b(?:var|const) GRAFEO_WASM_CDN = `https://cdn\.jsdelivr\.net/npm/@grafeo-db/wasm@\$\{GRAFEO_WASM_VERSION\}`;"
        assert re.search(cdn_re, esm)

    def test_wasm_version_is_exact(self, esm):
        # An exact npm version (a pre-release such as 0.6.0-beta.1 included), never a range
        assert re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z]+(?:\.[0-9A-Za-z]+)*)?", _wasm_version())
        assert esm.count("GRAFEO_WASM_VERSION = ") == 1

    def test_wasm_version_in_lockstep_with_python_pin(self, esm):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        extras = project["optional-dependencies"]
        (grafeo_pin,) = extras["grafeo"]
        assert grafeo_pin in extras["dev"], "the dev extra should test the same grafeo range"
        specifier = Requirement(grafeo_pin).specifier
        lower = [spec.version for spec in specifier if spec.operator in (">=", "~=", "==")]
        assert len(lower) == 1, grafeo_pin
        # npm writes 0.6.0-beta.1 where PyPI writes 0.6.0b1: compare them as versions
        wasm = Version(_wasm_version())
        assert Version(lower[0]) == wasm, (
            "bump GRAFEO_WASM_VERSION in backends/grafeo/embed.ts together with the grafeo extra"
        )
        assert specifier.contains(wasm, prereleases=True), (grafeo_pin, str(wasm))

    @pytest.mark.parametrize(
        ("npm", "pypi"), [("0.6.0-beta.1", "0.6.0b1"), ("0.6.0", "0.6.0"), ("0.6.1-rc.2", "0.6.1rc2")]
    )
    def test_npm_and_pypi_spellings_compare_equal(self, npm, pypi):
        assert Version(npm) == Version(pypi)


class TestDatasetsPin:
    def test_datasets_package_referenced_once(self, esm):
        assert esm.count("@grafeo-db/datasets@") == 1
        cdn_re = (
            r"\b(?:var|const) GRAFEO_DATASETS_CDN = "
            r"`https://cdn\.jsdelivr\.net/npm/@grafeo-db/datasets@\$\{GRAFEO_DATASETS_VERSION\}`;"
        )
        assert re.search(cdn_re, esm)
        assert re.fullmatch(r"\d+\.\d+\.\d+", _datasets_version())

    def test_datasets_version_in_lockstep_with_demo_extra(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        extras = project["optional-dependencies"]
        (pin,) = [r for r in extras["demo"] if Requirement(r).name == "grafeo-datasets"]
        assert pin in extras["dev"], "the dev extra should test the same grafeo-datasets range"
        lower = [spec.version for spec in Requirement(pin).specifier if spec.operator == ">="]
        assert lower == [_datasets_version()], (
            "bump GRAFEO_DATASETS_VERSION in backends/grafeo/embed.ts together with the demo extra"
        )


def _backend_harness(test_code: str) -> str:
    """The shipped backend and query modules (imported as .ts), aliased like render() calls them, plus test code."""
    embed = json.dumps(_src_uri("backends", "grafeo", "embed.ts"))
    server = json.dumps(_src_uri("backends", "grafeo", "browser.ts"))
    query = json.dumps(_src_uri("ui", "query.ts"))
    return f"""
import * as grafeoEmbed from {embed};
import * as grafeoServer from {server};
import {{ startQuery, isLatestQuery, executeBackendQuery }} from {query};
const grafeoEmbedConnect = grafeoEmbed.connect;
const grafeoEmbedDisconnect = grafeoEmbed.disconnect;
const grafeoEmbedIsConnected = grafeoEmbed.isConnected;
const grafeoEmbedExecuteQuery = grafeoEmbed.executeQuery;
const grafeoEmbedToPoints = grafeoEmbed.toPoints;
const loadWasmBindings = grafeoEmbed.loadWasmBindings;
const wasmBindingsKey = grafeoEmbed.wasmBindingsKey;
const GRAFEO_WASM_CDN = grafeoEmbed.GRAFEO_WASM_CDN;
const grafeoEmbedLoadDemo = grafeoEmbed.loadDemo;
const grafeoServerExecute = grafeoServer.executeQuery;
const grafeoServerToPoints = grafeoServer.toPoints;
// === test ===
{test_code}
"""


@needs_node
class TestBackendCodeInNode:
    def test_wasm_to_points_engine_shapes(self, tmp_path):
        out = run_node_module(
            _backend_harness(
                """
const rows = [
  { n: { _id: 7, _labels: ["Doc"], name: "a", embedding: new Float32Array([0.5, 0.25, 2]) }, distance: 0.1 },
  { "n.name": "b", "n.embedding": new Float32Array([1, 2, 3]), "id(n)": 8 },
  { id: 9n, vector: [Number.NaN, 4, 5], label: "c" },
  { name: "d", x: 1, y: "2", z: Infinity, embedding: [9, 9, 9] },
];
console.log(JSON.stringify(grafeoEmbedToPoints(rows)));
console.log(JSON.stringify(grafeoEmbedToPoints(null)));
"""
            ),
            tmp_path,
        )
        points_line, empty_line = out.strip().splitlines()
        points = json.loads(points_line)
        assert points[0] == {
            "id": "7",
            "name": "a",
            "labels": ["Doc"],
            "distance": 0.1,
            "vector": [0.5, 0.25, 2],
            "x": 0.5,
            "y": 0.25,
            "z": 2,
        }
        assert points[1] == {"id": "8", "name": "b", "vector": [1, 2, 3], "x": 1, "y": 2, "z": 3}
        assert points[2]["id"] == "9"
        assert (points[2]["x"], points[2]["y"], points[2]["z"]) == (0, 4, 5)
        assert (points[3]["x"], points[3]["y"], points[3]["z"]) == (1, 2, 0)
        assert json.loads(empty_line) == []

    def test_wasm_decimals_become_numbers(self, tmp_path):
        # grafeo 0.6: a GQL number with a point is an exact decimal, {$decimal: "..."} in WASM
        out = run_node_module(
            _backend_harness(
                """
const dec = (text) => ({ $decimal: text });
const rows = [
  { n: { _id: 1, _labels: ["Doc"], weight: dec("1.50"), tags: [dec("0.1"), "a"] }, score: dec("0.25") },
  { x: dec("1.5"), y: dec("-2"), z: dec("0.125"), embedding: [dec("9.0"), dec("8.0"), dec("7.0")] },
  { meta: { a: dec("3.0"), b: { $decimal: "1", other: 2 } }, embedding: [dec("0.5"), dec("0.25")] },
];
console.log(JSON.stringify(grafeoEmbedToPoints(rows)));
"""
            ),
            tmp_path,
        )
        points = json.loads(out)
        assert points[0] == {
            "id": "1",
            "labels": ["Doc"],
            "weight": 1.5,
            "tags": [0.1, "a"],
            "score": 0.25,
            "x": 0,
            "y": 0,
            "z": 0,
        }
        assert (points[1]["x"], points[1]["y"], points[1]["z"]) == (1.5, -2, 0.125)
        assert points[1]["vector"] == [9, 8, 7]
        # Only a map whose one key is $decimal is a decimal
        assert points[2]["meta"] == {"a": 3, "b": {"$decimal": "1", "other": 2}}
        assert (points[2]["x"], points[2]["y"], points[2]["z"]) == (0.5, 0.25, 0)

    def test_server_to_points_rows_as_arrays(self, tmp_path):
        response = {
            "columns": ["n", "distance", "n.name"],
            "rows": [[{"_id": 1, "_labels": ["Doc"], "embedding": [1, 0, 0]}, 0.5, "x"]],
            "execution_time_ms": 0.2,
        }
        out = run_node_module(
            _backend_harness(f"console.log(JSON.stringify(grafeoServerToPoints({json.dumps(response)})));"),
            tmp_path,
        )
        assert json.loads(out) == [
            {"id": "1", "labels": ["Doc"], "vector": [1, 0, 0], "distance": 0.5, "name": "x", "x": 1, "y": 0, "z": 0}
        ]

    def test_server_execute_request_and_error_detail(self, tmp_path):
        out = run_node_module(
            _backend_harness(
                """
const calls = [];
globalThis.fetch = async (url, init) => {
  calls.push({ url, body: JSON.parse(init.body), auth: init.headers.Authorization });
  if (calls.length === 1) return new Response(JSON.stringify({ columns: ["x"], rows: [[1]] }), { status: 200 });
  return new Response(JSON.stringify({ error: "bad_request", detail: "syntax error near MATCH" }), { status: 400 });
};
const config = { url: "http://srv:7474", authToken: "t", database: "docs" };
const ok = await grafeoServerExecute("MATCH (n) RETURN n", config);
let message = "";
try { await grafeoServerExecute("MATCH", { url: "http://srv:7474" }); } catch (err) { message = err.message; }
console.log(JSON.stringify({ calls, ok, message }));
"""
            ),
            tmp_path,
        )
        result = json.loads(out)
        assert result["calls"][0] == {
            "url": "http://srv:7474/query",
            "body": {"query": "MATCH (n) RETURN n", "language": "gql", "database": "docs"},
            "auth": "Bearer t",
        }
        assert result["ok"] == {"columns": ["x"], "rows": [[1]]}
        assert result["message"] == "Grafeo error: syntax error near MATCH"

    def test_wasm_connect_and_language_dispatch(self, tmp_path):
        out = run_node_module(
            _backend_harness(
                """
const log = [];
class FakeDatabase {
  execute(q) { log.push(["execute", q]); return [{ x: 1 }]; }
  executeWithLanguage(q, lang) { log.push(["executeWithLanguage", q, lang]); return []; }
  free() { log.push(["free"]); }
}
globalThis[wasmBindingsKey(GRAFEO_WASM_CDN)] = Promise.resolve({ Database: FakeDatabase });
const before = grafeoEmbedIsConnected();
await grafeoEmbedConnect();
await grafeoEmbedExecuteQuery("MATCH (n) RETURN n", {});
await grafeoEmbedExecuteQuery("MATCH (n) RETURN n", { language: "cypher" });
await grafeoEmbedDisconnect();
console.log(JSON.stringify({ before, after: grafeoEmbedIsConnected(), log }));
"""
            ),
            tmp_path,
        )
        result = json.loads(out)
        assert result["before"] is False
        assert result["after"] is False
        assert result["log"] == [
            ["execute", "MATCH (n) RETURN n"],
            ["executeWithLanguage", "MATCH (n) RETURN n", "cypher"],
            ["free"],
        ]

    def test_pinecone_fetch_by_ids_encodes_ids_and_keeps_the_namespace(self, tmp_path):
        client = json.dumps(_src_uri("backends", "pinecone", "client.ts"))
        out = run_node_module(
            f"""
import {{ executeQuery }} from {client};
const urls = [];
globalThis.fetch = async (url) => {{ urls.push(url); return {{ ok: true, json: async () => ({{}}) }}; }};
await executeQuery('{{"ids": ["a&b", "c#d"]}}', {{ url: "https://pc", apiKey: "k", namespace: "docs" }});
console.log(JSON.stringify(urls));
""",
            tmp_path,
        )
        (url,) = json.loads(out)
        assert url == "https://pc/vectors/fetch?ids=a%26b&ids=c%23d&namespace=docs"

    def test_pinecone_fetch_response_becomes_points(self, tmp_path):
        # /vectors/fetch answers with records keyed by id under `vectors`, not a `matches` list
        client = json.dumps(_src_uri("backends", "pinecone", "client.ts"))
        out = run_node_module(
            f"""
import {{ toPoints }} from {client};
const response = {{
  namespace: "docs",
  vectors: {{ a: {{ id: "a", values: [1, 2, 3, 4], metadata: {{ label: "A" }} }} }},
}};
console.log(JSON.stringify(toPoints(response)));
""",
            tmp_path,
        )
        assert json.loads(out) == [{"id": "a", "x": 1, "y": 2, "z": 3, "vector": [1, 2, 3, 4], "label": "A"}]

    def test_wasm_concurrent_connects_create_one_database(self, tmp_path):
        out = run_node_module(
            _backend_harness(
                """
let created = 0;
class FakeDatabase { constructor() { created += 1; } free() {} }
let release;
const loaded = new Promise((resolve) => { release = () => resolve({ Database: FakeDatabase }); });
globalThis[wasmBindingsKey(GRAFEO_WASM_CDN)] = loaded;
const both = Promise.all([grafeoEmbedConnect(), grafeoEmbedConnect()]);
release();
await both;
console.log(JSON.stringify({ created, connected: grafeoEmbedIsConnected() }));
"""
            ),
            tmp_path,
        )
        assert json.loads(out) == {"created": 1, "connected": True}

    @staticmethod
    def _fake_datasets(tmp_path: Path, body: str) -> str:
        folder = tmp_path / "datasets" / "dist" / "silicon-valley"
        folder.mkdir(parents=True)
        (folder / "gql-with-vectors.js").write_text(body, encoding="utf-8")
        return (tmp_path / "datasets").as_uri()

    def test_demo_dataset_loads_once_then_the_positions(self, tmp_path):
        base = json.dumps(self._fake_datasets(tmp_path, 'export const statements = ["INSERT a", "INSERT b"];'))
        out = run_node_module(
            _backend_harness(
                f"""
const log = [];
class FakeDatabase {{ execute(q) {{ log.push(q); return []; }} free() {{ log.push("free"); }} }}
globalThis[wasmBindingsKey(GRAFEO_WASM_CDN)] = Promise.resolve({{ Database: FakeDatabase }});
await grafeoEmbedConnect();
await Promise.all([grafeoEmbedLoadDemo(["SET p"], {base}), grafeoEmbedLoadDemo(["SET p"], {base})]);
await grafeoEmbedLoadDemo(["SET p"], {base});
console.log(JSON.stringify(log));
"""
            ),
            tmp_path,
        )
        assert json.loads(out) == ["INSERT a", "INSERT b", "SET p"]

    def test_demo_load_that_fails_partway_starts_over_on_an_empty_database(self, tmp_path):
        base = json.dumps(self._fake_datasets(tmp_path, 'export const statements = ["INSERT a", "BAD", "INSERT c"];'))
        out = run_node_module(
            _backend_harness(
                f"""
const log = [];
let created = 0;
let fail = true;
class FakeDatabase {{
  constructor() {{ this.n = ++created; }}
  execute(q) {{ if (q === "BAD" && fail) throw new Error("boom"); log.push(this.n + ":" + q); return []; }}
  free() {{ log.push(this.n + ":free"); }}
}}
globalThis[wasmBindingsKey(GRAFEO_WASM_CDN)] = Promise.resolve({{ Database: FakeDatabase }});
await grafeoEmbedConnect();
const error = await grafeoEmbedLoadDemo([], {base}).then(() => null, (e) => e.message);
const afterFailure = grafeoEmbedIsConnected();
fail = false;
await grafeoEmbedConnect();
await grafeoEmbedLoadDemo([], {base});
console.log(JSON.stringify({{ error, afterFailure, log }}));
"""
            ),
            tmp_path,
        )
        assert json.loads(out) == {
            "error": "boom",
            "afterFailure": False,
            "log": ["1:INSERT a", "1:free", "2:INSERT a", "2:BAD", "2:INSERT c"],
        }

    @pytest.mark.parametrize("content_type", ["application/wasm", "application/octet-stream"])
    def test_wasm_loader_wires_glue_and_binary(self, tmp_path, content_type):
        """The bundler-target wiring: import the glue, instantiate the binary, hand exports to the glue."""
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "package.json").write_text('{"type": "module"}', encoding="utf-8")
        (pkg / "grafeo_wasm_bg.js").write_text(
            "export let wasmExports = null;\n"
            "export function __wbg_set_wasm(exports) { wasmExports = exports; }\n"
            "export class Database { constructor() { this.ready = wasmExports !== null; } }\n",
            encoding="utf-8",
        )
        out = run_node_module(
            _backend_harness(
                f"""
import {{ pathToFileURL }} from "node:url";
const EMPTY_WASM = new Uint8Array([0x00, 0x61, 0x73, 0x6d, 0x01, 0x00, 0x00, 0x00]);
const fetched = [];
globalThis.fetch = async (url) => {{
  fetched.push(String(url));
  return new Response(EMPTY_WASM, {{ headers: {{ "content-type": {json.dumps(content_type)} }} }});
}};
const base = pathToFileURL({json.dumps(str(pkg))}).href;
const bindings = await loadWasmBindings(base);
const again = await loadWasmBindings(base);
console.log(JSON.stringify({{ ready: new bindings.Database().ready, same: bindings === again, fetched, base }}));
"""
            ),
            tmp_path,
        )
        result = json.loads(out)
        assert result["ready"] is True
        assert result["same"] is True
        assert set(result["fetched"]) == {result["base"] + "/grafeo_wasm_bg.wasm"}

    def test_wasm_loaded_once_by_several_copies_of_the_module(self, tmp_path):
        """A cell run again or anywidget-graph on the same page: one instantiation per glue module."""
        pkg = tmp_path / "pkg"
        pkg.mkdir()
        (pkg / "package.json").write_text('{"type": "module"}', encoding="utf-8")
        (pkg / "grafeo_wasm_bg.js").write_text(
            "export let calls = 0;\nexport function __wbg_set_wasm() { calls += 1; }\n", encoding="utf-8"
        )
        embed_uri = json.dumps(_src_uri("backends", "grafeo", "embed.ts"))
        for name in ("copy1.mjs", "copy2.mjs"):
            (tmp_path / name).write_text(f"export {{ loadWasmBindings }} from {embed_uri};\n", encoding="utf-8")
        out = run_node_module(
            f"""
import {{ pathToFileURL }} from "node:url";
const EMPTY_WASM = new Uint8Array([0x00, 0x61, 0x73, 0x6d, 0x01, 0x00, 0x00, 0x00]);
globalThis.fetch = async () => new Response(EMPTY_WASM, {{ headers: {{ "content-type": "application/wasm" }} }});
const first = await import("./copy1.mjs");
const second = await import("./copy2.mjs");
const base = pathToFileURL({json.dumps(str(pkg))}).href;
const [a, b] = await Promise.all([first.loadWasmBindings(base), second.loadWasmBindings(base)]);
console.log(JSON.stringify({{ same: a === b, calls: a.calls }}));
""",
            tmp_path,
        )
        assert json.loads(out) == {"same": True, "calls": 1}

    def test_only_the_newest_query_per_model_counts(self, tmp_path):
        out = run_node_module(
            _backend_harness(
                """
const a = {}, b = {};
const first = startQuery(a);
const second = startQuery(a);
const other = startQuery(b);
console.log(JSON.stringify([isLatestQuery(a, first), isLatestQuery(a, second), isLatestQuery(b, other)]));
"""
            ),
            tmp_path,
        )
        assert json.loads(out) == [False, True, True]

    def test_properties_row_renders_data_as_text(self, tmp_path):
        fake_dom = """
globalThis.document = {
  createElement(tag) {
    return {
      tag, children: [], className: "", title: "", text: "", html: null,
      appendChild(child) { this.children.push(child); return child; },
      append(...kids) { this.children.push(...kids); },
      set textContent(v) { this.text = v; },
      get textContent() { return this.text + this.children.map((c) => c.textContent).join(""); },
      set innerHTML(v) { this.html = v; },
    };
  },
};
"""
        test_code = f"""
const {{ addPropertyRow }} = await import({json.dumps(_src_uri("ui", "properties.ts"))});
const container = document.createElement("div");
addPropertyRow(container, "<b>key</b>", '<img src=x onerror="alert(1)">');
const row = container.children[0];
console.log(JSON.stringify({{
  html: [row.html, ...row.children.map((c) => c.html)],
  text: row.children.map((c) => c.textContent),
  title: row.children[1].title,
}}));
"""
        out = run_node_module(fake_dom + test_code, tmp_path)
        result = json.loads(out)
        assert result["html"] == [None, None, None]
        assert result["text"] == ["<b>key</b>", '<img src=x onerror="alert(1)">']
        assert result["title"] == '<img src=x onerror="alert(1)">'


class TestNoMarkupFromPointData:
    def test_canvas_tooltip_uses_text_content(self):
        canvas = (PACKAGE / "ui" / "canvas.ts").read_text(encoding="utf-8")
        body = canvas[canvas.index("function showTooltip(") : canvas.index("function hideTooltip(")]
        assert "innerHTML" not in body
        assert "textContent" in body

    def test_sidebar_stat_row_uses_text_content(self):
        sidebar = (PACKAGE / "ui" / "sidebar.ts").read_text(encoding="utf-8")
        body = sidebar[sidebar.index("function addStatRow(") : sidebar.index("function rangeStr(")]
        assert "innerHTML" not in body


class TestVendoredThree:
    def test_vendor_bundle_is_inlined_once(self, esm):
        assert esm.count(get_vendor_js()) == 1
        assert "anywidgetVectorVendor" in esm

    def test_vendor_bundle_cannot_end_an_html_script(self):
        # to_html() inlines it in a <script> element
        assert "</script" not in get_vendor_js().lower()

    def test_vendor_licenses_are_shipped(self):
        licenses = (PACKAGE / "ui" / "vendor" / "three.LICENSES.txt").read_text(encoding="utf-8")
        three = json.loads((ROOT / "scripts" / "vendor" / "package.json").read_text("utf-8"))["dependencies"]["three"]
        assert f"== three@{three} (MIT)" in licenses

    @needs_node
    def test_every_three_name_the_code_uses_is_bundled(self, tmp_path):
        sources = [*(PACKAGE / "ui").glob("*.ts"), PACKAGE / "widget.py"]
        used = sorted({name for path in sources for name in re.findall(r"THREE\.(\w+)", path.read_text("utf-8"))})
        out = run_node_module(
            get_vendor_js()
            + "\nconsole.log(JSON.stringify({ three: Object.keys(anywidgetVectorVendor.THREE),"
            + " orbit: typeof anywidgetVectorVendor.OrbitControls }));",
            tmp_path,
        )
        result = json.loads(out)
        missing = sorted(set(used) - set(result["three"]))
        assert missing == [], f"add {missing} to scripts/vendor/entry.mjs and run npm run build there"
        assert result["orbit"] == "function"


@pytest.mark.skipif(not (ROOT / ".git").exists(), reason="needs a git checkout to list the tracked files")
def test_sdist_includes_every_tracked_top_level_path():
    hatch = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["hatch"]["build"]
    listed = set(hatch["targets"]["sdist"]["only-include"]) | {"pyproject.toml"}
    tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    top_level = {line.split("/")[0] for line in tracked.splitlines() if line}
    missing = sorted(top_level - listed)
    assert missing == [], f"add {missing} to only-include in pyproject.toml so the sdist ships them"
