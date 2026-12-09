# Repository guidelines

`origin/main` is the accepted package state. Read the ebuilds and Manifest for
versions and source pins. The overlay follows [Gentoo Overlay Standard v0.5](https://github.com/vovanbl411/gentoo-overlay-standard/blob/5a471980b05a351bf57b7b60e6ebf0b2a8aa46c8/STANDARD.md).

Keep the current stable `gui-apps/luciole` release and the previous version.
The previous version may be a snapshot until ordinary rotation. A release
update retains the old current ebuild, removes the old fallback, pins the new
commit, regenerates the Manifest and updates both README version tables.
Do not change dependencies, USE flags, metadata, automation or policy without
owner authorization. Do not change Git or GPG configuration or bypass signing
or hooks. Ask the owner before privileged operations, package installation,
builds, Docker or remote writes. The owner merges automated PRs.

For automation changes run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest
discover -s tests -v`. For documentation changes review the diff and run
`git diff --check`. For package updates follow the validation and owner
acceptance steps in [automation](docs/AUTOMATION.en.md) and
[CI and security](docs/CI_AND_SECURITY.en.md). Record the tested revision,
results and skipped checks.
