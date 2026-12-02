# File Purpose: Read-only Ambient Time fixture detection for device adapters.
# Primary Functions/Classes: AmbientTimeFixtureTests.
# Inputs/Outputs: Uses AMBIENT_TIME_FIXTURE when configured; skips otherwise.

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from platforms.adapters.registry import get_adapter
from platforms.fixtures.ambient_time import (
    TEST_PACK_FACE_IDS,
    ambient_root,
    load_listed_platforms,
    manifest_face_ids,
    www_manifest_path,
)


class AmbientTimeRootTests(unittest.TestCase):
    def test_requires_explicit_configuration(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaisesRegex(ValueError, "AMBIENT_TIME_FIXTURE"):
                ambient_root()

    def test_reads_environment_fixture(self) -> None:
        with TemporaryDirectory() as temp:
            project = Path(temp)
            with patch.dict("os.environ", {"AMBIENT_TIME_FIXTURE": str(project)}):
                self.assertEqual(ambient_root(), project.resolve())

    def test_explicit_path_takes_precedence(self) -> None:
        with TemporaryDirectory() as temp:
            project = Path(temp)
            with patch.dict("os.environ", {"AMBIENT_TIME_FIXTURE": "unused-fixture"}):
                self.assertEqual(ambient_root(project), project.resolve())


class AmbientTimeFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        try:
            cls.project = ambient_root()
        except ValueError as error:
            raise unittest.SkipTest(str(error)) from error
        if not cls.project.is_dir():
            raise unittest.SkipTest("Ambient Time fixture not present")

    def test_detects_pebble_golden_hour(self) -> None:
        detection = get_adapter("pebble").detect(self.project)
        self.assertTrue(detection.matched)
        self.assertIn("Golden Hour", " ".join(detection.reasons))

    def test_detects_android_family_markers(self) -> None:
        self.assertTrue(get_adapter("android").detect(self.project).matched)
        self.assertGreaterEqual(get_adapter("fire-tv").detect(self.project).confidence, 0.2)

    def test_detects_webos_and_tizen_and_web_kiosk(self) -> None:
        self.assertTrue(get_adapter("webos").detect(self.project).matched)
        self.assertTrue(get_adapter("tizen").detect(self.project).matched)
        self.assertTrue(get_adapter("web-kiosk").detect(self.project).matched)

    def test_vega_stays_explicit_only(self) -> None:
        detection = get_adapter("vega").detect(self.project)
        self.assertFalse(detection.matched)

    def test_platforms_yml_lists_expected_targets(self) -> None:
        listed = set(load_listed_platforms(self.project))
        self.assertTrue(
            {
                "web-kiosk",
                "android",
                "fire-tv",
                "webos",
                "tizen",
                "pebble",
            }.issubset(listed)
        )
        self.assertNotIn("vega", listed)

    def test_full_www_contains_test_pack_faces(self) -> None:
        manifest = www_manifest_path(self.project, test_pack=False)
        if not manifest.is_file():
            self.skipTest("appstores/dist/www/manifest.json not built yet")
        ids = manifest_face_ids(manifest)
        missing = [face_id for face_id in TEST_PACK_FACE_IDS if face_id not in ids]
        self.assertEqual(missing, [], f"test pack faces missing from full www: {missing}")
