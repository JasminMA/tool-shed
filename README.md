# Toolshed

A small, growing set of browser-based dev utilities.
Everything runs as static HTML/CSS/JS — **no build step, no server, no
dependencies, no data leaves your machine.** Open a file, use the tool.

## Getting started

Open `index.html` in any modern browser (double-click it, or `open index.html`
/ `xdg-open index.html`). That's it — the tools below are listed in a sidebar, grouped by purpose.

- Press `/` or Ctrl+K (Cmd+K on Mac) to search tools; Enter opens the first match.
- Each tool has its own URL (`index.html#json-tools`), so you can bookmark it; the
  last tool you used opens next time.
- The arrow button at the bottom collapses the sidebar to icons only.

Each tool also works standalone if you just want one of them: open
`text-diff.html`, `json-tools.html`, `log-viewer.html`, `html-to-md.html` or `md-to-pdf.html`
directly. When opened inside `index.html` a tool hides its own title and theme
toggle (the shell already shows them); opened standalone it shows both.

To share with the team, hand out this folder (or host it on any static file
server / internal wiki page / S3 bucket — it needs nothing beyond serving the
files).

## Tools

### Text Diff (`text-diff.html`)

Compare any two texts or files (code, config, logs, prose, JSON…).

- Paste text into the Original / Changed panels, or drag & drop / pick any
  text file into either side.
- **Compare** — line-by-line diff with added / removed / modified lines;
  modified lines also highlight the exact words that changed.
- **View** — side by side or unified.
- **Ignore whitespace**, **Ignore case**, **Ignore blank lines** options.
- **Hide unchanged lines** — shows only the changes plus 3 lines of context.
- **Swap ⇄** / **Clear**. Changing an option re-runs the last comparison.

### JSON Tools (`json-tools.html`)

JSON-specific helpers in a single panel.

- Paste JSON, or drag & drop / pick a `.json` file.
- **Format** — pretty-prints the JSON and syntax-highlights it
  (keys/strings/numbers/booleans); **Edit** switches back to the editable text.
- **Minify** — compacts the JSON.
- **Copy** — copies the contents to the clipboard.

### Log Viewer (`log-viewer.html`)

Paste or load raw application logs and get colorized, filterable, sortable
output.

**Supported input:**
- Standard Spring Boot log lines (`yyyy-MM-dd HH:mm:ss [thread] LEVEL logger - message`)
- Logback bootstrap-style lines (`HH:mm:ss,SSS |-LEVEL in logger - message`)
- Multi-line entries — stack traces and continuation lines are grouped under
  the entry they belong to and collapsed by default
- **Datadog CSV log exports** (the CSV you get from the "Export" button on
  the Log Explorer) — auto-detected from the header row (`Date`/`Timestamp` +
  `Content`/`Message`, plus `Host`/`Service`/`Status` if present). If the
  export has no `Status` column, the level (ERROR/WARN/etc.) is inferred from
  the message text.

