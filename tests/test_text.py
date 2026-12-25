import ast
import unittest
from pathlib import Path

from skytux_voice import text


class TranslationTest(unittest.TestCase):
    def test_every_text_is_translated_and_used(self):
        used, other = set(), set()
        for file in Path(text.__file__).parent.glob("*.py"):
            if file.name == "text.py":
                continue
            for node in ast.walk(ast.parse(file.read_text("utf-8"))):
                if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "_":
                    if isinstance(node.args[0], ast.Constant):
                        used.add(node.args[0].value)
                elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                    other.add(node.value)
        self.assertEqual(used - set(text.TR), set())
        self.assertEqual(set(text.TR) - used - other, set())


if __name__ == "__main__":
    unittest.main()
