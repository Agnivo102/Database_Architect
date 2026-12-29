#!/usr/bin/env python3
"""Evaluate semantic KNN topic labels without fitting a neural classifier.

The sentence encoder is pretrained. KNN assigns labels by comparing its
embeddings of topic phrases against reviewed examples and source headings.
The existing wiki page categories are weak labels; only a separate,
human-reviewed --gold-jsonl file can satisfy the deployment accuracy gate.
"""

import argparse
import json
import sys
from pathlib import Path

from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import GroupKFold
from sklearn.neighbors import NearestNeighbors


CATEGORY_NAMES = [
    "Starting with Linux",
    "SQL and database concepts",
    "Oracle architecture and administration",
    "Backup, recovery, and migration",
    "ASM, high availability, and multitenant",
    "Performance and troubleshooting",
    "Networking, storage, and security",
]


def read_jsonl(path):
    rows = []
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"{path}:{line_number}: invalid JSON") from error
            rows.append(row)
    return rows


def load_seed_examples(oracle_path, aliases_path):
    examples = []

    for row in read_jsonl(aliases_path):
        labels = row.get("labels")
        if not isinstance(labels, list) or not labels:
            raise ValueError(f"{aliases_path}: each concept needs a non-empty labels list")
        if any(label not in CATEGORY_NAMES for label in labels):
            raise ValueError(f"{aliases_path}: unknown label in {row.get('concept_id')}")
        phrases = [row.get("canonical"), *row.get("aliases", [])]
        for phrase in phrases:
            if not isinstance(phrase, str) or not phrase.strip():
                raise ValueError(
                    f"{aliases_path}: missing phrase in {row.get('concept_id')}"
                )
            examples.append(
                {
                    "text": phrase.strip(),
                    "labels": labels,
                    "group": f"alias:{row['concept_id']}",
                    "source": "manually curated alias",
                }
            )

    for row in read_jsonl(oracle_path):
        label = row.get("label")
        topic = row.get("topic")
        if label not in CATEGORY_NAMES or not isinstance(topic, str) or not topic.strip():
            raise ValueError(f"{oracle_path}: invalid Oracle topic record")
        examples.append(
            {
                "text": topic.strip(),
                "labels": [label],
                "group": f"oracle:{row.get('source_path', row.get('source', 'unknown'))}",
                "source": "Oracle Skills topic heading",
            }
        )

    return examples


def load_wiki_examples(wiki_repo, page_categories):
    import re
    import subprocess

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(wiki_repo), *args], stderr=subprocess.PIPE
        )

    examples = []
    for record in git("ls-tree", "-rz", "-r", "HEAD").split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        if not raw_path.endswith(b".md") or raw_path == b"Home.md":
            continue
        title = raw_path[:-3].decode("utf-8", "replace")
        page_match = re.match(r"^(\d+)", title)
        if page_match is None:
            continue
        labels = page_categories.get(int(page_match.group(1)), [])
        if not labels:
            continue
        blob_id = metadata.split()[2].decode()
        content = git("cat-file", "blob", blob_id).decode("utf-8", "replace")
        seen = set()
        for line in content.splitlines():
            heading = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
            if heading is None:
                continue
            topic = heading.group(1).strip()
            if topic and topic.casefold() not in seen:
                seen.add(topic.casefold())
                examples.append(
                    {
                        "text": topic,
                        "labels": labels,
                        "group": f"wiki:{title}",
                        "source": "weak wiki page label",
                    }
                )
    return examples


def make_encoder(model_name):
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as error:
        raise RuntimeError(
            "Install the pinned dependencies from requirements-topic-knn.txt."
        ) from error
    return SentenceTransformer(model_name, trust_remote_code=False, device="cpu")


def encode_examples(encoder, examples):
    return encoder.encode(
        [example["text"] for example in examples],
        batch_size=64,
        show_progress_bar=False,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )


