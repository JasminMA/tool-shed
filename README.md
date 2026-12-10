# Toolshed

A small, growing set of browser-based dev utilities.

Everything is static HTML/CSS/JS: **no build step, no install, no dependencies, and
your data never leaves your machine.** Open a file and use the tool.

![Toolshed showing the Text Diff tool comparing two config files](docs/screenshot.png)

## Contents

- [Quick start](#quick-start)
- [The tools at a glance](#the-tools-at-a-glance)
- [How it fits together](#how-it-fits-together)
- [Tool guides](#tool-guides)
  - [Text Diff](#text-diff)
  - [JSON Tools](#json-tools)
  - [Log Viewer](#log-viewer)
  - [HTML → Markdown](#html--markdown)
  - [Markdown → PDF](#markdown--pdf)
- [Diagrams (optional helper)](#diagrams-optional-helper)
- [Privacy and limitations](#privacy-and-limitations)
- [Adding a new tool](#adding-a-new-tool)

## Quick start

1. Open `index.html` in any modern browser (double-click it, or run
   `xdg-open index.html` / `open index.html`).
2. Pick a tool from the sidebar.

| Shortcut | What it does |
|---|---|
| `/` or `Ctrl+K` (`Cmd+K` on Mac) | Search the tools; `Enter` opens the first match |
| `↑` / `↓` | Move between tools in the sidebar |
| `index.html#json-tools` | Each tool has its own URL, so you can bookmark it |
| Arrow button at the bottom left | Collapse the sidebar to icons only |

The last tool you used opens next time, and the dark/light theme applies to all tools.

Every tool also works on its own: open `text-diff.html`, `json-tools.html`,
`log-viewer.html`, `html-to-md.html` or `md-to-pdf.html` directly.

**Sharing it:** hand out the folder, or host it on any static file server
(GitHub Pages, S3, an internal wiki). It needs nothing beyond serving the files.

## The tools at a glance

| Tool | Use it to… | Input |
|---|---|---|
| **Text Diff** | Compare two texts and see exactly what changed | Paste, or drop any text file |
| **JSON Tools** | Format with colors, minify, copy JSON | Paste, or drop a `.json` file |
| **Log Viewer** | Colorize, filter, search and sort application logs | Spring/Logback logs, Datadog CSV exports |
| **HTML → MD** | Turn saved web pages (e.g. Confluence) into Markdown | One or more `.html` files |
| **MD → PDF** | Print Markdown to a clean PDF | One or more `.md` files, plus their images |

The two converters chain together:

```mermaid
flowchart LR
    A["Confluence page<br/>(Save as HTML)"] --> B["HTML → MD"]
    B --> C["Markdown file<br/>(.md)"]
    C --> D["MD → PDF"]
    D --> E["PDF<br/>(via print dialog)"]
    C -. "optional:<br/>render-diagrams.py" .-> F["Markdown with<br/>diagram images"]
```

## How it fits together

`index.html` is a thin shell. It shows the sidebar and loads each tool in its
own frame the first time you open it. The tools don't depend on each other.

```mermaid
flowchart TB
    subgraph Browser
        Shell["index.html<br/>sidebar · search · theme"]
        Shell --> T1["text-diff.html"]
        Shell --> T2["json-tools.html"]
        Shell --> T3["log-viewer.html"]
        Shell --> T4["html-to-md.html"]
        Shell --> T5["md-to-pdf.html"]
        LS[("localStorage<br/>theme · last tool · log history")]
        Shell <--> LS
    end
    subgraph Optional["Optional, on your machine only"]
        Helper["serve.py<br/>127.0.0.1:8765"]
        PUML["PlantUML (Java)"]
        Helper --> PUML
    end
    T4 -. "draw diagrams" .-> Helper
    T5 -. "draw diagrams" .-> Helper
```

- The **theme** is chosen in the shell and sent to every tool frame, so they always match.
- Inside the shell, each tool hides its own title and theme toggle. Opened on
  its own, it shows both.
- The **diagram helper** is the only part that isn't a plain file, and it's
  optional. Without it, everything else works the same.

## Tool guides

### Text Diff

Compare any two texts or files: code, config, logs, prose, JSON.

1. Paste into **Original** and **Changed**, or drop a file onto either side.
2. Click **Compare**.

You get a line-by-line diff of added, removed and modified lines. On modified
lines the exact words that changed are highlighted.

| Option | Effect |
|---|---|
| **View** | Side by side, or unified (one column) |
| **Ignore whitespace / case / blank lines** | Treat those differences as equal |
| **Hide unchanged lines** | Show only the changes, plus 3 lines of context |
| **Swap ⇄** | Exchange the two sides |

Changing an option re-runs the last comparison.

### JSON Tools

1. Paste JSON, or drop a `.json` file.
2. Use the toolbar:

| Button | Effect |
|---|---|
| **Format** | Pretty-prints and colors keys, strings, numbers and booleans |
| **Edit** | Shown after Format; switches back to editable text |
| **Minify** | Compacts the JSON to one line |
| **Copy** | Copies the contents to the clipboard |
| **Clear** | Empties the panel |

Invalid JSON shows an error message instead of changing your text.

### Log Viewer

Paste or load raw application logs and get colorized, filterable, sortable output.

**Understands:**

- Spring Boot lines: `yyyy-MM-dd HH:mm:ss [thread] LEVEL logger - message`
- Logback bootstrap lines: `HH:mm:ss,SSS |-LEVEL in logger - message`
- Multi-line entries: stack traces and continuation lines are grouped under
  their entry and collapsed by default
- **Datadog CSV exports** (the "Export" button in Log Explorer): detected from
  the header row (`Date`/`Timestamp` + `Content`/`Message`, plus
  `Host`/`Service`/`Status` if present)

**Features:**

- Level chips (ERROR / WARN / INFO / DEBUG / TRACE / OTHER) with counts, to filter
- **Search** hides non-matching entries; **Highlight** marks matches without
  hiding anything (`Enter` = next, `Shift+Enter` = previous)
- Expand or collapse one stack trace, or all of them
- **Sort** cycles through file order → newest first → oldest first. Entries
  without a full date (e.g. Logback's time-only lines) stay at the end in
  their original order.
- **History** keeps your last 10 pastes in this browser

### HTML → Markdown

Converts saved HTML pages to Markdown. It's built around Confluence
"Save as HTML" exports, but works on ordinary HTML too.

1. Drop or pick one or more `.html` files, or paste HTML source.
2. Click **Convert**.
3. **Copy**, **Download .md**, or **Download all** when you converted several files.

| Option | Effect |
|---|---|
| **Use embedded Confluence source if found** (on by default) | Saved Confluence pages contain the full page as JSON. Converting from that keeps expand sections, code blocks with their language, nested tables and links intact. |
| **Main content only** | When there's no embedded source, skips navigation and header chrome |
| **Include page title** | Adds the page title as a `# H1` |

It handles headings, nested and task lists, tables, code blocks,
blockquotes and panels, links, images, and bold / italic / strike / inline code.

**Diagrams:** PlantUML diagrams (from the "PlantUML Diagrams for Confluence"
macro) are supported. Other diagram macros such as draw.io, Gliffy and
Mermaid are not converted. See [Diagrams](#diagrams-optional-helper).

**Limitations:** Markdown tables can't express merged cells, so those rows may
look misaligned. Confluence macros without stored content (e.g. a table of
contents) are dropped. Images are linked, not embedded.

### Markdown → PDF

Turns Markdown, for example the output of HTML → MD, into a PDF.

1. Drop or pick one or more `.md` files, or paste Markdown. The right panel is
   a live preview, always light because that's how it prints.
2. Choose **Page size** (A4 / Letter), **Margin** and **Landscape**.
3. Click **Save as PDF**, then choose **Save as PDF** as the destination in the
   browser's print dialog. The file name comes from the `.md` name or its first
   `# heading`.

**Images:** a web page can't read files next to your `.md` by itself. Use
**Open folder…**, or drop the folder onto the drop zone, once. The tool then
finds the images the Markdown refers to by file name. Missing images show a
warning and a placeholder. `https:` and `data:` images also work.

**Tips:**

- With several files loaded, pick one with the chips above the input. Each is
  saved as its own PDF.
- Table header rows repeat on every page. Code blocks and table rows avoid
  splitting across pages where possible.
- Turn on **Background graphics** in the print dialog to keep the grey code and
  table-header shading.
- ```` ```mermaid ```` blocks are drawn as diagrams with no helper needed, using
  the bundled `vendor/mermaid.min.js`. ```` ```plantuml ```` blocks need the
  [diagram helper](#diagrams-optional-helper).
- Raw HTML inside the Markdown is shown as text, not rendered.

## Diagrams (optional helper)

Browsers can't draw PlantUML on their own, so HTML → MD writes each diagram as
a ```` ```plantuml ```` code block. There are two ways to turn those into pictures:

```mermaid
flowchart TD
    MD["Markdown with<br/>plantuml blocks"] --> Q{"How do you<br/>want images?"}
    Q -->|"Inside the tools"| H["Run the helper<br/>./start-toolbox.sh"]
    Q -->|"In the .md file itself"| S["Run the script<br/>./render-diagrams.py page.md"]
    H --> H1["Drawn in Preview and in PDFs<br/>+ 'Download .md with diagrams'"]
    S --> S1["diagrams/*.svg written next to the file,<br/>blocks replaced by images"]
```

**Both need Python 3 and Java.** The PlantUML jar is found via `--jar`,
`$PLANTUML_JAR`, a `plantuml` command, or the IntelliJ PlantUML plugin.

### Option 1: the helper (diagrams inside the tools)

```bash
./start-toolbox.sh     # starts the helper and opens the toolbox in your browser
# or
./serve.py             # then open http://127.0.0.1:8765/  (--port to change)
```

The HTML → MD tab then shows **diagram helper: connected** and:

- draws diagrams in **Preview** and **Open preview in new tab**
- enables **Download .md with diagrams**: one self-contained file with the
  diagrams embedded as images. VS Code and IntelliJ show them; GitHub doesn't.
- MD → PDF draws them in the preview and the PDF

If the helper isn't running, the tab shows a **Copy start command** button,
because a web page can't start programs itself.

The helper only listens on `127.0.0.1` (your machine) and runs PlantUML in
its sandbox mode, so diagrams can't include local files.

<details>
<summary>Start the helper automatically at login (Linux)</summary>

Create `~/.config/systemd/user/toolshed.service`:

```ini
[Unit]
Description=Toolshed local helper (diagram rendering)

[Service]
ExecStart=/usr/bin/python3 /path/to/tool-shed/serve.py
Restart=on-failure

[Install]
WantedBy=default.target
```

Then:

```bash
systemctl --user enable --now toolshed    # start now and at every login
systemctl --user disable --now toolshed   # stop and remove from login
```

</details>

### Option 2: the script (images in the file)

```bash
./render-diagrams.py page.md              # edits in place, writes ./diagrams/*.svg
./render-diagrams.py page.md -o out.md    # keep the original untouched
./render-diagrams.py page.md --format png # PNG instead of SVG
```

Each diagram block becomes an image, with the source kept in a collapsible
`<details>` section. It's safe to run again on the same file.

## Privacy and limitations

- **Nothing is uploaded.** All processing happens in the page. The only network
  call is to the optional helper on your own machine.
- **Stored in your browser** (`localStorage`): theme, last tool, sidebar
  state, and the Log Viewer's last 10 pastes. Clear your site data to remove them.
- **Datadog level guessing:** when an export has no `Status` column, the level
  is guessed from words like `ERROR`, `Exception` or `failed`. Double-check
  before relying on the colors.
- **Date sorting** assumes the timestamps are comparable (e.g. all UTC). It
  doesn't correct mixed time zones.

## Adding a new tool

```mermaid
flowchart LR
    A["1 · Build<br/>my-tool.html"] --> B["2 · Register in<br/>TOOLS array"]
    B --> C["3 · Add embedded<br/>snippet + CSS"]
    C --> D["4 · Document<br/>in README"]
```

1. **Build** a single self-contained `.html` file. Copy `text-diff.html` for
   the pattern: CSS variables for theming, and the `devhelper-theme`
   `postMessage` / `localStorage` handshake that keeps it in sync with the shell.
2. **Register** it with one entry in the `TOOLS` array in `index.html`:

   ```js
   { id: "my-tool", name: "My Tool", file: "my-tool.html",
     group: "Convert", icon: "code", desc: "What it does, for search and tooltips" },
   ```

   The sidebar button, search entry and frame are built from this. `icon` is a
   key of `ICONS` in the same file. Add a new SVG path there if none fits.
3. **Fit into the shell:** put this at the top of the tool's `<head>`, and copy
   the `Shared UI polish` CSS block from another tool:

   ```html
   <script>if (window.parent !== window) document.documentElement.classList.add("embedded");</script>
   ```

4. **Document** it in this README.
