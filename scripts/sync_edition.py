#!/usr/bin/env python3
"""Refresh catalog maintenance dates without changing research observations."""

import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re


def planned_updates(root, today):
    year = today.year
    quarter = (today.month - 1) // 3 + 1
    stamp = today.replace(day=1).isoformat()
    index = root / "index.html"
    html = index.read_text(encoding="utf-8")
    html, editions = re.subn(
        r'<time data-wg-edition datetime="[^"]+">[^<]*</time>',
        f'<time data-wg-edition datetime="{stamp}">Longitudinal Open Research · Updated Q{quarter} {year}</time>',
        html,
    )
    html, years = re.subn(
        r'<span data-wg-year>\d{4}</span>',
        f'<span data-wg-year>{year}</span>',
        html,
    )
    match = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', html, re.S)
    if editions != 1 or years != 1 or match is None:
        raise ValueError("Expected one edition marker, year marker and JSON-LD graph")
    schema = json.loads(match.group(2))
    pages = [node for node in schema["@graph"] if node.get("@id") == "https://wigiwork.github.io/#webpage"]
    if len(pages) != 1 or pages[0].get("@type") != "CollectionPage":
        raise ValueError("Expected one catalog CollectionPage")
    pages[0]["dateModified"] = stamp
    html = html[:match.start(2)] + "\n" + json.dumps(schema, ensure_ascii=False, indent=2) + "\n" + html[match.end(2):]
    sitemap = root / "sitemap.xml"
    xml, dates = re.subn(r"<lastmod>[^<]+</lastmod>", f"<lastmod>{stamp}</lastmod>", sitemap.read_text(encoding="utf-8"))
    context = root / "llms.txt"
    llms, headers = re.subn(r"^Edition: Q[1-4] \d{4} · Updated: \d{4}-\d{2}-\d{2}$", f"Edition: Q{quarter} {year} · Updated: {stamp}", context.read_text(encoding="utf-8"), flags=re.M)
    if dates != 1 or headers != 1:
        raise ValueError("Expected one sitemap lastmod and LLM edition header")
    return {index: html, sitemap: xml, context: llms}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--date", type=date.fromisoformat, default=datetime.now(timezone.utc).date())
    parser.add_argument("--dry-run", action="store_true")
    arguments = parser.parse_args()
    if arguments.date.year < 2027:
        parser.error("The longitudinal catalog maintenance series starts in 2027")
    updates = planned_updates(arguments.root, arguments.date)
    changed = [path for path, content in updates.items() if path.read_text(encoding="utf-8") != content]
    for path in changed:
        print(("Would update " if arguments.dry_run else "Updating ") + str(path.relative_to(arguments.root)))
    if not arguments.dry_run:
        for path in changed:
            temporary = path.with_name(path.name + ".edition-tmp")
            temporary.write_text(updates[path], encoding="utf-8", newline="\n")
            temporary.replace(path)
    if not changed:
        print("Catalog dates are current")


if __name__ == "__main__":
    main()
