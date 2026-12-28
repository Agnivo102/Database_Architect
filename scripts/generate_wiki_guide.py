#!/usr/bin/env python3
"""Generate guide.md from the Git objects in a cloned wiki repository."""

import html
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote


OWNER = "Agnivo102"
REPOSITORY = "Database_Architect"
WIKI_URL = f"https://github.com/{OWNER}/{REPOSITORY}/wiki/"

CATEGORIES = [
    ("Starting with Linux", "starting-with-linux", set(range(1, 11)) | {18, 19}),
    (
        "SQL and database concepts",
        "sql-and-database-concepts",
        set(range(11, 18)) | {71, 72},
    ),
    (
        "Oracle architecture and administration",
        "oracle-architecture-and-administration",
        set(range(20, 32)) | {33, 35, 37, 38, 54, *range(56, 61), 70},
    ),
    (
        "Backup, recovery, and migration",
        "backup-recovery-and-migration",
        set(range(39, 51)) | {52, 53, 66},
    ),
    (
        "ASM, high availability, and multitenant",
        "asm-high-availability-and-multitenant",
        {51, 55, 62, 63, 65, 67, 68},
    ),
    (
        "Performance and troubleshooting",
        "performance-and-troubleshooting",
        {36, 64, 69, *range(73, 78), 79},
    ),
    (
        "Networking, storage, and security",
        "networking-storage-and-security",
        {32, 34, 61, 78, 80},
    ),
]

HEADING_EXCLUSIONS = re.compile(
    r"^(select\b|insert\b|update\b|delete\b|alter\b|create\b|drop\b|truncate\b|"
    r"commit\b|rollback\b|desc\b|col\b|set\b|show\b|connect\b|startup\b|"
    r"shutdown\b|expdp\b|impdp\b|rman\b|sqlplus\b|now\b|then\b|click\b|give\b|"
    r"either\b|for example\b|the answer\b|the error\b|because\b|another way\b|"
    r"note\b|this one\b|so,|if\b|we\b|there\b|to know\b|notice\b|in the\b|"
    r"all transaction\b)",
    re.IGNORECASE,
)


def git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], stderr=subprocess.PIPE
    )


def slugify_heading(heading):
    slug = heading.lower()
    for dash in ("\u2010", "\u2011", "\u2012", "\u2013", "\u2014"):
        slug = slug.replace(dash, "-")
    slug = re.sub(r"[!\"#$%&'()*+,./:;<=>?@\[\\\]^`{|}~]", "", slug)
    return re.sub(r"\s+", "-", slug.strip())


def wiki_pages(repo):
    records = git(repo, "ls-tree", "-rz", "-r", "HEAD").split(b"\0")
    for record in records:
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        if not raw_path.endswith(b".md") or raw_path == b"Home.md":
            continue

        path = raw_path.decode("utf-8", "replace")
        number_match = re.match(r"^(\d+)", path)
        number = int(number_match.group(1)) if number_match else None
        title = path[:-3]
        oid = metadata.split()[2].decode()
        content = git(repo, "cat-file", "blob", oid).decode("utf-8", "replace")
        yield number, title, content


def section_links(title, content):
    page_url = WIKI_URL + quote(title, safe="-._~()")
    seen_slugs = {}
    candidates = []

    for line in content.splitlines():
        match = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if not match:
            continue

        heading = match.group(2).strip()
        base_slug = slugify_heading(heading)
        occurrence = seen_slugs.get(base_slug, 0)
        seen_slugs[base_slug] = occurrence + 1
        slug = base_slug if occurrence == 0 else f"{base_slug}-{occurrence}"

        level = len(match.group(1))
        if level > 2 or len(heading) > 65 or HEADING_EXCLUSIONS.match(heading):
            continue
        candidates.append(
            (level, heading, f"{page_url}#{quote(slug, safe='-._~')}")
        )

    main_sections = [item for item in candidates if item[0] == 1]
    if not main_sections:
        main_sections = [item for item in candidates if item[0] == 2]
    return [(heading, url) for _, heading, url in main_sections]


