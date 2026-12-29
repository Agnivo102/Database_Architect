Curated topic alias seeds

curated_topic_aliases.jsonl contains human-authored canonical topic names and
alternate phrasings for the guide's seven categories. These are seed examples,
not a 95%-accurate gold test set. Review or correct labels before relying on
predictions.

oracle_skills_topics.jsonl contains source-linked Markdown headings from the
Oracle-owned oracle/skills repository at the pinned commit listed in
ORACLE_SKILLS_ATTRIBUTION.txt. Its category labels come from mapped source
document areas and may not always match the guide's taxonomy.

Do not use the generated wiki page categories as a gold test set: headings
inherit the page's category even when an individual topic belongs elsewhere.
A separate human-reviewed test set is required before considering automatic
categorization.
