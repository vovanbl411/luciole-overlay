# CI, security and recovery

[Русский](CI_AND_SECURITY.md) · [Automation](AUTOMATION.en.md)

## Checks and permissions

CI runs `Python unit tests` for pushes and pull requests to `main`. Discover and
Prepare have read permissions; Publish has `actions: read`, `contents: write`
and `pull-requests: write`. Checkout does not persist credentials. The
built-in `GITHUB_TOKEN` supplies the workflow credentials. Publish is limited
to the trusted repository, `main`, the release workflow refs and successful
Prepare; dry-run cannot publish. Before downloading, `Require exact artifact
ID` requires the artifact ID, digest and Prepare attempt.

The artifact and original successful Prepare job are tied to the base SHA,
run and attempt. Publish validates the artifact digest, applies the patch as
data, and verifies its allowed paths, file modes and resulting Git tree. It
rechecks the remote base and conflicting open PRs and never overwrites an
existing branch. An exact branch can be reused after its parent and tree are
verified. The source archive, Manifest, pkgcheck and Portage resolver checks do
not establish that Luciole builds or works in a session.

## Troubleshooting and recovery

Inspect the failed job and its last completed step before retrying. If Prepare
failed, no candidate should be published; correct the cause and run it again
on the current base. If Publish failed after a possible write, inspect the
remote branch, its parent and tree, and any open PR. Do not delete or overwrite
unknown state. Retry only after confirming the state; the workflow can reuse an
identical verified branch and create the missing Draft PR. A different branch,
conflicting PR or changed `main` requires owner review and a fresh candidate.

## Owner acceptance

The owner reviews upstream changes, the Draft PR base, exact head and diff,
source identities and validation results. Require successful `Python unit
tests` on that head, review the dependency plan and perform the necessary
build and session checks before merging. Missing or skipped required checks are
not successful checks. The owner merges manually.

## Expected GitHub settings

Protect `main` from deletion, uncontrolled push and force-push. Require the
`Python unit tests` check for the exact PR head, including PRs created using
`GITHUB_TOKEN`; verify that the configured event and permissions actually
produce that check. Limit bypass permissions so they do not defeat owner review.
These are expected settings, not a claim about the current GitHub configuration.
