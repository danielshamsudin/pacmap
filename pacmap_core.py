"""pacmap_core: shared pacman/AUR data collection and dormant-package
detection, used by both the HTML frontend (pacmap) and the native GTK4
frontend (pacmap-gui)."""

import os
import re
import subprocess
import time
from collections import deque

GRACE_DAYS = 14  # never flag something installed more recently than this

# Foundational/system-critical packages: never flag these regardless of usage
# heuristics. A bootloader or base meta-package looking "unused" by atime is
# expected, not a sign it's safe to remove.
PROTECTED = {
    "base", "base-devel", "linux", "linux-lts", "linux-zen", "linux-hardened",
    "linux-firmware", "grub", "systemd", "systemd-libs", "systemd-resolvconf",
    "glibc", "filesystem", "pacman", "pacman-contrib", "sudo", "shadow",
    "efibootmgr", "os-prober", "mkinitcpio", "amd-ucode", "intel-ucode",
}


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def parse_size_to_bytes(size_str):
    m = re.match(r"([\d.]+)\s*(\w+)", size_str.strip())
    if not m:
        return 0
    value, unit = float(m.group(1)), m.group(2)
    mult = {"B": 1, "KiB": 1024, "MiB": 1024**2, "GiB": 1024**3, "TiB": 1024**4}
    return value * mult.get(unit, 1)


def strip_version(dep):
    return re.split(r"[<>=]", dep)[0].strip()


def parse_pacman_qi(output):
    """Parse `pacman -Qi` output (all packages) into {name: {field: value}}."""
    packages = {}
    current = {}
    last_key = None
    for line in output.splitlines():
        if not line.strip():
            if current.get("Name"):
                packages[current["Name"]] = current
            current = {}
            last_key = None
            continue
        if line.startswith((" ", "\t")):
            if last_key and last_key in current:
                current[last_key] += " " + line.strip()
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            key, value = key.strip(), value.strip()
            current[key] = value
            last_key = key
    if current.get("Name"):
        packages[current["Name"]] = current
    return packages


def parse_pacman_date(date_str):
    # e.g. "Mon 01 Jun 2026 10:15:00 PM +08" — strip the offset first since
    # Python's %z rejects pacman's bare 2-digit zone (needs +0800/+08:00).
    if not date_str:
        return None
    cleaned = re.sub(r"\s*[+-]\d{2}(:?\d{2})?$", "", date_str.strip())
    for fmt in ("%a %d %b %Y %I:%M:%S %p", "%a %d %b %Y %H:%M:%S"):
        try:
            return time.mktime(time.strptime(cleaned, fmt))
        except ValueError:
            continue
    return None


def collect_package_data():
    qi_output = run(["pacman", "-Qi"])
    raw = parse_pacman_qi(qi_output)

    foreign = set(line.split()[0] for line in run(["pacman", "-Qm"]).splitlines() if line.strip())

    provides_map = {}  # provided-name -> real package name
    for name, info in raw.items():
        provides_map[name] = name
        provides = info.get("Provides", "None")
        if provides != "None":
            for p in provides.split():
                provides_map[strip_version(p)] = name

    packages = {}
    for name, info in raw.items():
        depends_raw = info.get("Depends On", "None")
        deps = [] if depends_raw == "None" else [strip_version(d) for d in depends_raw.split()]
        resolved_deps = sorted({provides_map.get(d, d) for d in deps if provides_map.get(d, d) in raw})

        install_date_str = info.get("Install Date", "")
        install_epoch = parse_pacman_date(install_date_str)

        packages[name] = {
            "name": name,
            "version": info.get("Version", ""),
            "description": info.get("Description", ""),
            "explicit": info.get("Install Reason", "").startswith("Explicitly"),
            "foreign": name in foreign,
            "size_bytes": parse_size_to_bytes(info.get("Installed Size", "0 B")),
            "install_epoch": install_epoch,
            "depends": resolved_deps,
        }
    return packages


def collect_last_used_and_services(explicit_names):
    """Best-effort 'last used' proxy: max atime of a package's bin/sbin files.
    Also collects any systemd unit files each package owns, so daemon-style
    packages (no binary a human runs directly) can be checked separately."""
    if not explicit_names:
        return {}, {}
    output = run(["pacman", "-Ql", *explicit_names])
    last_used = {}
    services = {}
    now = time.time()
    for line in output.splitlines():
        try:
            pkg, path = line.split(" ", 1)
        except ValueError:
            continue
        if path.endswith("/"):
            continue
        if path.endswith(".service") and "systemd" in path:
            services.setdefault(pkg, []).append(os.path.basename(path))
            continue
        if "/bin/" not in path and "/sbin/" not in path:
            continue
        try:
            atime = os.stat(path).st_atime
        except OSError:
            continue
        if atime > now + 60:  # clock skew guard
            continue
        if pkg not in last_used or atime > last_used[pkg]:
            last_used[pkg] = atime
    return last_used, services