def build_guide(wiki_repo):
    categories = [
        (title, anchor, numbers)
        for title, anchor, numbers in CATEGORIES
    ]
    category_by_number = {
        number: (title, anchor)
        for title, anchor, numbers in categories
        for number in numbers
    }

    pages = []
    for number, title, content in wiki_pages(wiki_repo):
        category = category_by_number.get(number)
        if category is None:
            category = ("Other topics", "other-topics")
            if not any(item[0] == category[0] for item in categories):
                categories.append((category[0], category[1], set()))

        display_title = re.sub(r"^\d+[a-zA-Z]?[-.:]*", "", title).replace("-", " ")
        display_title = re.sub(r"\s+", " ", display_title).strip(" ,:-")
        if len(display_title) > 82:
            display_title = display_title[:79].rsplit(" ", 1)[0] + "..."

        sort_key = (
            number if number is not None else float("inf"),
            1 if re.match(r"^\d+[a-zA-Z]", title) else 0,
            title.casefold(),
        )
        page_url = WIKI_URL + quote(title, safe="-._~()")
        pages.append(
            (
                sort_key,
                number,
                display_title,
                page_url,
                section_links(title, content),
                category,
            )
        )

    pages.sort(key=lambda page: page[0])
    total_sections = sum(len(page[4]) for page in pages)
    lines = [
        "# Database Architect",
        "",
        "Welcome to my learning notes on SQL, Oracle Database, Linux, and database operations. "
        "This guide is a **topic map** for jumping directly to a wiki page or one of its main sections.",
        "",
        "**How to use:** Choose a subject, expand a page, then select a section. "
        "Use your browser’s find (`Ctrl+F` / `⌘F`) to search the index.",
        "",
        "**Wiki home:** [Open the complete wiki]"
        "(https://github.com/Agnivo102/Database_Architect/wiki)",
        "",
        "## Browse by subject",
        "",
    ]

    for title, anchor, _ in categories:
        if any(page[5][0] == title for page in pages):
            lines.append(f"- [{title}](#{anchor})")

    lines.extend(
        [
            "",
            "## Topic index",
            "",
            f"{len(pages)} wiki pages · {total_sections} main-section links. "
            "Expand only the area you need.",
            "",
        ]
    )

    for title, _, _ in categories:
        category_pages = [page for page in pages if page[5][0] == title]
        if not category_pages:
            continue
        category_count = sum(len(page[4]) for page in category_pages)
        lines.extend(
            [
                f"### {title}",
                "",
                "<details>",
                f"<summary>{len(category_pages)} pages · {category_count} section links</summary>",
                "",
            ]
        )

        for _, number, display_title, page_url, topics, _ in category_pages:
            number_label = f"{number:02d}" if number is not None else "—"
            lines.extend(
                [
                    "<details>",
                    f'<summary><a href="{page_url}">{number_label} · '
                    f"{html.escape(display_title, quote=False)}</a> · "
                    f"{len(topics)} topics</summary>",
                    "",
                ]
            )
            if topics:
                for label, url in topics:
                    label = html.escape(label, quote=False)
                    label = label.replace("[", r"\[").replace("]", r"\]").replace("|", r"\|")
                    lines.append(f"- [{label}]({url})")
            else:
                lines.append(f"- [Open this page]({page_url})")
            lines.extend(["", "</details>", ""])

        lines.extend(["</details>", ""])

    lines.extend(
        [
            "---",
            "",
            "Each page links to its main section headings; open the wiki page to browse "
            "detailed subheadings and examples.",
            "",
        ]
    )
    return "\n".join(lines)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: generate_wiki_guide.py WIKI_GIT_DIR OUTPUT_FILE")

    wiki_repo = Path(sys.argv[1])
    output_file = Path(sys.argv[2])
    try:
        git(wiki_repo, "rev-parse", "--git-dir")
    except subprocess.CalledProcessError:
        raise SystemExit(f"Wiki Git repository not found: {wiki_repo}")

    output_file.write_text(build_guide(wiki_repo), encoding="utf-8")


if __name__ == "__main__":
    main()
