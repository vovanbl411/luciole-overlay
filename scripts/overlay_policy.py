"""Policy helpers for the two-version Luciole overlay."""

from __future__ import annotations

import re
from datetime import datetime
from dataclasses import dataclass
from pathlib import Path


Version = tuple[int, int, int]
EBUILD_PATTERN = re.compile(r"^luciole-((?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*))(?:_pre([0-9]{14}))?\.ebuild$")
VERSION_BLOCK_PATTERN = re.compile(
    r"(?P<start><!-- luciole-versions:start -->)"
    r".*?"
    r"(?P<end><!-- luciole-versions:end -->)",
    re.DOTALL,
)
README_VERSION_PATTERN = re.compile(r"`gui-apps/luciole-([0-9.]+(?:_pre[0-9]{14})?)`")
README_PATHS = ("README.md", "README.en.md")
README_TABLE_LABELS = {
    "README.md": (
        "Пакет",
        "Назначение",
        "Текущий стабильный релиз",
        "Предыдущая версия для отката",
    ),
    "README.en.md": (
        "Package",
        "Purpose",
        "Current stable release",
        "Previous release for rollback",
    ),
}


class OverlayPolicyError(RuntimeError):
    """Raised when the overlay does not satisfy its release policy."""


@dataclass(frozen=True, order=True)
class StableEbuild:
    """A stable ebuild and its parsed version."""

    version: Version
    path: Path
    sha: str


@dataclass(frozen=True)
class OverlayState:
    """The stable ebuild pair required on the main branch."""

    fallback: StableEbuild
    current: StableEbuild


def parse_version(value: str) -> Version:
    """Parse a strict X.Y.Z version string."""
    match = re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", value)
    if match is None:
        raise OverlayPolicyError(f"Not a stable Luciole version: {value}.")
    return tuple(map(int, match.groups()))


def version_text(version: Version) -> str:
    """Return a Version tuple in ebuild filename form."""
    if len(version) == 5:
        return ".".join(map(str, version[:3])) + "_pre" + str(version[4]).zfill(14)
    return ".".join(map(str, version))


def stable_ebuilds(repository_root: Path) -> list[StableEbuild]:
    """Return only ebuilds whose names use the strict stable version format."""
    package_dir = repository_root / "gui-apps" / "luciole"
    if package_dir.is_symlink() or package_dir.parent.is_symlink() or not package_dir.is_dir():
        raise OverlayPolicyError("Invalid package directory.")
    ebuilds = []
    for path in package_dir.glob("*.ebuild"):
        match = EBUILD_PATTERN.fullmatch(path.name)
        if match is None or path.is_symlink() or not path.is_file():
            raise OverlayPolicyError(f"Unexpected ebuild: {path.name}.")
        version, stamp = match.groups()
        values = parse_version(version)
        if stamp:
            try:
                datetime.strptime(stamp, "%Y%m%d%H%M%S")
            except ValueError as error:
                raise OverlayPolicyError(f"Invalid snapshot: {path.name}.") from error
            values = (*values, -1, int(stamp))
        data = path.read_bytes()
        pins = re.findall(rb'^MY_COMMIT="([0-9a-f]{40})"$', data, re.MULTILINE)
        assignments = sum(len(re.findall(rb"(?<![\w{$])MY_COMMIT(?:\[[^\]]*\])?[ \t]*\+?=", line))
                          for line in data.splitlines() if not line.lstrip().startswith(b"#"))
        if len(pins) != 1 or assignments != 1 or b"\0" in data:
            raise OverlayPolicyError(f"Invalid source pin: {path.name}.")
        ebuilds.append(StableEbuild(values, path, pins[0].decode()))
    if len({item.sha for item in ebuilds}) != len(ebuilds):
        raise OverlayPolicyError("Duplicate source pins.")
    return sorted(ebuilds, key=lambda item: (*item.version[:3], len(item.version) == 3, item.version[4:] ))


def overlay_state(repository_root: Path) -> OverlayState:
    """Validate the two-version policy and return fallback/current ebuilds."""
    ebuilds = stable_ebuilds(repository_root)
    if len(ebuilds) != 2:
        raise OverlayPolicyError(
            "Expected exactly two stable Luciole ebuilds, "
            f"found {len(ebuilds)}."
        )
    # stable_ebuilds() сортирует семантические версии, поэтому этот порядок
    # задаёт политику двух версий и не зависит от порядка обхода файловой системы.
    if len(ebuilds[-1].version) != 3:
        raise OverlayPolicyError("Current ebuild must be stable.")
    return OverlayState(fallback=ebuilds[0], current=ebuilds[1])


def rendered_version_block(state: OverlayState, readme_name: str) -> str:
    """Render the version table for a supported localized README."""
    labels = README_TABLE_LABELS.get(readme_name)
    if labels is None:
        raise OverlayPolicyError(f"Unsupported localized README: {readme_name}.")
    return "\n".join(
        (
            "<!-- luciole-versions:start -->",
            f"| {labels[0]} | {labels[1]} |",
            "| --- | --- |",
            "| "
            f"`gui-apps/luciole-{version_text(state.current.version)}` "
            f"| {labels[2]} |",
            "| "
            f"`gui-apps/luciole-{version_text(state.fallback.version)}` "
            f"| {labels[3]} |",
            "<!-- luciole-versions:end -->",
        )
    )


def readme_matches_state(readme_path: Path, state: OverlayState) -> bool:
    """Check that the dedicated README version table matches the ebuild pair."""
    match = VERSION_BLOCK_PATTERN.search(readme_path.read_text(encoding="utf-8"))
    if match is None:
        return False
    documented = README_VERSION_PATTERN.findall(match.group())
    return documented == [
        version_text(state.current.version),
        version_text(state.fallback.version),
    ]


def validate_overlay(repository_root: Path) -> OverlayState:
    """Validate the ebuild policy and localized README version tables."""
    state = overlay_state(repository_root)
    for readme_name in README_PATHS:
        readme_path = repository_root / readme_name
        if not readme_matches_state(readme_path, state):
            raise OverlayPolicyError(
                f"{readme_name} does not match the current/fallback Luciole ebuilds."
            )
    return state


def update_readme_versions(readme_path: Path, state: OverlayState) -> None:
    """Replace the dedicated README version table with the supplied state."""
    text = readme_path.read_text(encoding="utf-8")
    replacement, count = VERSION_BLOCK_PATTERN.subn(
        rendered_version_block(state, readme_path.name), text
    )
    if count != 1:
        raise OverlayPolicyError(
            "README.md must contain exactly one Luciole version table."
        )
    readme_path.write_text(replacement, encoding="utf-8")
