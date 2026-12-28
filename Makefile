VERSION ?= 1.0.0
PY      := uv run -q --with fonttools python
ZIP     := dist/MonomashXR-$(VERSION).zip

.PHONY: fonts release clean

sources:
	python3 fetch_sources.py sources

fonts: sources
	$(PY) build_xr.py --version $(VERSION)

# Flat zip: the ten fonts plus their licences, as the Homebrew cask expects.
release: fonts
	rm -f $(ZIP)
	zip -j -X $(ZIP) dist/MonomashXR/*.otf OFL.txt LICENSE-NerdFonts.md
	shasum -a 256 $(ZIP)

clean:
	rm -rf dist sources