def collect_active_systemd_units():
    """Union of enabled + currently-active systemd units (system and user),
    best-effort — a package owning one of these is genuinely in use even if
    no human ever runs its binary directly (daemons, drivers, etc.)."""
    units = set()
    commands = [
        ["systemctl", "list-unit-files", "--state=enabled", "--no-legend", "--no-pager"],
        ["systemctl", "list-units", "--type=service", "--state=active", "--no-legend", "--no-pager"],
        ["systemctl", "--user", "list-unit-files", "--state=enabled", "--no-legend", "--no-pager"],
        ["systemctl", "--user", "list-units", "--type=service", "--state=active", "--no-legend", "--no-pager"],
    ]
    for cmd in commands:
        try:
            out = run(cmd)
        except (subprocess.CalledProcessError, FileNotFoundError):
            continue
        for line in out.splitlines():
            parts = line.split()
            if parts:
                units.add(parts[0])
    return units


def build_collapsed_graph(packages):
    """Collapse the full dependency graph down to edges between explicitly
    installed packages only, passing through non-explicit (library) nodes."""
    explicit_names = {n for n, p in packages.items() if p["explicit"]}
    edges = set()

    for start in explicit_names:
        visited = {start}
        queue = deque(packages[start]["depends"])
        while queue:
            dep = queue.popleft()
            if dep in visited or dep not in packages:
                continue
            visited.add(dep)
            if dep in explicit_names:
                edges.add((start, dep))
                continue  # don't expand past another explicit package
            queue.extend(packages[dep]["depends"])

    in_degree = {n: 0 for n in explicit_names}
    for _, target in edges:
        in_degree[target] += 1

    return explicit_names, edges, in_degree


def service_is_active(svc_filename, active_units):
    """Match a package-owned unit file against active units, handling
    templated units like `foo@.service` (owned) vs `foo@zram0.service` (active)."""
    if svc_filename in active_units:
        return True
    if "@" in svc_filename:
        prefix = svc_filename.split("@")[0] + "@"
        return any(u.startswith(prefix) for u in active_units)
    return False


def build_nodes(packages, explicit_names, in_degree, last_used, services, active_units, stale_days):
    now = time.time()
    stale_seconds = stale_days * 86400
    grace_seconds = GRACE_DAYS * 86400
    nodes = []

    for name in sorted(explicit_names):
        p = packages[name]
        atime = last_used.get(name)
        install_epoch = p["install_epoch"]
        age_ok_to_judge = install_epoch is not None and (now - install_epoch) > grace_seconds

        has_active_service = any(service_is_active(svc, active_units) for svc in services.get(name, []))
        protected = name in PROTECTED

        if has_active_service or protected:
            usage_status = "active"
        elif atime is not None:
            usage_status = "active" if (now - atime) <= stale_seconds else "stale"
        else:
            usage_status = "unknown"

        is_leaf = in_degree.get(name, 0) == 0
        dormant = bool(
            not protected and not has_active_service
            and age_ok_to_judge and is_leaf and usage_status in ("stale", "unknown")
        )

        nodes.append({
            "id": name,
            "version": p["version"],
            "description": p["description"],
            "foreign": p["foreign"],
            "size_bytes": p["size_bytes"],
            "install_epoch": install_epoch,
            "last_used_epoch": atime,
            "usage_status": usage_status,
            "in_degree": in_degree.get(name, 0),
            "protected": protected,
            "has_service": bool(services.get(name)),
            "dormant": dormant,
        })
    return nodes


def collect_graph(stale_days=90, progress=None):
    """End-to-end: returns (nodes, edges) ready for either frontend to render.
    `progress`, if given, is called with short status strings."""
    def report(msg):
        if progress:
            progress(msg)

    report("Reading pacman database...")
    packages = collect_package_data()

    explicit_names, edges, in_degree = build_collapsed_graph(packages)

    report("Checking last-used timestamps...")
    last_used, services = collect_last_used_and_services(sorted(explicit_names))
    active_units = collect_active_systemd_units()

    nodes = build_nodes(packages, explicit_names, in_degree, last_used, services, active_units, stale_days)
    return nodes, sorted(edges)
