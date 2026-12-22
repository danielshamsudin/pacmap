# pacmap

Graph your explicitly-installed pacman/AUR packages as an interactive,
Obsidian-graph-style node-link diagram — and get a list of packages that look
**dormant**: installed on purpose, nothing else you use depends on them, and
untouched past a configurable threshold. Useful for spotting the "installed
it once to try it, forgot about it, it's been eating disk space for a year"
packages.

Two frontends, one backend:

- **`pacmap`** — lists your top dormant packages in the terminal; with
  `--visual` it also generates a self-contained HTML graph (vanilla JS, no CDN
  dependencies) and opens it in your default browser.
- **`pacmap-gui`** — a native GTK4 app. On Wayland compositors (tested on
  Hyprland) it runs as a genuine Wayland client, not an XWayland window.

Both read live from `pacman`/`systemd` each time you run them — nothing is
tracked in the background, there's no daemon.

## Install

Prebuilt package (any architecture), from the latest GitHub release:

```bash
sudo pacman -U https://github.com/danielshamsudin/pacmap/releases/download/v0.2.0/pacmap-0.2.0-1-any.pkg.tar.zst
```

Or build from source:

```bash
git clone https://github.com/danielshamsudin/pacmap.git
cd pacmap
makepkg -si
```

## Usage

```bash
pacmap                     # list the top 5 dormant packages by size
pacmap --top 10            # list the top 10 instead
pacmap --stale-days 30     # flag anything unused in the last 30 days instead of 90
pacmap --visual            # also generate + open the interactive HTML graph
pacmap --visual --no-open  # just write ~/.cache/pacmap/graph.html

pacmap-gui                 # native GTK4/Wayland window
```

In either view: node size = disk space used, node color = usage status,
dashed ring = installed from AUR/foreign. Click a node to highlight its
direct links, drag to reposition, scroll to zoom.

## How "dormant" is decided

A package is flagged only if **all** of the following hold:

- Explicitly installed (not pulled in as someone else's dependency)
- Nothing else you explicitly installed depends on it, directly or through
  a chain of libraries
- Installed more than 14 days ago (avoids flagging things you haven't had a
  chance to use yet)
- No file of its own has been accessed (via file atime on its `bin`/`sbin`
  files) within the stale-days window — or it owns no such files at all
- It doesn't own a systemd unit that's currently enabled or active
- It isn't in a small hard-coded list of foundational packages (`base`,
  `grub`, `systemd`, `glibc`, ...) that should never be flagged regardless
  of usage heuristics

This is a heuristic, not a certainty — packages with no trackable binary
(fonts, themes, some libraries) show up as "unknown usage" rather than
"confirmed stale." Treat the list as a starting point for your own judgment,
not an automatic removal list.

## License

MIT — see [LICENSE](LICENSE).
