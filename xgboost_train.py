#!/usr/bin/env python3
"""Train and evaluate a topic classifier from the categorized wiki headings.

The current category assignments are weak labels: every heading inherits its
wiki page's existing guide category. A page-held-out score measures agreement
with those assignments, not independently verified topic labels.
"""

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import StratifiedGroupKFold
from xgboost import XGBClassifier


CATEGORIES = [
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
]

LABEL_BY_PAGE = {
    page_number: category
    for category, page_numbers in CATEGORIES
    for page_number in page_numbers
}
CATEGORY_NAMES = [category for category, _ in CATEGORIES]


def git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], stderr=subprocess.PIPE
    )


def extract_examples(wiki_repo):
    records = git(wiki_repo, "ls-tree", "-rz", "-r", "HEAD").split(b"\0")
    examples = []

    for record in records:
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        if not raw_path.endswith(b".md") or raw_path == b"Home.md":
            continue

        page_title = raw_path[:-3].decode("utf-8", "replace")
        match = re.match(r"^(\d+)", page_title)
        if not match:
            continue
        category = LABEL_BY_PAGE.get(int(match.group(1)))
        if category is None:
            continue

        blob_id = metadata.split()[2].decode()
        content = git(wiki_repo, "cat-file", "blob", blob_id).decode(
            "utf-8", "replace"
        )
        display_title = re.sub(
            r"^\d+[a-zA-Z]?[-.:]*", "", page_title
        ).replace("-", " ")

        for line in content.splitlines():
            heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
            if not heading:
                continue
            topic = heading.group(2).strip()
            if not topic:
                continue

            level = len(heading.group(1))
            text = f"page {display_title} heading level {level} topic {topic}"
            examples.append(
                {
                    "text": text,
                    "label": category,
                    "group": page_title,
                    "topic": topic,
                }
            )

    return examples


def new_classifier():
    return XGBClassifier(
        objective="multi:softprob",
        num_class=len(CATEGORY_NAMES),
        n_estimators=250,
        max_depth=4,
        learning_rate=0.08,
        subsample=0.9,
        colsample_bytree=0.9,
        reg_lambda=2,
        eval_metric="mlogloss",
        n_jobs=2,
        random_state=42,
        verbosity=0,
    )


def cross_validated_predictions(examples, folds):
    texts = [example["text"] for example in examples]
    labels = [CATEGORY_NAMES.index(example["label"]) for example in examples]
    groups = [example["group"] for example in examples]
    splitter = StratifiedGroupKFold(
        n_splits=folds,
        shuffle=True,
        random_state=42,
    )
    predictions = [None] * len(examples)

    for fold_number, (train_indices, test_indices) in enumerate(
        splitter.split(texts, labels, groups), start=1
    ):
        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True,
        )
        training_features = vectorizer.fit_transform(
            [texts[i] for i in train_indices]
        )
        test_features = vectorizer.transform([texts[i] for i in test_indices])
        model = new_classifier()
        model.fit(training_features, [labels[i] for i in train_indices])
        fold_predictions = model.predict(test_features).astype(int)
        for index, prediction in zip(test_indices, fold_predictions):
            predictions[index] = int(prediction)
        fold_accuracy = accuracy_score(
            [labels[i] for i in test_indices], fold_predictions
        )
        held_out_pages = len({groups[i] for i in test_indices})
        print(
            f"Fold {fold_number}: {fold_accuracy:.1%} accuracy "
            f"({held_out_pages} held-out pages, {len(test_indices)} topics)"
        )

    return labels, predictions


def save_model(output_dir, examples, accuracy):
    output_dir.mkdir(parents=True, exist_ok=True)
    texts = [example["text"] for example in examples]
    labels = [CATEGORY_NAMES.index(example["label"]) for example in examples]
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=10000,
        sublinear_tf=True,
    )
    features = vectorizer.fit_transform(texts)
    model = new_classifier()
    model.fit(features, labels)
    model.save_model(output_dir / "wiki_topic_classifier.json")

    vectorizer_data = {
        "ngram_range": list(vectorizer.ngram_range),
        "max_features": vectorizer.max_features,
        "sublinear_tf": vectorizer.sublinear_tf,
        "vocabulary": vectorizer.vocabulary_,
        "idf": vectorizer.idf_.tolist(),
    }
    (output_dir / "tfidf_vectorizer.json").write_text(
        json.dumps(vectorizer_data, ensure_ascii=False, separators=(",", ":"))
        + "\n",
        encoding="utf-8",
    )
    metadata = {
        "categories": CATEGORY_NAMES,
        "training_topic_count": len(examples),
        "training_page_count": len({example["group"] for example in examples}),
        "page_grouped_cross_validation_accuracy": accuracy,
        "weak_label_source": "existing page-to-subject assignments in xgboost_train.py",
    }
    (output_dir / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wiki_git_dir", type=Path)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("models/wiki-topic-classifier"),
    )
    parser.add_argument("--threshold", type=float, default=0.95)
    parser.add_argument("--folds", type=int, default=5)
    args = parser.parse_args()

    try:
        git(args.wiki_git_dir, "rev-parse", "--git-dir")
    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        raise SystemExit(f"Invalid wiki Git directory: {args.wiki_git_dir}") from error

    examples = extract_examples(args.wiki_git_dir)
    if not examples:
        raise SystemExit("No categorized Markdown headings found in the wiki.")

    page_counts = Counter(example["group"] for example in examples)
    print(
        f"Training data: {len(examples)} headings from "
        f"{len(page_counts)} categorized wiki pages."
    )
    print("Labels are inherited from each page's existing subject category.")

    try:
        labels, predictions = cross_validated_predictions(examples, args.folds)
    except ValueError as error:
        raise SystemExit(f"Cross-validation could not be completed: {error}") from error

    accuracy = accuracy_score(labels, predictions)
    print(
        f"\nPage-held-out accuracy: {accuracy:.2%} "
        f"(required: greater than {args.threshold:.0%})"
    )
    print(
        classification_report(
            labels,
            predictions,
            labels=list(range(len(CATEGORY_NAMES))),
            target_names=CATEGORY_NAMES,
            zero_division=0,
        )
    )

    if accuracy <= args.threshold:
        print(
            f"Not saving a model: accuracy must be greater than "
            f"{args.threshold:.0%}."
        )
        return 2

    save_model(args.output_dir, examples, accuracy)
    print(f"Saved trained model artifacts to {args.output_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
