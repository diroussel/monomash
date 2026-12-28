# Goes in a tap repository, e.g. github.com/diroussel/homebrew-fonts, as
# Casks/font-monomash-xr.rb. Replace sha256 with the value in the release notes.
cask "font-monomash-xr" do
  version "1.0.0"
  sha256 "8d33d3379ecc00327c59138804076c5134ac72a82decf4a8ff1cd006def09242"

  url "https://github.com/diroussel/monomash/releases/download/v#{version}/MonomashXR-#{version}.zip"
  name "Monomash XR"
  desc "Monospace family pairing a slab serif upright with a handwriting italic"
  homepage "https://github.com/diroussel/monomash"

  livecheck do
    url :url
    strategy :github_latest
  end

  font "MonomashXR-Bold.otf"
  font "MonomashXR-BoldItalic.otf"
  font "MonomashXR-ExtraLight.otf"
  font "MonomashXR-ExtraLightItalic.otf"
  font "MonomashXR-Italic.otf"
  font "MonomashXR-Light.otf"
  font "MonomashXR-LightItalic.otf"
  font "MonomashXR-Medium.otf"
  font "MonomashXR-MediumItalic.otf"
  font "MonomashXR-Regular.otf"

  zap :not_required
end
