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
source=("$pkgname-$pkgver.tar.gz::https://github.com/danielshamsudin/pacmap/archive/refs/tags/v$pkgver.tar.gz")
sha256sums=('9794d116f149936683587dcce1ec83ad4602b8b38642d000d7e3d465cbd8055a')

package() {
    cd "$pkgname-$pkgver"
    install -Dm755 "pacmap" "$pkgdir/usr/bin/pacmap"
    install -Dm755 "pacmap-gui" "$pkgdir/usr/bin/pacmap-gui"
    install -Dm644 "pacmap_core.py" "$pkgdir/usr/share/pacmap/pacmap_core.py"
    install -Dm644 "graph_template.html" "$pkgdir/usr/share/pacmap/graph_template.html"
    install -Dm644 "LICENSE" "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
}
