#!/usr/bin/env python3
"""Manually train/evaluate multi-label topic categories with concept features.

Headings from the wiki inherit page-level subject labels, so cross-validation
measures agreement with weak labels, not verified topic correctness. The
classifier is not connected to guide generation.
"""

import argparse
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.sparse import hstack
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GroupKFold
from sklearn.multioutput import MultiOutputClassifier
from sklearn.pipeline import FeatureUnion
from xgboost import XGBClassifier


CATEGORY_NAMES = [
    "Starting with Linux",
    "SQL and database concepts",
    "Oracle architecture and administration",
    "Backup, recovery, and migration",
    "ASM, high availability, and multitenant",
    "Performance and troubleshooting",
    "Networking, storage, and security",
]

PAGE_CATEGORIES = {
    **{number: ["Starting with Linux"] for number in set(range(1, 11)) | {18, 19}},
    **{number: ["SQL and database concepts"] for number in set(range(11, 18)) | {71, 72}},
    **{
        number: ["Oracle architecture and administration"]
        for number in set(range(20, 32)) | {33, 35, 37, 38, 54, *range(56, 61), 70}
    },
    **{
        number: ["Backup, recovery, and migration"]
        for number in set(range(39, 51)) | {52, 53, 66}
    },
    **{
        number: ["ASM, high availability, and multitenant"]
        for number in {51, 55, 62, 63, 65, 67, 68}
    },
    **{
        number: ["Performance and troubleshooting"]
        for number in {36, 64, 69, *range(73, 78), 79}
    },
    **{
        number: ["Networking, storage, and security"]
        for number in {32, 34, 61, 78, 80}
    },
}

MODEL_PARAMETERS = {
    "n_estimators": 250,
    "max_depth": 4,
    "learning_rate": 0.08,
    "subsample": 0.9,
    "colsample_bytree": 0.9,
    "reg_lambda": 2,
}


def git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], stderr=subprocess.PIPE
    )


def normalize(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def load_jsonl(path):
    records = []
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"{path}:{line_number}: invalid JSON") from error
            records.append(record)
    return records


def extract_wiki_examples(wiki_repo):
    examples = []
    for record in git(wiki_repo, "ls-tree", "-rz", "-r", "HEAD").split(b"\0"):
        if not record:
            continue
        metadata, raw_path = record.split(b"\t", 1)
        if not raw_path.endswith(b".md") or raw_path == b"Home.md":
            continue

        page_title = raw_path[:-3].decode("utf-8", "replace")
        page_number = re.match(r"^(\d+)", page_title)
        if page_number is None:
            continue
        labels = PAGE_CATEGORIES.get(int(page_number.group(1)))
        if not labels:
            continue

        blob_id = metadata.split()[2].decode()
        content = git(wiki_repo, "cat-file", "blob", blob_id).decode(
            "utf-8", "replace"
        )
        seen_topics = set()
        for line in content.splitlines():
            heading = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
            if heading is None:
                continue
            topic = heading.group(1).strip()
            normalized = normalize(topic)
            if not normalized or normalized in seen_topics:
                continue
            seen_topics.add(normalized)
            examples.append(
                {
                    "text": topic,
                    "labels": labels,
                    "group": f"wiki:{page_title}",
                    "source": "weak wiki page label",
                }
            )
    return examples


