import unittest

from visionlab.core.prompts import compact_prompt


class TestPrompts(unittest.TestCase):
    def test_drops_quality_filler(self):
        result = compact_prompt("a red mug, 8K resolution, photorealistic, on marble")
        self.assertNotIn("8K", result)
        self.assertNotIn("photorealistic", result)
        self.assertIn("a red mug", result)

    def test_keeps_leading_scene_within_budget(self):
        clauses = ", ".join(f"detail word{i}" for i in range(40))
        result = compact_prompt(clauses, max_words=10)
        self.assertLessEqual(len(result.split()), 10)
        self.assertTrue(result.startswith("detail word0"))


if __name__ == "__main__":
    unittest.main()
