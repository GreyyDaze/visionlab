import unittest

from visionlab.core.critic import _ratings


class TestCritic(unittest.TestCase):
    def test_ratings_parsing(self):
        self.assertEqual(_ratings("7, 8", 2), [0.7, 0.8])
        self.assertEqual(_ratings("9", 2), [0.9, 0.5])
        self.assertEqual(_ratings("no numbers", 1), [0.5])
        self.assertEqual(_ratings("12, -3", 2), [1.0, 0.0])


if __name__ == "__main__":
    unittest.main()