def load_training_examples(oracle_path, aliases_path, linux_path):
    examples = []
    for row in load_jsonl(oracle_path):
        examples.append(
            {
                "text": row["topic"],
                "labels": [row["label"]],
                "group": f"oracle:{row['source_path']}",
                "source": "Oracle Skills topic heading",
            }
        )

    for row in load_jsonl(aliases_path):
        labels = row.get("labels")
        if not isinstance(labels, list) or not labels:
            raise ValueError(f"Concept {row.get('concept_id')} needs category labels.")
        if any(label not in CATEGORY_NAMES for label in labels):
            raise ValueError(f"Concept {row.get('concept_id')} has an unknown label.")
        phrases = [row.get("canonical"), *row.get("aliases", [])]
        for phrase in phrases:
            if not isinstance(phrase, str) or not phrase.strip():
                raise ValueError(f"Concept {row.get('concept_id')} has an empty phrase.")
            examples.append(
                {
                    "text": phrase.strip(),
                    "labels": labels,
                    "group": f"concept:{row['concept_id']}",
                    "source": "manually curated concept alias",
                }
            )

    for row in load_jsonl(linux_path):
        label = row.get("label")
        text = row.get("text")
        if label not in CATEGORY_NAMES or not isinstance(text, str) or not text.strip():
            raise ValueError(f"Invalid curated topic in {linux_path}.")
        examples.append(
            {
                "text": text.strip(),
                "labels": [label],
                "group": f"curated:{normalize(text)}",
                "source": "manually curated topic",
            }
        )

    return examples


def build_concept_lexicon(aliases_path):
    concepts = []
    for row in load_jsonl(aliases_path):
        phrases = [row["canonical"], *row["aliases"]]
        concepts.append(
            {
                "concept_id": row["concept_id"],
                "labels": row["labels"],
                "phrases": sorted(
                    {normalize(phrase) for phrase in phrases if normalize(phrase)},
                    key=lambda phrase: (-len(phrase.split()), -len(phrase), phrase),
                ),
            }
        )
    return concepts


class ConceptFeatureBuilder:
    """Turn topic phrases into word, character, and concept-match features."""

    def __init__(self, concepts):
        self.concepts = concepts
        self.text_vectorizer = FeatureUnion(
            [
                (
                    "word",
                    TfidfVectorizer(
                        ngram_range=(1, 2),
                        max_features=12000,
                        sublinear_tf=True,
                        strip_accents="unicode",
                    ),
                ),
                (
                    "char",
                    TfidfVectorizer(
                        analyzer="char_wb",
                        ngram_range=(3, 5),
                        max_features=12000,
                        sublinear_tf=True,
                    ),
                ),
            ]
        )
        self.concept_vectorizer = DictVectorizer(sparse=True)

    def concept_features(self, text):
        normalized = normalize(text)
        words = set(normalized.split())
        features = {}
        category_strength = Counter()

        for concept in self.concepts:
            best_match = 0.0
            for phrase in concept["phrases"]:
                if not phrase:
                    continue
                phrase_words = set(phrase.split())
                if f" {phrase} " in f" {normalized} ":
                    score = 1.0
                else:
                    overlap = len(words & phrase_words)
                    score = overlap / max(1, len(phrase_words))
                    if len(phrase_words) == 1 and score:
                        score *= 0.6
                best_match = max(best_match, score)

            if best_match >= 0.34:
                features[f"concept::{concept['concept_id']}"] = best_match
                for label in concept["labels"]:
                    category_strength[label] = max(
                        category_strength[label], best_match
                    )

        for label in CATEGORY_NAMES:
            features[f"concept_category::{label}"] = category_strength[label]
        features["concept_match_count"] = sum(
            value > 0 for key, value in features.items() if key.startswith("concept::")
        )
        return features

    def fit_transform(self, texts):
        text_features = self.text_vectorizer.fit_transform(texts)
        concept_features = self.concept_vectorizer.fit_transform(
            [self.concept_features(text) for text in texts]
        )
        return hstack([text_features, concept_features], format="csr")

    def transform(self, texts):
        text_features = self.text_vectorizer.transform(texts)
        concept_features = self.concept_vectorizer.transform(
            [self.concept_features(text) for text in texts]
        )
        return hstack([text_features, concept_features], format="csr")


