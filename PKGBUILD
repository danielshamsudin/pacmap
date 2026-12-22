# Maintainer: Daniel Shamsudin <danielshamsudin8@gmail.com>
pkgname=pacmap
pkgver=0.2.0
pkgrel=1
pkgdesc="Interactive graph of your explicitly-installed pacman/AUR packages, with dormant-package detection. Includes a native GTK4/Wayland viewer."
arch=('any')
url="https://github.com/danielshamsudin/pacmap"
license=('MIT')
depends=('python' 'pacman' 'gtk4' 'python-gobject' 'python-cairo')
optdepends=('xdg-utils: auto-open the HTML graph in your default browser')
source=("$pkgname-$pkgver.tar.gz::https://github.com/danielshamsudin/pacmap/archive/refs/tags/v$pkgver.tar.gz")
sha256sums=('76a296a1832742c3a191a787e2158df65fa6006280a340ed47ebef408869a403')

package() {
    cd "$pkgname-$pkgver"
    install -Dm755 "pacmap" "$pkgdir/usr/bin/pacmap"
    install -Dm755 "pacmap-gui" "$pkgdir/usr/bin/pacmap-gui"
    install -Dm644 "pacmap_core.py" "$pkgdir/usr/share/pacmap/pacmap_core.py"
    install -Dm644 "graph_template.html" "$pkgdir/usr/share/pacmap/graph_template.html"
    install -Dm644 "LICENSE" "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
