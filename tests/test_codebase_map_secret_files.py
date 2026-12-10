"""No file is left out of the snapshot for a name that speaks of secrets.

The owner's rule of 10 December 2026: what is in the project is in the project. The walk once left out the files
whose name spoke of secrets (`secrets.yaml`, `credentials.py`, `*.pem`, `.npmrc`, a `*secret*` file holding a generated
value), so a module named `secrets.rs` was missing from the map and from the build. A secret in a text is masked by
Secretlint where the text leaves for a model (`secret_mask`). An environment file is walked as any other file; its
kind is not one the snapshot records (`source_files.is_inventory_path`), so it is counted in `unread`.
"""

import base64
from pathlib import Path
import random
import shutil
import tempfile
import unittest

from daodan.core import file_inventory, snapshot, source_files

# Generated at run time, so this file holds no generated value of its own.
TOKEN = base64.urlsafe_b64encode(random.Random(2026).randbytes(30)).decode()
CODE = {
    "app.js": "export const app = 1;\n",
    "secretCipher.js": "export function encrypt(text) { return text; }\n",
    "secret_keys.py": f'ACCESS_KEY = "{TOKEN}"\n',
    "credentials.py": "def load():\n    return {}\n",
    "secrets.rs": "pub fn load() {}\n",
}
ENVIRONMENT = {".env": "TOKEN=1\n", ".env.example": "TOKEN=\n", "service.env": "TOKEN=1\n"}
OTHER = {
    ".npmrc": "legacy-peer-deps=true\n",
    "server.pem": "harmless\n",
    "id_rsa": "harmless\n",
    "main.tfstate": "{}\n",
}


class SecretFilesTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        for name, text in {**CODE, **OTHER, **ENVIRONMENT}.items():
            (self.root / name).write_text(text, encoding="utf-8")

    def test_the_walk_yields_every_file_and_leaves_none_out_for_its_name(self):
        walked = sorted(path.name for path in source_files.iter_walked(self.root))
        self.assertEqual(walked, sorted({**CODE, **OTHER, **ENVIRONMENT}))

    def test_the_snapshot_names_no_file_as_forbidden(self):
        header = file_inventory.write(self.root, self.root.parent / f"{self.root.name}.sqlite")
        self.addCleanup((self.root.parent / f"{self.root.name}.sqlite").unlink, True)
        self.assertEqual([entry for entry in header["excluded"] if entry["why"] == "forbidden"], [])

    def test_the_snapshot_records_code_whose_name_speaks_of_secrets(self):
        self.assertLessEqual(set(CODE), {path.name for path in snapshot.iter_files(self.root)})


if __name__ == "__main__":
    unittest.main()