def label_matrix(examples):
    unknown = {
        label
        for example in examples
        for label in example["labels"]
        if label not in CATEGORY_NAMES
    }
    if unknown:
        raise ValueError(f"Unknown categories: {sorted(unknown)}")
    return np.asarray(
        [
            [int(category in example["labels"]) for category in CATEGORY_NAMES]
            for example in examples
        ],
        dtype=np.int8,
    )


def new_model():
    estimator = XGBClassifier(
        objective="binary:logistic",
        eval_metric="logloss",
        n_jobs=2,
        random_state=42,
        verbosity=0,
        **MODEL_PARAMETERS,
    )
    return MultiOutputClassifier(estimator, n_jobs=1)


def predict_probabilities(model, features):
    category_probabilities = model.predict_proba(features)
    return np.column_stack(
        [
            probabilities[:, 1]
            if probabilities.shape[1] > 1
            else np.zeros(probabilities.shape[0])
            for probabilities in category_probabilities
        ]
    )


def metrics(expected, predicted):
    return {
        "subset_accuracy": float(accuracy_score(expected, predicted)),
        "micro_precision": float(
            precision_score(expected, predicted, average="micro", zero_division=0)
        ),
        "micro_recall": float(
            recall_score(expected, predicted, average="micro", zero_division=0)
        ),
        "micro_f1": float(
            f1_score(expected, predicted, average="micro", zero_division=0)
        ),
    }


def external_training_rows(examples, held_out_texts):
    blocked = {normalize(text) for text in held_out_texts}
    return [
        example
        for example in examples
        if normalize(example["text"]) not in blocked
    ]


def cross_validate(wiki_examples, supplemental_examples, concepts, folds):
    groups = [example["group"] for example in wiki_examples]
    wiki_labels = label_matrix(wiki_examples)
    splitter = GroupKFold(n_splits=min(folds, len(set(groups))))
    predictions = np.zeros_like(wiki_labels)
    probabilities = np.zeros(wiki_labels.shape, dtype=np.float32)

    for fold_number, (train_indices, test_indices) in enumerate(
        splitter.split(wiki_examples, groups=groups), start=1
    ):
        held_out = [wiki_examples[index] for index in test_indices]
        fold_supplemental = external_training_rows(
            supplemental_examples, [example["text"] for example in held_out]
        )
        fold_training = fold_supplemental + [
            wiki_examples[index] for index in train_indices
        ]
        train_y = label_matrix(fold_training)
        test_y = wiki_labels[test_indices]

        features = ConceptFeatureBuilder(concepts)
        train_x = features.fit_transform(
            [example["text"] for example in fold_training]
        )
        test_x = features.transform([example["text"] for example in held_out])
        model = new_model()
        model.fit(train_x, train_y)
        fold_probabilities = predict_probabilities(model, test_x)
        fold_predictions = (fold_probabilities >= 0.5).astype(np.int8)
        predictions[test_indices] = fold_predictions
        probabilities[test_indices] = fold_probabilities

        held_out_pages = len({groups[index] for index in test_indices})
        fold_scores = metrics(test_y, fold_predictions)
        print(
            f"Fold {fold_number}: subset accuracy "
            f"{fold_scores['subset_accuracy']:.1%}, micro-F1 "
            f"{fold_scores['micro_f1']:.1%} "
            f"({held_out_pages} held-out pages, {len(test_indices)} topics)"
        )

    return wiki_labels, predictions, probabilities


