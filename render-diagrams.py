#!/usr/bin/env python3
"""Render the ```plantuml blocks in a Markdown file produced by html-to-md.html.

Each block is rendered locally to SVG (nothing is sent to a server), saved to a
`diagrams/` folder next to the Markdown file, and the block is replaced by an
image plus a collapsible <details> holding the original source. Re-running on an
already processed file is safe: blocks inside <details> are left alone.

Usage: render-diagrams.py FILE.md [FILE2.md ...] [--jar PLANTUML.jar] [--format svg|png] [-o OUTFILE]

PlantUML is found via --jar, $PLANTUML_JAR, a `plantuml` command on PATH, or the
IntelliJ PlantUML plugin's bundled jar. Requires Java.
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

BLOCK = re.compile(r"(?:\*\*Diagram: (?P<name>.+?)\*\*\n\n)?```plantuml\n(?P<src>.*?)\n```", re.S)


def find_plantuml(jar):
    jar = jar or os.environ.get("PLANTUML_JAR")
    if jar:
        if not os.path.isfile(jar):
            sys.exit(f"PlantUML jar not found: {jar}")
        return ["java", "-Djava.awt.headless=true", "-jar", jar]
    if shutil.which("plantuml"):
        return ["plantuml"]
    pattern = os.path.expanduser("~/.local/share/JetBrains/*/plantuml4idea/lib/plantuml*.jar")
    jars = sorted(j for j in glob.glob(pattern) if "plantuml4idea" not in os.path.basename(j))
    if jars:
        return ["java", "-Djava.awt.headless=true", "-jar", jars[-1]]
    sys.exit("PlantUML not found. Pass --jar, set $PLANTUML_JAR, or install `plantuml`.")


def slug(name):
    name = re.sub(r"\\(.)", r"\1", name)
    name = re.sub(r"\.(svg|png|puml)$", "", name, flags=re.I)
    return re.sub(r"[^\w.-]+", "-", name).strip("-") or "diagram"


def render(cmd, src, out_path, fmt):
    with tempfile.TemporaryDirectory() as tmp:
        puml = os.path.join(tmp, "d.puml")
        with open(puml, "w", encoding="utf-8") as f:
            f.write(src)
        res = subprocess.run(cmd + [f"-t{fmt}", puml], capture_output=True, text=True)
        produced = os.path.join(tmp, f"d.{fmt}")
        if not os.path.isfile(produced):
            raise RuntimeError((res.stderr or res.stdout or "no output").strip()[:300])
        shutil.move(produced, out_path)
        if res.stderr.strip() or "Syntax Error" in open(out_path, errors="ignore").read(4000):
            print("  warning: PlantUML reported problems:", res.stderr.strip()[:200], file=sys.stderr)


def process(path, cmd, fmt, out_file):
    text = open(path, encoding="utf-8").read()
    out_dir = os.path.join(os.path.dirname(os.path.abspath(out_file or path)), "diagrams")
    used, count, failed = set(), 0, 0
    # skip blocks already wrapped in <details> by a previous run
    details = [m.span() for m in re.finditer(r"<details>.*?</details>", text, re.S)]

    def sub(m):
        nonlocal count, failed
        if any(a <= m.start() < b for a, b in details):
            return m.group(0)
        name = m.group("name") or f"diagram-{count + 1}"
        base = slug(name)
        n, unique = 2, base
        while unique in used:
            unique, n = f"{base}-{n}", n + 1
        used.add(unique)
        os.makedirs(out_dir, exist_ok=True)
        target = os.path.join(out_dir, f"{unique}.{fmt}")
        try:
            render(cmd, m.group("src"), target, fmt)
        except RuntimeError as e:
            failed += 1
            print(f"  failed to render {name}: {e}", file=sys.stderr)
            return m.group(0)
        count += 1
        print(f"  rendered {name} -> diagrams/{unique}.{fmt}")
        title = f"**Diagram: {m.group('name')}**\n\n" if m.group("name") else ""
        alt = re.sub(r"[\[\]]", "", unique)
        return (f"{title}![{alt}](diagrams/{unique}.{fmt})\n\n"
                f"<details><summary>PlantUML source</summary>\n\n```plantuml\n{m.group('src')}\n```\n\n</details>")

    new = BLOCK.sub(sub, text)
    dest = out_file or path
    if new != text or out_file:
        with open(dest, "w", encoding="utf-8") as f:
            f.write(new)
    print(f"{path}: {count} diagram(s) rendered" + (f", {failed} failed" if failed else "") + (f" -> {dest}" if out_file else ""))
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="+", help="Markdown file(s) exported from the HTML to MD tab")
    ap.add_argument("--jar", help="path to plantuml.jar")
    ap.add_argument("--format", choices=["svg", "png"], default="svg")
    ap.add_argument("-o", "--output", help="write to this file instead of editing in place (single input only)")
    args = ap.parse_args()
    if args.output and len(args.files) > 1:
        sys.exit("-o/--output works with a single input file")
    cmd = find_plantuml(args.jar)
    failed = sum(process(f, cmd, args.format, args.output) for f in args.files)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
