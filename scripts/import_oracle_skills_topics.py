#!/usr/bin/env python3
"""Extract short, attributed topic headings from an Oracle Skills API archive."""

import argparse
import json
import re
import tarfile
from pathlib import Path, PurePosixPath


SOURCE_REPOSITORY = "oracle/skills"
SOURCE_COMMIT = "c49153f27308b7cfafa2eb8c583bf22b18d20b88"
SOURCE_ROOT = "oracle-skills-c49153f"
SOURCE_URL = f"https://github.com/{SOURCE_REPOSITORY}"

CATEGORY_RULES = [
    (
        "Performance and troubleshooting",
        (
            "db/sql-dev/sql-tuning.md",
            "db/performance/",
            "db/monitoring/adrci-usage.md",
            "db/monitoring/alert-log-analysis.md",
            "db/monitoring/health-monitor.md",
            "db/monitoring/top-sql-queries.md",
            "db/sqlcl/sqlcl-awr.md",
            "db/agent/ora-error-catalog.md",
        ),
    ),
    (
        "SQL and database concepts",
        (
            "db/sql-dev/",
            "db/plsql/",
            "db/design/",
            "db/appdev/sql.md",
            "db/appdev/transaction-management.md",
            "db/appdev/locking-concurrency.md",
            "db/appdev/sequences-identity.md",
            "db/features/database-links.md",
            "db/features/materialized-views.md",
            "db/features/virtual-columns.md",
        ),
    ),
    (
        "Oracle architecture and administration",
        (
            "db/admin/",
            "db/architecture/exadata-features.md",
            "db/architecture/inmemory-column-store.md",
            "db/containers/enterprise.md",
            "db/containers/enterprise_ru.md",
            "db/containers/free.md",
            "db/containers/instantclient.md",
            "db/monitoring/space-management.md",
        ),
    ),
    (
        "Backup, recovery, and migration",
        (
            "db/backup-recovery/",
            "db/migrations/",
        ),
    ),
    (
        "ASM, high availability, and multitenant",
        (
            "db/data-guard/",
            "db/architecture/multitenant.md",
            "db/architecture/rac-concepts.md",
            "db/containers/rac.md",
            "db/containers/gsm.md",
        ),
    ),
    (
        "Networking, storage, and security",
        (
            "db/security/",
            "db/architecture/oracle-cloud-oci.md",
            "db/containers/cman.md",
        ),
    ),
]

GENERIC_HEADINGS = {
    "conclusion",
    "contents",
    "introduction",
    "next steps",
    "overview",
    "prerequisites",
    "references",
    "related topics",
    "resources",
    "see also",
    "summary",
    "table of contents",
}


def category_for_path(path):
    for category, rules in CATEGORY_RULES:
        if any(path.startswith(rule) if rule.endswith("/") else path == rule for rule in rules):
            return category
    return None


def extract_topics(archive_path):
    topics = {}
    with tarfile.open(archive_path, "r:gz") as archive:
        for member in archive.getmembers():
            path = PurePosixPath(member.name)
            if (
                not member.isfile()
                or len(path.parts) < 3
                or path.parts[0] != SOURCE_ROOT
            ):
                continue

            relative_path = PurePosixPath(*path.parts[1:]).as_posix()
            category = category_for_path(relative_path)
            if category is None or not relative_path.endswith(".md"):
                continue

            source_file = archive.extractfile(member)
            if source_file is None:
                continue
            content = source_file.read().decode("utf-8", "replace")
            first_heading = re.search(
                r"^#\s+(.+?)\s*#*\s*$", content, re.MULTILINE
            )
            document_title = (
                first_heading.group(1).strip()
                if first_heading
                else PurePosixPath(relative_path).stem.replace("-", " ")
            )
            for line in content.splitlines():
                heading = re.match(r"^(#{1,3})\s+(.+?)\s*#*\s*$", line)
                if heading is None:
                    continue
                topic = heading.group(2).strip()
                if (
                    len(topic) < 4
                    or len(topic) > 160
                    or topic.casefold() in GENERIC_HEADINGS
                ):
                    continue

                text = f"page {document_title} topic {topic}"
                key = (category, text.casefold())
                topics.setdefault(
                    key,
                    {
                        "text": text,
                        "topic": topic,
                        "document_title": document_title,
                        "label": category,
                        "source": SOURCE_REPOSITORY,
                        "source_commit": SOURCE_COMMIT,
                        "source_path": relative_path,
                        "source_url": (
                            f"{SOURCE_URL}/blob/{SOURCE_COMMIT}/{relative_path}"
                        ),
                    },
                )
    return sorted(
        topics.values(),
        key=lambda item: (
            item["label"],
            item["source_path"],
            item["topic"].casefold(),
        ),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    records = extract_topics(args.archive)
    if not records:
        raise SystemExit("No topic headings from mapped Oracle Skills documents.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as output:
        for record in records:
            output.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"Wrote {len(records)} Oracle topic headings to {args.output}.")


if __name__ == "__main__":
    main()
