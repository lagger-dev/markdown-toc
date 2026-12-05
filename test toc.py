import unittest
import toc


SAMPLE = """# Проект
text
## Установка
```
# это не заголовок
```
## Установка
### Детали
#### Слишком глубоко
"""


class TocTests(unittest.TestCase):
    def test_skips_code_and_deep_levels(self):
        items = toc.headings(SAMPLE.splitlines(), 3)
        self.assertEqual([t for _, t, _ in items], ["Проект", "Установка", "Установка", "Детали"])

    def test_duplicate_anchors_get_suffix(self):
        items = toc.headings(SAMPLE.splitlines(), 3)
        self.assertEqual(items[1][2], "установка")
        self.assertEqual(items[2][2], "установка-1")

    def test_indentation_relative_to_top_level(self):
        out = toc.build_toc(["## A", "### B"], 3)
        self.assertEqual(out, "- [A](#a)\n  - [B](#b)")

    def test_insert_between_marks(self):
        doc = "x\n<!-- toc -->\nold\n<!-- /toc -->\ny"
        new = toc.insert_toc(doc, "- [A](#a)")
        self.assertEqual(new, "x\n<!-- toc -->\n- [A](#a)\n<!-- /toc -->\ny")

    def test_slugify_keeps_cyrillic(self):
        self.assertEqual(toc.slugify("Как запустить!"), "как-запустить")


if __name__ == "__main__":
    unittest.main()
