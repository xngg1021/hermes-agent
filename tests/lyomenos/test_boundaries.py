import itertools
import unittest

from architecture.check_genesis import check_source


class Boundaries(unittest.TestCase):
    def test_edges(self):
        names = "contracts domain ports runtime drivers interfaces bootstrap".split()
        matrix = ("0000000", "1000000", "1000000", "1110000", "1010000", "1010000", "1011110")
        for row, col in itertools.product(range(len(names)), repeat=2):
            src, dst = names[row], names[col]
            for code in (f"from .{dst} import Item", f"from . import {dst}",
                         f"import lyomenos.{dst} as dep", f"from lyomenos import {dst}"):
                with self.subTest(src=src, dst=dst, code=code):
                    if matrix[row][col] == "1":
                        self.assertEqual(check_source(src, code), {dst})
                    else:
                        with self.assertRaises(ValueError):
                            check_source(src, code)

    def test_legacy_and_dynamic_dependencies(self):
        for code in (
            "def later():\n    import hermes_cli.config",
            "from agent import helper", "from ..gateway import start",
            "import importlib as loader; loader.import_module(name)",
            "from importlib import import_module as load; load(name)",
            "resolve = __import__; resolve(name)", "from lyomenos.unknown import X",
            "from .contracts import *", "from .contracts.other import X",
            "import subprocess as worker", "import sqlite3", "import lyomenos",
        ):
            with self.subTest(code=code), self.assertRaises(ValueError):
                check_source("domain", code)
        self.assertEqual(check_source("domain", "text = 'import agent'"), set())
