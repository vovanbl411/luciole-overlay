# Release automation

[Русский](AUTOMATION.md) · [CI and security](CI_AND_SECURITY.en.md)

## Workflows

CI tests the automation and checks the current and fallback ebuilds in the checkout against both README tables. The fallback may be a snapshot.

`release-watcher.yml` runs at 06:43 UTC daily or by manual dispatch. Discover
uses `gh api` with read permissions. It checks the latest published stable
release and its tag, compares the release version and SHA with the ebuilds,
and checks open PRs. An open Luciole automation PR, including a legacy branch,
or a matching title suppresses another update. Errors and
inconclusive responses stop the run. `release-update.yml` can also be dispatched
with a release tag. Dry-run reports the plan and does not publish. It does not
download archives or run Manifest, pkgcheck or Portage checks.

## Preparation

Prepare checks the exact `GITHUB_SHA` and creates a clean isolated clone of that
commit. It rechecks the release and tag, upstream `VERSION`, forward history,
and packaging and license changes. It copies the current ebuild, replaces
`MY_COMMIT`, removes the old fallback and updates both README tables. The
current version becomes the fallback. The SHA-based archives of the new and
retained sources are downloaded and checked for their Git commit IDs. The
retained archive must match the accepted Manifest.

On Ubuntu 26.04, a venv supplies pkgcore 0.12.51, pkgdev 0.2.19 and pkgcheck
0.10.49. `pkgdev manifest` regenerates the Manifest; pkgcheck scans the
candidate. The pinned Gentoo Portage and stage3 images run Portage `vercmp`
and `emerge -pv --with-bdeps=y --autounmask=n` for the candidate with `-test`
and the Luciole resolver overrides. The container has no GitHub credentials.
Generated `metadata/md5-cache` is excluded from the patch. These checks do not
build or run Luciole.

## Handoff and publication

Prepare uploads `candidate.patch` and `release.json` only after validation.
Publish checks the successful run and attempt, exact artifact ID and digest,
base commit, candidate tree, allowed paths and file modes. It checks the tag
again and verifies the remote base and open PRs before writing. It creates a
new branch and Draft PR, or reuses a branch only when its base and tree match
the checked candidate. Conflicts stop publication. See
[recovery](CI_AND_SECURITY.en.md#troubleshooting-and-recovery).

## Differences from the reference

The shared workflows and handoff are adapted from [Noctalia](https://github.com/vovanbl411/noctalia-overlay/tree/f70ee0614902ae309454f21aa82da08701e1a3fc).
Luciole pins the SHA in its ebuild and distfile name, permits a snapshot as the
previous version, and also checks forward history and license files. Checking
both archives and the retained Manifest, as well as the Portage resolver, is
based on [Umbriel](https://github.com/vovanbl411/umbriel-overlay/tree/44b7c905abbea29d36c4dee66b55fa5ae54235f8).
There is no separate paired state: versions and SHAs come from ebuilds.

## Local checks

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
git diff --check
```

Unit tests use temporary repositories and mocked GitHub responses; they do not
prove a live release cycle or a successful package build.
