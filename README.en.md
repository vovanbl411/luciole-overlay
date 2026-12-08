# Luciole overlay

[Русский](README.md)

This overlay packages Luciole, a native Wayland file manager, as
`gui-apps/luciole` for `~amd64`.

## Connect and install

On Gentoo amd64, enable the `gentoo` repository as the overlay's master and
use Git for synchronization. With administrator privileges, add this stanza
to `/etc/portage/repos.conf/luciole-overlay.conf`
if `repos.conf` is a directory, or to `/etc/portage/repos.conf` if it is a file.

```ini
[luciole-overlay]
location = /var/db/repos/luciole-overlay
sync-type = git
sync-uri = https://github.com/vovanbl411/luciole-overlay.git
auto-sync = yes
```

Run `emaint sync -r luciole-overlay` with administrator privileges to fetch
the overlay into `/var/db/repos/luciole-overlay`. The `auto-sync` setting also
includes it in regular Portage repository synchronization.

On an `amd64` profile, allow the package's `~amd64` keyword. Add this entry to
`/etc/portage/package.accept_keywords/luciole` if `package.accept_keywords` is
a directory, or to `/etc/portage/package.accept_keywords` if it is a file.

```text
gui-apps/luciole::luciole-overlay ~amd64
```

Review the dependency plan first. If Portage reports missing keywords or
USE settings, review the affected dependencies and add only the required
entries for your profile. The ebuild requires `dev-libs/wayland-protocols`
1.49 or newer. See the [build and session requirements](#build-and-session-requirements).

```sh
emerge --pretend --verbose gui-apps/luciole::luciole-overlay
```

When the plan resolves, run the installation with administrator privileges.
Portage shows the plan again before asking for confirmation.

```sh
emerge --ask --verbose gui-apps/luciole::luciole-overlay
```

## Configure Luciole

The `bat` and `bubblewrap` USE flags are enabled by default. To drop the
dependencies for both features, add this entry to `/etc/portage/package.use/luciole`
if `package.use` is a directory, or to `/etc/portage/package.use` if it is a
file. Omit a flag from the entry if you want to keep its feature enabled.
Rerun the install command after changing the flags. The `test` flag enables
the upstream Meson suite.
[Optional features](#optional-features)

```text
gui-apps/luciole::luciole-overlay -bat -bubblewrap
```

To use Luciole for application Open and Save dialogs, install
`sys-apps/xdg-desktop-portal` and set `org.freedesktop.impl.portal.FileChooser=luciole`
in the `[preferred]` section of your session's user portal configuration.
Keep its other entries, then log out and back in to apply the change.
[Upstream FileChooser setup](https://github.com/noctalia-dev/luciole/blob/cee9d89f85be28be2a7439f300edaccf13da9454/docs/user/file-picker.md)

## Update and roll back

Sync with `emaint sync -r luciole-overlay`, then rerun the dependency preview
and installation commands above. To downgrade, select an exact version still
in the synced overlay and pass that atom to both commands. For example, use
`=gui-apps/luciole-1.0.0_pre20261207160647::luciole-overlay` while the retained
snapshot is available. If you need Portage to keep the older version on later
updates, mask newer versions in `/etc/portage/package.mask` until you are ready
to upgrade.

## Stable release preparation

The overlay tracks published stable Luciole releases through GitHub's
`releases/latest` endpoint, which excludes drafts and prereleases. A canonical
tag `vX.Y.Z` maps to `luciole-X.Y.Z.ebuild`. The tag resolves to a full commit
SHA, which `MY_COMMIT` pins in the ebuild and in the GitHub source archive URL.
The overlay keeps the `~amd64` keyword for stable upstream releases. It uses
release metadata and commit-addressed archives from the upstream GitHub
repository. The validator checks archive sizes and hashes against the thin
Manifest.
Stop if the source, downloaded files, or Manifest disagree. See the
[validation](#validate-a-staged-release) and [publication recovery](#publication-recovery)
procedures.

The overlay keeps the two most recent accepted ebuilds once two are available.
A candidate retains the newest accepted ebuild byte-for-byte and drops the
oldest if two are present. Existing `X.Y.Z_preYYYYMMDDHHMMSS` snapshot ebuilds
remain valid during the transition and rotate out in Portage version order.

Run from the overlay root with Python 3.10 or later and access to the public
GitHub API.

```sh
python3 scripts/prepare_luciole.py --dry-run
python3 scripts/prepare_luciole.py --stage-dir /tmp
```

The dry run prints the release version, SHA, rotation, and changes to
upstream packaging files without creating files. The script checks `VERSION`
at the resolved SHA against the release tag. An already accepted release at
the same SHA exits successfully without staging. A new release must have a
newer version and descend from the current source commit.

Preparation stops if release metadata is invalid, an accepted tag points to
a different SHA, history diverges, or the version regresses. Check the
upstream release and accepted pins before retrying. A release that shares a SHA with an accepted snapshot
requires an owner decision because the ebuilds would reference the same
distfile.

Preparation creates a new directory under the specified staging parent
outside the checkout. It copies the package files and adds a candidate
ebuild with only the `MY_COMMIT` value changed. Changes to upstream packaging
files are listed for owner review and recorded in `candidate.json`. The
staging directory starts with the accepted Manifest and an `INCOMPLETE.txt`
marker.

## Validate a staged release

Validation needs Docker with Linux amd64 support, Git, and network access
for the pinned images, distfiles, and validation tools. It uses this Gentoo
repository and stage3 pair.

```sh
docker pull --platform linux/amd64 gentoo/portage@sha256:ce69e5b771bfe9404731e846b835346c34f2c82817ac3626f13af198689a1961
docker pull --platform linux/amd64 gentoo/stage3@sha256:d8536e52677e3efe4caf048ca588bc685bc2d24d7fdfc882de1cdc6d38c81d96
python3 scripts/prepare_luciole.py --stage-dir /tmp
stage=/tmp/luciole-candidate-REPLACE_ME
python3 -B scripts/validate_luciole.py validate "$stage"
python3 -B scripts/validate_luciole.py verify "$stage/handoff"
```

Set `stage` to the directory printed by preparation. The validator prints the
exact Docker invocation. It mounts the pinned Gentoo tree and a copy of the
staged package read-only, then configures an overlay inside the disposable
container with repository synchronization disabled. Docker and Portage
configuration for the candidate is temporary.

The validator checks the ebuild inventory and SHA pins against the accepted
Git base, runs Portage's `vercmp`, fetches the retained archive and checks its
accepted size and hashes, then runs `ebuild <candidate-ebuild> manifest`.
The resulting thin Manifest must contain exactly the two staged archive
aliases, with the retained record intact. The validator verifies both
archives and runs `pkgcheck scan gui-apps/luciole --exit` and
`emerge -pv --with-bdeps=y --autounmask=n` for the exact candidate atom.
It reads the stage3 keyword policy, adds an exact candidate entry if
`~amd64` is needed, and resolves with the candidate's `test` flag disabled.

When the checks pass, `handoff/` contains `handoff.json` and the generated
Manifest and two ebuilds under `overlay/gui-apps/luciole/`. The JSON records
the base commit, upstream pins and comparison, validation gates, file
checksums, and the expected additions, modifications, and deletions. The
validator verifies these files against the base before removing the
incomplete marker. If a check fails, use the validation output to diagnose
the error and prepare a fresh stage before retrying.

Preparation stages package files. Validation checks metadata, distfile
integrity, and whether Portage can resolve dependencies. Compilation,
upstream test execution, and runtime checks in a Wayland session are
separate steps.

### Recorded dependency previews

The pinned profile reported `ARCH=amd64` and `ACCEPT_KEYWORDS=amd64`.
It needed `~amd64` for `wayland-protocols-1.49`, the version required by
Luciole. The validator used exact-version USE entries for
`gdk-pixbuf[jpeg]` for Luciole, `cairo[X]` and `libglvnd[X]` for GTK,
`freetype[harfbuzz]` for Pango, `gcr:0[gtk]` through GVfs, and
`mesa[wayland]` for the EGL/OpenGL ES dependency. These entries applied
only inside the container.

The separate Wayland dependency preview with `test` enabled used the same
`emerge -pv --with-bdeps=y --autounmask=n` command. In the disposable
container, it used `test` in place of `-test` for the exact Luciole atom
and added `=media-libs/libheif-1.21.2 gdk-pixbuf` and
`=media-video/ffmpeg-8.1.2 libaom webp x264` to `package.use`.
The handoff records the mandatory preview with `test` disabled.

## Release updates on GitHub

The **Prepare Luciole release** workflow is scheduled for 06:43 UTC daily.
To run it manually, select `main` in the Actions tab. Enable `dry_run` to
report open-PR status, the current and proposed versions and SHAs, rotation,
and upstream packaging changes without staging a candidate. Push and pull
request CI runs the offline Python tests. To run the same tests locally, use
Python 3.10 or later from the overlay root.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

The prepare job has read access to contents and pull requests. An open PR
from this repository to `main` pauses candidate preparation if it uses
`automation/luciole-release-<12 SHA characters>` or the legacy
`automation/luciole-<12 SHA characters>` branch name. The publish job checks
for both before opening a draft PR. It has write access to contents and pull
requests. It downloads the verified handoff by artifact ID from the same run
and checks the base commit, checksums, and exact package diff. The successful
prepare job supplies the Gentoo validation evidence. The checksum check verifies the transferred files.

Before merging, the owner checks the target branch, exact candidate commit,
upstream packaging changes, final ebuild and Manifest diff, and required check
results for that candidate. The owner completes any build or runtime checks
needed for acceptance, marks the Draft PR ready, and merges it manually.

Keep `main` as the default branch for the schedule. In **Settings → Actions
→ General**, enable **Allow GitHub Actions to create
and approve pull requests** and allow the pinned `actions/checkout`,
`actions/upload-artifact`, and `actions/download-artifact` revisions if
the repository uses an action allowlist. Repository rules must allow the
workflow to create `automation/luciole-*` branches. [GitHub Actions repository settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)

### Publication recovery

After a failure, check the last completed step in the workflow log and whether
the automation branch or a PR already exists. If the branch was pushed but PR
creation failed, rerun the workflow. It can reuse the branch when its only
parent is the same base and its complete tree matches. An advanced base
requires a fresh handoff. A conflicting branch stops the run and needs owner
review.

## Build and session requirements

Luciole needs a C++23 compiler and standard library with `std::print`,
`std::expected` and `std::move_only_function`. Upstream verified GCC/libstdc++
16.2. The minimum supported compiler version still needs build testing.

The desktop session needs an EGL/OpenGL ES driver for Wayland and a working
session D-Bus. The package requires GVfs for Trash. The optional FileChooser
integration needs `sys-apps/xdg-desktop-portal` and a session that selects the
`luciole` backend.

Gentoo builds GdkPixbuf with its native loaders and disables Glycin. The
`test` USE flag enables the upstream Meson suite. Upstream documents a
test in that suite that needs Glycin to read PNG-compressed ICO files.

## Optional features

| Feature | Gentoo dependency or setting |
| --- | --- |
| SFTP, SMB, WebDAV | Enable `sftp`, `samba` or `http` on `gnome-base/gvfs` for the corresponding protocol. For secure WebDAV use `net-libs/glib-networking[ssl]`. |
| DNS-SD discovery | `gnome-base/gvfs[zeroconf]` and a running Avahi service |
| Device mounting and LUKS unlocking | `gnome-base/gvfs[udisks]` and a working UDisks2 service |
| Media previews and metadata | `media-video/ffmpeg` and, for video filmstrips, `media-video/ffmpegthumbnailer[png]` |
| Sandboxed execution of installed XDG thumbnailers | The `bubblewrap` USE flag (enabled by default) pulls in `sys-apps/bubblewrap`; working namespace isolation is required. Disabling the flag does not prevent Luciole from using an already installed `bwrap`. |
| Syntax highlighting in text previews | The `bat` USE flag (enabled by default) pulls in `sys-apps/bat`. Disabling the flag does not prevent Luciole from using an already installed `bat`. |
| PDF previews and metadata | `app-text/poppler[utils]` |
| Encrypted 7z archives | `app-arch/7zip` |
| WebP, AVIF/HEIF and JPEG XL images | `gui-libs/gdk-pixbuf-loader-webp`, `media-libs/libheif[gdk-pixbuf]` and `media-libs/libjxl[gdk-pixbuf]`, respectively |

[Upstream packaging notes on main](https://github.com/noctalia-dev/luciole/blob/main/PACKAGING.md)