**Features:**
- Drag & drop or paste a file/text, with a small local paste history
  (last 10, kept in your browser's `localStorage`)
- Level filter chips (ERROR/WARN/INFO/DEBUG/TRACE/OTHER) with per-level counts
- Free-text search with highlighting
- Separate highlight box: marks matching text without hiding any entries
- Expand/collapse individual or all stack traces
- **Sort by date** — click the Sort button to cycle: file order → newest
  first → oldest first. Entries whose timestamp can't be parsed (e.g.
  Logback's time-only bootstrap lines) are kept at the end, in their original
  relative order, rather than being scattered.
- Dark/light theme toggle, synced across all tools when used from `index.html`

### HTML to Markdown (`html-to-md.html`)

Convert saved HTML pages (built around Confluence "Save as HTML" exports, but
works on ordinary HTML too) to Markdown.

- Drag & drop or pick one or more `.html` files, or paste HTML source.
- **Copy**, **Download .md** (per file) or **Download all** (several files).
- **Use embedded Confluence source if found** (default on) — saved Confluence
  pages embed the full page as Atlassian Document Format JSON. Converting from
  that keeps collapsed expand sections, code blocks (with language), nested
  tables and links intact, which the rendered DOM does not.
- **Main content only** — when no embedded source is found, converts just the
  page body (skips navigation/header chrome).
- **Include page title** — prepends the page title as an `# H1`.
- Handles headings, lists (nested, task lists), tables (GFM), code blocks,
  blockquotes/panels, links, images, bold/italic/strike/inline code.

**Diagrams.** Only PlantUML diagrams from Confluence (the "PlantUML Diagrams for
Confluence" macro) are supported; other diagram macros (draw.io, Gliffy, Mermaid…)
are not converted. PlantUML diagrams are decoded into
```` ```plantuml ```` blocks in the Markdown (the browser can't draw them). To turn
them into images, run the companion script on the downloaded file:

```
./render-diagrams.py page.md            # edits in place, writes ./diagrams/*.svg
./render-diagrams.py page.md -o out.md  # keep the original untouched
```

**Seeing diagrams in the tool itself.** Start the local helper and open the
toolbox through it:

```
./serve.py          # then open http://127.0.0.1:8765/  (use --port to change)
```

To have it start at login (Linux, systemd user service), create
`~/.config/systemd/user/toolshed.service` running `python3 <path>/serve.py`,
then `systemctl --user enable --now toolshed`. Stop it with
`systemctl --user disable --now toolshed`.

Or just `./start-toolbox.sh` — it starts the helper and opens the browser for you.
(A web page can't launch programs itself, so the tab shows a **Copy start
command** button when the helper isn't running.)

The HTML → MD tab shows "diagram helper: connected", draws diagrams in
**Preview** and **Open preview in new tab**, and enables **Download .md with
diagrams** (a single self-contained file with the diagrams embedded as images;
rendered by VS Code/IntelliJ-style viewers, but not by GitHub). The helper binds
to 127.0.0.1 only and runs PlantUML in its SANDBOX profile (no `!include` of
local files). Without it the tool works as before.

The script variant: it renders locally (no server involved), replaces each block with an image plus
a collapsible `<details>` holding the source, and is safe to re-run. Needs
Python 3 and Java; the PlantUML jar is found via `--jar`, `$PLANTUML_JAR`, a
`plantuml` command, or the IntelliJ PlantUML plugin. `--format png` is also
supported.

Limitations: Markdown tables can't express rowspans/merged cells, so those
rows are emitted as-is and may look misaligned; Confluence macros without
stored content (e.g. table of contents) are dropped; images are linked, not
embedded.

### Markdown to PDF (`md-to-pdf.html`)

Turn Markdown (e.g. the output of the HTML → MD tool) into a PDF.

- Drag & drop or pick one or more `.md` files, or paste Markdown. The right
  panel is a live, print-styled preview (always light, as it will print).
- **Save as PDF** opens the browser's print dialog with the document laid out
  for paper — choose **Save as PDF** as the destination. The suggested file
  name comes from the `.md` file name (or the first `# heading`).
- **Page size** (A4 / Letter), **Margin** and **Landscape** options.
- **Images:** a web page can't read files next to the `.md` on its own, so
  use **Open folder…** (or drop the folder onto the drop zone) once. The tool
  finds the `.md` files in it and picks up the images they reference
  automatically, matching by file name against the paths in `![](…)`; only the
  images actually used are read. Any that are missing show a warning and a
  placeholder instead of silently disappearing. Images selected alongside
  loose files, and `https:` / `data:` images, also work.
- When several files are loaded, pick one with the chips above the input; each
  is saved as its own PDF.
- Headings, lists, GFM tables (header row repeats across pages), code blocks,
  blockquotes, links, images and inline formatting are supported. Code blocks
  and table rows avoid splitting across pages where possible.
- PlantUML blocks are drawn as diagrams when the diagram helper is running
  (`./start-toolbox.sh`, see above); otherwise they stay as source code.
- No server needed: the PDF comes from the browser's own print engine, so
  nothing is uploaded. Turn on "Background graphics" in the print dialog if
  you want the grey code/table-header shading. Raw HTML inside the Markdown is
  shown as text, not rendered (same renderer as the HTML → MD preview).

## Notes / limitations

- Everything runs client-side in the page — nothing is uploaded anywhere.
  Paste history and theme preference are stored in your browser's
  `localStorage`, scoped to wherever you're hosting/opening these files from.
- Datadog CSV level inference is a best-effort heuristic (looks for words
  like `ERROR`, `Exception`, `failed` in the message) when the export has no
  `Status` column — double-check anything level-sensitive before relying on
  the color coding.
- Date sorting assumes timestamps that include a date are broadly comparable
  (e.g. all in UTC); it won't correct for mixed time zones across pasted
  sources.

## Adding a new tool

1. Build it as a single self-contained `.html` file (see `log-viewer.html` or
   `text-diff.html` for the pattern: CSS variables for theming, a
   `devhelper-theme` `postMessage`/`localStorage` handshake so it stays in
   sync with the shell).
2. Add one entry to the `TOOLS` array in `index.html` (`id`, `name`, `file`,
   `group`, `icon`, `desc`). The sidebar button, search and lazy-loaded
   `<iframe>` are created from it. `icon` is a key of `ICONS` there; add a new
   SVG path there if none fits.
3. Add `<script>if (window.parent !== window) document.documentElement.classList.add("embedded");</script>`
   at the top of the tool's `<head>` and copy the `Shared UI polish` CSS block
   from another tool, so it hides its own title and theme toggle inside the shell.
4. Update this README.
