# Maintainer: Daniel Shamsudin <danielshamsudin8@gmail.com>
pkgname=pacmap
pkgver=0.1.0
pkgrel=1
pkgdesc="Interactive graph of your explicitly-installed pacman/AUR packages, with dormant-package detection. Includes a native GTK4/Wayland viewer."
arch=('any')
url="https://github.com/danielshamsudin/pacmap"
license=('MIT')
depends=('python' 'pacman' 'gtk4' 'python-gobject' 'python-cairo')
optdepends=('xdg-utils: auto-open the HTML graph in your default browser')
source=("pacmap" "pacmap-gui" "pacmap_core.py" "graph_template.html" "LICENSE")
sha256sums=('d4874210a20327a0c76bafbf6d77008355749d53954200dffad47ff6e1027bd1'
            '64ee5ebb44fb4a09beb1d7e0a54c04a96a2219988839ceed0414be79a287537d'
            'b84e2d65dbdd0f253d173e8ac9aa65a6204d2ddf526134064acc61e77c40f084'
            '956fbaaae0b7774a540aa8a7cb9c5811a4b24057061097d8fd391395da427f6d'
            'a2c97acb0a67a217968397cc4772c336dbe1a740332c998f9f0fa2ffa5b2bdad')

package() {
    install -Dm755 "$srcdir/pacmap" "$pkgdir/usr/bin/pacmap"
    install -Dm755 "$srcdir/pacmap-gui" "$pkgdir/usr/bin/pacmap-gui"
    install -Dm644 "$srcdir/pacmap_core.py" "$pkgdir/usr/share/pacmap/pacmap_core.py"
    install -Dm644 "$srcdir/graph_template.html" "$pkgdir/usr/share/pacmap/graph_template.html"
    install -Dm644 "$srcdir/LICENSE" "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
