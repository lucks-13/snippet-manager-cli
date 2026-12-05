import io
import json
import os
import sys
import tempfile
import unittest
import snip
from unittest.mock import patch

class TestSnippet(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.sample_file = os.path.join(self.temp_dir.name, "snippets.json")
        self.data_patcher = patch.object(snip, "data_file", self.sample_file)
        self.cl