class TopicKNN:
    def __init__(self, examples, embeddings, neighbors=7):
        if not examples:
            raise ValueError("At least one labeled example is required.")
        if len(examples) != len(embeddings):
            raise ValueError("Example and embedding counts differ.")
        self.examples = examples
        self.embeddings = embeddings
        self.index = NearestNeighbors(
            n_neighbors=min(neighbors, len(examples)),
            metric="cosine",
            algorithm="brute",
        ).fit(embeddings)

    def predict_scores(self, query_embeddings):
        distances, indices = self.index.kneighbors(query_embeddings)
        results = []
        for row_distances, row_indices in zip(distances, indices):
            scores = {label: 0.0 for label in CATEGORY_NAMES}
            totals = {label: 0 for label in CATEGORY_NAMES}
            for distance, index in zip(row_distances, row_indices):
                similarity = max(0.0, 1.0 - float(distance))
                for label in self.examples[index]["labels"]:
                    scores[label] += similarity
                    totals[label] += 1
            for label in CATEGORY_NAMES:
                if totals[label]:
                    scores[label] /= totals[label]
            results.append(
                sorted(scores.items(), key=lambda item: (-item[1], item[0]))
            )
        return results

    def predict(self, query_embeddings):
        return [scores[0][0] for scores in self.predict_scores(query_embeddings)]


def alias_group_validation(seed_examples, encoder, folds):
    aliases = [
        example
        for example in seed_examples
        if example["group"].startswith("alias:")
    ]
    external = [
        example
        for example in seed_examples
        if example["group"].startswith("oracle:")
    ]
    groups = [example["group"] for example in aliases]
    labels = [example["labels"][0] for example in aliases]
    if len(set(groups)) < folds:
        raise ValueError("Not enough curated alias concepts for the requested folds.")

    alias_embeddings = encode_examples(encoder, aliases)
    external_embeddings = encode_examples(encoder, external) if external else None
    splitter = GroupKFold(n_splits=folds)
    expected = []
    predicted = []

    for fold_number, (train_indices, test_indices) in enumerate(
        splitter.split(aliases, labels, groups), start=1
    ):
        held_out_phrases = {
            aliases[i]["text"].casefold().strip() for i in test_indices
        }
        fold_external = [
            example
            for example in external
            if example["text"].casefold().strip() not in held_out_phrases
        ]
        external_indices = [
            i
            for i, example in enumerate(external)
            if example["text"].casefold().strip() not in held_out_phrases
        ]
        train_examples = list(fold_external)
        train_vectors = (
            [external_embeddings[i] for i in external_indices]
            if external_indices
            else []
        )
        train_examples.extend(aliases[i] for i in train_indices)
        train_vectors.extend(alias_embeddings[i] for i in train_indices)
        classifier = TopicKNN(train_examples, train_vectors)
        fold_predictions = classifier.predict(alias_embeddings[test_indices])
        fold_labels = [labels[i] for i in test_indices]
        fold_accuracy = accuracy_score(fold_labels, fold_predictions)
        print(
            f"Alias concept fold {fold_number}: {fold_accuracy:.1%} "
            f"({len({groups[i] for i in test_indices})} held-out concepts)"
        )
        expected.extend(fold_labels)
        predicted.extend(fold_predictions)

    accuracy = accuracy_score(expected, predicted)
    print(
        f"Curated-alias held-out accuracy: {accuracy:.2%}. "
        "This checks paraphrase consistency, not wiki classification accuracy."
    )


def wiki_group_validation(seed_examples, wiki_examples, encoder, folds):
    groups = [example["group"] for example in wiki_examples]
    labels = [example["labels"][0] for example in wiki_examples]
    split_count = min(folds, len(set(groups)))
    if split_count < 2:
        raise ValueError("At least two wiki pages are required for held-out evaluation.")

    wiki_embeddings = encode_examples(encoder, wiki_examples)
    seed_embeddings = encode_examples(encoder, seed_examples)
    splitter = GroupKFold(n_splits=split_count)
    expected = []
    predicted = []

    for fold_number, (train_indices, test_indices) in enumerate(
        splitter.split(wiki_examples, labels, groups), start=1
    ):
        train_examples = list(seed_examples)
        train_vectors = [vector for vector in seed_embeddings]
        train_examples.extend(wiki_examples[i] for i in train_indices)
        train_vectors.extend(wiki_embeddings[i] for i in train_indices)
        classifier = TopicKNN(train_examples, train_vectors)
        fold_predictions = classifier.predict(wiki_embeddings[test_indices])
        fold_labels = [labels[i] for i in test_indices]
        print(
            f"Wiki page-held-out fold {fold_number}: "
            f"{accuracy_score(fold_labels, fold_predictions):.1%}"
        )
        expected.extend(fold_labels)
        predicted.extend(fold_predictions)

    accuracy = accuracy_score(expected, predicted)
    print(
        f"Wiki page-held-out agreement with weak page labels: {accuracy:.2%} "
        f"({len(wiki_examples)} headings). This is not a gold-label score."
    )
    print(
        classification_report(
            expected,
            predicted,
            labels=CATEGORY_NAMES,
            target_names=CATEGORY_NAMES,
            zero_division=0,
        )
    )


