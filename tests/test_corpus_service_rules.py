"""External services found in pinned project-model fixtures."""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "tests/fixtures/benchmarks/project-model"
from daodan.core import service_registry  # noqa: E402
from daodan.core import stack_analyser  # noqa: E402
from test_codebase_map_stack_recognition import declared  # noqa: E402

# A package the project references and never uses: its reference says in a trap that this is no service of the project.
REFERENCED_ONLY = {("ardalis-cleanarchitecture", "Azure Application Insights"), ("jellyfin", "Graylog")}


class CorpusServiceRulesTests(unittest.TestCase):
    def work(self) -> Path:
        return Path(self.enterContext(tempfile.TemporaryDirectory(prefix="corpus-service-")))

    @classmethod
    def setUpClass(cls):
        cls.entries = {entry["id"]: entry for entry in service_registry.load()["entries"]}
        with (CORPUS / "service-rule-evidence.tsv").open(encoding="utf-8", newline="") as stream:
            cls.evidence = list(csv.DictReader(stream, delimiter="\t"))

    def test_corpus_evidence_identifies_a_labelled_service(self):
        labels = {}
        for row in self.evidence:
            fixture = row["fixture"]
            with self.subTest(fixture=fixture, signal=row["signal"]):
                if fixture not in labels:
                    expected = CORPUS / "fixtures" / fixture / "expected.json"
                    if not expected.is_file():
                        expected = ROOT / "examples" / fixture / "expected.json"
                    labels[fixture] = json.loads(expected.read_text(encoding="utf-8"))
                service, label = row["expected_service"], labels[fixture]
                if (fixture, service) in REFERENCED_ONLY:
                    self.assertTrue(any(service in trap and "not a service" in trap for trap in label["traps"]))
                else:
                    self.assertIn(service, {s["name"] for s in label["services"]})
                self.assertGreater(int(row["line"]), 0)
                self.assertEqual(service_registry.entry_category(self.entries[row["id"]]), "service")

    @pytest.mark.usefixtures("real_stack")
    def test_corpus_signals_survive_the_registry_build(self):
        # The `hosts` signals are the registry's (its `hosts`, from the release's catalogue), the `env` ones the
        # catalogue's own (`dotenv`); a package is recognized by the release.
        rules = {rule["tech"]: rule for rule in stack_analyser.catalogue()}
        found = declared(self.work(), [(row["selector"], row["signal"]) for row in self.evidence
                                       if row["selector"] not in {"env", "hosts"}])
        for row in self.evidence:
            ident, selector, signal = row["id"], row["selector"], row["signal"]
            with self.subTest(ident=ident, selector=selector, signal=signal):
                if selector == "hosts":
                    self.assertIn(signal, self.entries[ident]["hosts"])
                elif selector == "env":
                    self.assertIn(signal, rules[ident]["dotenv"])
                else:
                    self.assertIn((ident, signal), found[selector, signal])  # in its manifest, at its line

    @pytest.mark.usefixtures("real_stack")
    def test_related_packages_do_not_identify_specific_services(self):
        cases = (
            ("firebase.messaging", "maven", "com.google.firebase:firebase-bom"),
            ("firebase.messaging", "maven", "org.example:firebase-messaging"),
            ("firebase.analytics", "maven", "com.google.firebase:firebase-messaging"),
            ("azure.keyvault", "nuget", "Azure.Identity"),
            ("google.oauth", "npm", "openid-client"),
            ("flagd", "go", "github.com/open-feature/go-sdk"),
            ("minio", "go", "github.com/minio/md5-simd"),
            ("openldap", "pypi", "python-ldap"),
            ("gotenberg", "docker", "acme/gotenberg"),
            ("apple.signin", "npm", "apple-signin-auth-mock"),
        )
        found = declared(self.work(), [case[1:] for case in cases])
        for ident, ecosystem, name in cases:
            with self.subTest(ident=ident, package=name):
                self.assertNotIn(ident, {i for i, _ in found[ecosystem, name]})

    @pytest.mark.usefixtures("real_stack")
    def test_azure_storage_clients_identify_the_supported_service(self):
        choices = (
            ("rubygems", "azure-blob", "azure.blobstorage"),
            ("npm", "@azure/storage-blob", "azure.blobstorage"),
            ("pypi", "azure-storage-blob", "azure.blobstorage"),
            ("rubygems", "azure-storage-common", "azure.storage"),
            ("npm", "@azure/storage-queue", "azure.storage"),
            ("npm", "@azure/storage-file-share", "azure.storage"),
        )
        found = declared(self.work(), [choice[:2] for choice in choices])
        for ecosystem, name, ident in choices:
            with self.subTest(ecosystem=ecosystem, package=name):
                self.assertEqual({i for i, _ in found[ecosystem, name]} & {"azure.storage", "azure.blobstorage"}, {ident})
                self.assertIn((ident, name), found[ecosystem, name])
