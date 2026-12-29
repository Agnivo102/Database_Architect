import unittest

from xgboost_train import CATEGORY_NAMES, ConceptFeatureBuilder


class ConceptFeatureBuilderTests(unittest.TestCase):
    def setUp(self):
        self.builder = ConceptFeatureBuilder(
            [
                {
                    "concept_id": "sql.join",
                    "labels": ["SQL and database concepts"],
                    "phrases": ["sql joins", "join related tables"],
                },
                {
                    "concept_id": "oracle.asm",
                    "labels": [
                        "Oracle architecture and administration",
                        "ASM, high availability, and multitenant",
                    ],
                    "phrases": ["automatic storage management", "asm disk group"],
                },
            ]
        )
        self.builder.fit_transform(
            [
                "SQL joins combine related tables",
                "Automatic Storage Management and ASM disk groups",
            ]
        )

    def test_alias_matches_concept_and_category_features(self):
        features = self.builder.concept_features("Join related tables")

        self.assertEqual(features["concept::sql.join"], 1.0)
        self.assertEqual(
            features["concept_category::SQL and database concepts"], 1.0
        )

    def test_concept_can_provide_multiple_category_features(self):
        features = self.builder.concept_features("ASM disk group administration")

        self.assertGreater(features["concept::oracle.asm"], 0)
        self.assertGreater(
            features[
                "concept_category::Oracle architecture and administration"
            ],
            0,
        )
        self.assertGreater(
            features[
                "concept_category::ASM, high availability, and multitenant"
            ],
            0,
        )
        self.assertEqual(len(CATEGORY_NAMES), 7)

    def test_short_alias_does_not_match_inside_another_word(self):
        builder = ConceptFeatureBuilder(
            [
                {
                    "concept_id": "linux.cat",
                    "labels": ["Starting with Linux"],
                    "phrases": ["cat"],
                }
            ]
        )
        builder.fit_transform(["cat reads files"])

        features = builder.concept_features("catalog listing")
        self.assertNotIn("concept::linux.cat", features)
        self.assertEqual(features["concept_match_count"], 0)


if __name__ == "__main__":
    unittest.main()
