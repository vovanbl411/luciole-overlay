# Luciole overlay

[Русский](README.md)

This overlay packages Luciole, a native Wayland file manager, as
`gui-apps/luciole` for `~amd64`.


<!-- luciole-versions:start -->
| Package | Purpose |
| --- | --- |
| `gui-apps/luciole-1.1.0` | Current stable release |
| `gui-apps/luciole-1.0.0_pre20261207160647` | Previous release for rollback |
<!-- luciole-versions:end -->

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

## Sources and updates

The overlay keeps the current stable release and the previous version for
rollback. The ebuild pins the full commit SHA in `MY_COMMIT` and the archive
URL. On ordinary rotation the former current version becomes the fallback;
the old snapshot is removed only during rotation. The tag, `VERSION`, history,
and changes to packaging and license files are checked.

[Automation](docs/AUTOMATION.en.md) · [CI and security](docs/CI_AND_SECURITY.en.md)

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
