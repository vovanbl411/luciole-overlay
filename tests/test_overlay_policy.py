from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS_DIRECTORY = str(Path(__file__).parents[1] / "scripts")
if SCRIPTS_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPTS_DIRECTORY)

from overlay_policy import OverlayPolicyError, overlay_state, stable_ebuilds, validate_overlay


def create_overlay(root: Path, versions: tuple[str, ...], *, readme_versions: tuple[str, str]) -> None:
    package_dir = root / "gui-apps" / "luciole"
    package_dir.mkdir(parents=True)
    for index, version in enumerate(versions):
        (package_dir / f"luciole-{version}.ebuild").write_text(f'MY_COMMIT="{index + 1:040x}"\n')
    current, fallback = readme_versions
    readme = "\n".join(
        (
            "<!-- luciole-versions:start -->",
            f"| `gui-apps/luciole-{current}` | Current |",
            f"| `gui-apps/luciole-{fallback}` | Fallback |",
            "<!-- luciole-versions:end -->",
        )
    )
    for readme_name in ("README.md", "README.en.md"):
        (root / readme_name).write_text(readme, encoding="utf-8")


class OverlayPolicyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)

    def tearDown(self) -> None:
        self.directory.cleanup()

    def test_checked_in_overlay_policy(self) -> None:
        root = Path(__file__).resolve().parents[1]
        state = validate_overlay(root)
        self.assertEqual(set(state.current.path.parent.glob("*.ebuild")),
                         {state.current.path, state.fallback.path})

    def test_policy_accepts_exactly_two_stable_ebuilds(self) -> None:
        create_overlay(self.root, ("5.0.1", "5.1.0"), readme_versions=("5.1.0", "5.0.1"))

        state = validate_overlay(self.root)

        self.assertEqual(state.current.version, (5, 1, 0))
        self.assertEqual(state.fallback.version, (5, 0, 1))

    def test_policy_rejects_one_stable_ebuild(self) -> None:
        create_overlay(self.root, ("5.1.0",), readme_versions=("5.1.0", "5.0.1"))

        with self.assertRaises(OverlayPolicyError):
            validate_overlay(self.root)

    def test_policy_rejects_three_stable_ebuilds(self) -> None:
        create_overlay(
            self.root,
            ("5.0.1", "5.1.0", "5.2.0"),
            readme_versions=("5.2.0", "5.1.0"),
        )

        with self.assertRaises(OverlayPolicyError):
            validate_overlay(self.root)

    def test_policy_rejects_live_and_prerelease_names(self) -> None:
        create_overlay(
            self.root,
            ("5.0.1", "5.1.0", "9999", "5.2.0_alpha1", "5.2.0_beta1", "5.2.0_rc1"),
            readme_versions=("5.1.0", "5.0.1"),
        )

        with self.assertRaises(OverlayPolicyError):
            stable_ebuilds(self.root)

    def test_snapshot_fallback_and_stable_fallback_both_work(self) -> None:
        for fallback in ("1.2.0_pre20261207160647", "1.3.0"):
            with self.subTest(fallback=fallback), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                create_overlay(root, (fallback, "1.4.0"), readme_versions=("1.4.0", fallback))
                state = validate_overlay(root)
                self.assertEqual(state.fallback.path.name, f"luciole-{fallback}.ebuild")

    def test_duplicate_and_invalid_sha_are_rejected(self) -> None:
        create_overlay(self.root, ("1.0.0", "1.1.0"), readme_versions=("1.1.0", "1.0.0"))
        first = self.root / "gui-apps/luciole/luciole-1.0.0.ebuild"
        second = self.root / "gui-apps/luciole/luciole-1.1.0.ebuild"
        second.write_bytes(first.read_bytes())
        with self.assertRaises(OverlayPolicyError):
            validate_overlay(self.root)
        second.write_text('MY_COMMIT="bad"\n')
        with self.assertRaises(OverlayPolicyError):
            validate_overlay(self.root)

    def test_policy_rejects_readme_that_contradicts_ebuilds(self) -> None:
        create_overlay(self.root, ("5.0.1", "5.1.0"), readme_versions=("5.2.0", "5.1.0"))

        with self.assertRaises(OverlayPolicyError):
            validate_overlay(self.root)

    def test_policy_rejects_english_readme_that_contradicts_ebuilds(self) -> None:
        create_overlay(self.root, ("5.0.1", "5.1.0"), readme_versions=("5.1.0", "5.0.1"))
        (self.root / "README.en.md").write_text(
            "<!-- luciole-versions:start -->\n"
            "| `gui-apps/luciole-5.2.0` | Current |\n"
            "| `gui-apps/luciole-5.1.0` | Fallback |\n"
            "<!-- luciole-versions:end -->\n",
            encoding="utf-8",
        )

        with self.assertRaises(OverlayPolicyError):
            validate_overlay(self.root)