def gold_evaluation(seed_examples, gold_path, encoder, threshold):
    gold_examples = read_jsonl(gold_path)
    if not gold_examples:
        raise ValueError("The gold-label test file is empty.")
    train_texts = {example["text"].casefold().strip() for example in seed_examples}
    for index, row in enumerate(gold_examples, start=1):
        text = row.get("text")
        labels = row.get("labels")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"{gold_path}:{index}: missing test text")
        if not isinstance(labels, list) or not labels:
            raise ValueError(f"{gold_path}:{index}: add reviewed labels before testing")
        if len(labels) != 1:
            raise ValueError(
                f"{gold_path}:{index}: gold topics need exactly one primary label"
            )
        if any(label not in CATEGORY_NAMES for label in labels):
            raise ValueError(f"{gold_path}:{index}: unknown category")
        if text.casefold().strip() in train_texts:
            raise ValueError(f"{gold_path}:{index}: test phrase also occurs in training")

    classifier = TopicKNN(seed_examples, encode_examples(encoder, seed_examples))
    predictions = classifier.predict(
        encode_examples(encoder, [{"text": row["text"]} for row in gold_examples])
    )
    expected = [row["labels"][0] for row in gold_examples]
    accuracy = accuracy_score(expected, predictions)
    print(f"Human-reviewed gold-set top-1 accuracy: {accuracy:.2%}")
    print(
        classification_report(
            expected,
            predictions,
            labels=CATEGORY_NAMES,
            target_names=CATEGORY_NAMES,
            zero_division=0,
        )
    )
    if accuracy <= threshold:
        print(
            f"Deployment gate not met: gold accuracy must be greater than "
            f"{threshold:.0%}."
        )
        return 2
    print(
        "Gold accuracy exceeds the threshold, but this script does not deploy "
        "the classifier or change guide generation."
    )
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--oracle-data",
        type=Path,
        default=Path(__file__).parents[1] / "data/oracle_skills_topics.jsonl",
    )
    parser.add_argument(
        "--alias-data",
        type=Path,
        default=Path(__file__).parents[1] / "data/curated_topic_aliases.jsonl",
    )
    parser.add_argument("--wiki-git-dir", type=Path)
    parser.add_argument("--gold-jsonl", type=Path)
    parser.add_argument(
        "--model",
        default="sentence-transformers/all-MiniLM-L6-v2",
    )
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--threshold", type=float, default=0.95)
    args = parser.parse_args()

    try:
        seed_examples = load_seed_examples(args.oracle_data, args.alias_data)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Could not load topic examples: {error}") from error
    print(
        f"Loaded {len(seed_examples)} labeled topic phrases from "
        f"{len({example['group'] for example in seed_examples})} source concepts/files."
    )

    try:
        encoder = make_encoder(args.model)
        if args.gold_jsonl:
            return gold_evaluation(
                seed_examples, args.gold_jsonl, encoder, args.threshold
            )
        alias_group_validation(seed_examples, encoder, args.folds)
        if args.wiki_git_dir:
            page_categories = {}
            for category, page_numbers in [
                ("Starting with Linux", set(range(1, 11)) | {18, 19}),
                ("SQL and database concepts", set(range(11, 18)) | {71, 72}),
                (
                    "Oracle architecture and administration",
                    set(range(20, 32)) | {33, 35, 37, 38, 54, *range(56, 61), 70},
                ),
                (
                    "Backup, recovery, and migration",
                    set(range(39, 51)) | {52, 53, 66},
                ),
                (
                    "ASM, high availability, and multitenant",
                    {51, 55, 62, 63, 65, 67, 68},
                ),
                (
                    "Performance and troubleshooting",
                    {36, 64, 69, *range(73, 78), 79},
                ),
                (
                    "Networking, storage, and security",
                    {32, 34, 61, 78, 80},
                ),
            ]:
                for page_number in page_numbers:
                    page_categories.setdefault(page_number, []).append(category)
            wiki_examples = load_wiki_examples(args.wiki_git_dir, page_categories)
            wiki_group_validation(
                seed_examples, wiki_examples, encoder, args.folds
            )
        else:
            print(
                "No independent human-reviewed gold set supplied. "
                "No model or deployment artifact was created."
            )
    except (OSError, RuntimeError, ValueError) as error:
        raise SystemExit(f"Topic KNN evaluation failed: {error}") from error
    return 0


if __name__ == "__main__":
    sys.exit(main())