def save_model(output_dir, examples, concepts, threshold, scores):
    output_dir.mkdir(parents=True, exist_ok=True)
    builder = ConceptFeatureBuilder(concepts)
    train_x = builder.fit_transform([example["text"] for example in examples])
    model = new_model()
    model.fit(train_x, label_matrix(examples))

    model_dir = output_dir / "xgboost"
    model_dir.mkdir(parents=True, exist_ok=True)
    for index, category in enumerate(CATEGORY_NAMES):
        model.estimators_[index].save_model(model_dir / f"category-{index}.json")

    (output_dir / "metadata.json").write_text(
        json.dumps(
            {
                "categories": CATEGORY_NAMES,
                "concepts": concepts,
                "training_example_count": len(examples),
                "weak_page_labels": True,
                "evaluation": scores,
                "threshold": threshold,
                "feature_types": ["word_tfidf", "character_tfidf", "concept_match_scores"],
                "decision_threshold": 0.5,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    import joblib

    joblib.dump(
        {
            "text_vectorizer": builder.text_vectorizer,
            "concept_vectorizer": builder.concept_vectorizer,
        },
        output_dir / "feature_transformers.joblib",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wiki_git_dir", type=Path)
    parser.add_argument(
        "--oracle-data",
        type=Path,
        default=Path(__file__).parent / "data/oracle_skills_topics.jsonl",
    )
    parser.add_argument(
        "--alias-data",
        type=Path,
        default=Path(__file__).parent / "data/curated_topic_aliases.jsonl",
    )
    parser.add_argument(
        "--linux-data",
        type=Path,
        default=Path(__file__).parent / "data/curated_linux_topics.jsonl",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("model-artifact"),
    )
    parser.add_argument("--threshold", type=float, default=0.95)
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--save-model", action="store_true")
    args = parser.parse_args()

    try:
        git(args.wiki_git_dir, "rev-parse", "--git-dir")
        wiki_examples = extract_wiki_examples(args.wiki_git_dir)
        supplemental = load_training_examples(
            args.oracle_data, args.alias_data, args.linux_data
        )
        concepts = build_concept_lexicon(args.alias_data)
        if not wiki_examples:
            raise ValueError("No categorized wiki headings found.")
        if not supplemental:
            raise ValueError("No supplemental training examples found.")
        if len(set(example["group"] for example in wiki_examples)) < 2:
            raise ValueError("At least two wiki pages are required for held-out evaluation.")

        counts = Counter(example["source"] for example in supplemental)
        print(
            f"Wiki evaluation set: {len(wiki_examples)} headings across "
            f"{len({example['group'] for example in wiki_examples})} pages."
        )
        print(
            f"Supplemental examples: {len(supplemental)} "
            f"({dict(counts)})."
        )
        print(
            "Concept feature layer: "
            f"{len(concepts)} concepts, "
            f"{sum(len(concept['phrases']) for concept in concepts)} canonical/alias phrases."
        )
        print(
            "Warning: wiki headings inherit page-level labels. Evaluation is "
            "agreement with weak labels, not a human-verified accuracy score."
        )

        expected, predicted, _ = cross_validate(
            wiki_examples, supplemental, concepts, args.folds
        )
        scores = metrics(expected, predicted)
        print(
            f"\nPage-held-out subset accuracy: {scores['subset_accuracy']:.2%}"
        )
        print(
            f"Multi-label micro-precision: {scores['micro_precision']:.2%}; "
            f"micro-recall: {scores['micro_recall']:.2%}; "
            f"micro-F1: {scores['micro_f1']:.2%}"
        )
        print(
            classification_report(
                expected,
                predicted,
                target_names=CATEGORY_NAMES,
                zero_division=0,
            )
        )

        if not args.save_model:
            print("Evaluation-only run; no classifier artifact was written.")
            return 0
        if scores["subset_accuracy"] <= args.threshold:
            print(
                f"Model not saved: subset accuracy must exceed "
                f"{args.threshold:.0%}."
            )
            return 2
        if scores["micro_f1"] <= args.threshold:
            print(
                f"Model not saved: micro-F1 must also exceed "
                f"{args.threshold:.0%}."
            )
            return 2

        save_model(
            args.output_dir,
            supplemental + wiki_examples,
            concepts,
            args.threshold,
            scores,
        )
        print(f"Saved model artifact to {args.output_dir}")
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Training/evaluation failed: {error}") from error


if __name__ == "__main__":
    sys.exit(main())
