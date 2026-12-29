XGBoost concept feature training

curated_topic_aliases.jsonl is the middle-layer concept table. Each record
defines:

- concept_id: stable feature key
- canonical: preferred topic wording
- aliases: alternate words and phrases for the same concept
- labels: one or more guide categories for the concept

The trainer uses topic text without the wiki page title. It builds word and
character TF-IDF features, then adds a feature for each matched concept and
per-category concept evidence. A multi-output XGBoost classifier predicts
zero or more categories from those features.

To add a concept, keep the concept_id stable, add realistic paraphrases to
aliases, and have a human review its labels. Alias variants for one concept
must remain in the same validation group.

Oracle headings are source-linked, but category labels are mapped from source
document areas. Wiki labels are inherited from page categories. Those weak
labels are not an independent gold test set; see
CURATED_TOPIC_ALIASES_README.txt and ORACLE_SKILLS_ATTRIBUTION.txt.

Run `.github/workflows/train-topic-classifier.yml` manually. Evaluation is
the default. Requesting artifact output still requires both held-out subset
accuracy and multi-label micro-F1 to exceed 95%. Wiki guide regeneration is
also manual through `.github/workflows/update-wiki-guide.yml`; topic
predictions are not connected to guide generation.
