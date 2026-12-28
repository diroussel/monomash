# Monomash

Scripts that remix existing open monospace fonts into new families.

## Monomash XR

A slab-serif upright with a handwriting italic: [Monaspace](https://monaspace.githubnext.com/)
Xenon for the upright styles and Monaspace Radon for the italics, in five
weights (ExtraLight, Light, Regular, Medium, Bold).

The Monaspace families share metrics by design, so nothing is redrawn or
rescaled. Each source file is only renamed and re-flagged so that the OS
groups the two designs into one family. Texture healing (`calt`), ligatures
and stylistic sets work as in Monaspace, and the Nerd Fonts icons are included.

### Install

```sh
brew tap diroussel/fonts
brew trust diroussel/fonts   # recent Homebrew asks you to trust third-party taps
brew install --cask font-monomash-xr
```

Or download the zip from the [releases](../../releases) page and install the
`.otf` files.

### Build

Requires [uv](https://docs.astral.sh/uv/) and Python 3.

```sh
make fonts                 # fetch pinned sources, build into dist/MonomashXR
make release VERSION=1.0.0 # also zip them for a release
```

`fetch_sources.py` downloads the Nerd Fonts build of Monaspace at a pinned
version and checks its SHA-256. To build from fonts you already have
installed, skip it:

```sh
uv run --with fonttools python build_xr.py --src ~/Library/Fonts
```

Options: `--slanted-italic` uses Radon's slanted cut for the italics instead
of upright Radon; `--variant NerdFontMono` uses the single-cell icon variant.

### Releasing

Every push to `main` builds the fonts as a check. Push a tag such as
`v1.0.0` to publish: the workflow builds the fonts, attaches
`MonomashXR-<version>.zip` to a GitHub release and prints the zip's SHA-256
in the release notes. Copy that hash and the version into the cask
(`packaging/font-monomash-xr.rb`) in the tap repository.

## Monomash Serif (experimental)

`build_serif.py` pairs Verily Serif Mono with the italic of another monospace
font, scaled to Verily's cell width and vertical metrics. See the script's
docstring. Not released.

## Licence

The scripts are MIT licensed; see [LICENSE](LICENSE).

The fonts are derived from Monaspace (Copyright GitHub) as patched by
[Nerd Fonts](https://www.nerdfonts.com/), and are distributed under the
SIL Open Font License 1.1; see [OFL.txt](OFL.txt). "Monaspace", "Xenon" and
"Radon" are reserved font names and are not used by the derived fonts. The
bundled icon sets carry their own licences; see
[LICENSE-NerdFonts.md](LICENSE-NerdFonts.md).
