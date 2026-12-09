#!/usr/bin/env python3
"""Portage resolver checks inside the pinned Gentoo stage3."""
from pathlib import Path
import subprocess
import sys

RESOLVER_KEYWORDS = ("=dev-libs/wayland-protocols-1.49 ~amd64",)
RESOLVER_USE = (
    "=x11-libs/gdk-pixbuf-2.44.7 jpeg",
    "=x11-libs/cairo-1.18.4-r1 X",
    "=media-libs/libglvnd-1.7.0 X",
    "=media-libs/freetype-2.14.3 harfbuzz",
    "=app-crypt/gcr-3.41.2-r2 gtk",
    "=media-libs/mesa-26.1.8 wayland",
)

class ValidationError(RuntimeError):
    pass


def candidate_keywords(atom: str, arch: str, accepted: set[str]) -> str:
    if arch != "amd64":
        raise ValidationError(f"Stage3 ARCH={arch!r} is incompatible with Luciole KEYWORDS=~amd64.")
    if "~amd64" in accepted or "~*" in accepted or "**" in accepted:
        return ""
    return f"{atom} ~amd64\n"
def write_config(directory: str, lines: str) -> None:
    path = Path("/etc/portage") / directory / "luciole-validation"
    path.parent.mkdir(exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(lines)
    print(f"{path} includes {lines.rstrip()}", flush=True)



def main() -> int:
    import portage
    from portage.versions import vercmp
    candidate, previous = sys.argv[1:]
    result = vercmp(candidate, previous)
    if result is None or result <= 0:
        raise ValidationError(f"Portage rejected version ordering: {previous} -> {candidate}.")
    atom = f"=gui-apps/luciole-{candidate}::luciole-overlay"
    keywords = candidate_keywords(atom, portage.settings["ARCH"], set(portage.settings["ACCEPT_KEYWORDS"].split()))
    write_config("package.accept_keywords", keywords + "\n".join(RESOLVER_KEYWORDS) + "\n")
    write_config("package.use", "\n".join((f"{atom} -test", *RESOLVER_USE)) + "\n")
    subprocess.run(["emerge", "-pv", "--with-bdeps=y", "--autounmask=n", atom], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
