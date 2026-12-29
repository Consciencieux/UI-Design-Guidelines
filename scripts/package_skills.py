#!/usr/bin/env python3
"""Validate and build the UI-Design-Guidelines Audit, Guide and combined skill packages.

Uses only the Python standard library (Python 3.9+). Never packages docs/, scripts/,
tests or private materials; verifies links, anchors and unique rule IDs in source,
staged package directories and unpacked zip archives.
"""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tempfile
from urllib.parse import unquote, urlsplit, urlunsplit
import zipfile

ROOT = Path(__file__).resolve().parents[1]

ROLE_ENTRIES = {
    "audit": Path("skills/ui-design-audit/SKILL.md"),
    "guide": Path("skills/ui-design-guide/SKILL.md"),
}
ROLE_NAMES = {"audit": "ui-design-audit", "guide": "ui-design-guide"}
COMBINED_NAME = "ui-design-guidelines"
EXPECTED_REFERENCE_FILES = {
    "audit": {"review.md", "compare.md"},
    "guide": {"direction.md", "revise.md"},
}
KIND_PACKAGE_NAMES = {"audit": "ui-design-audit", "guide": "ui-design-guide", "combined": COMBINED_NAME}

SKIP_NAMES = {".DS_Store", "__pycache__", ".pytest_cache", ".git", "dist", ".venv", "venv"}
FORBIDDEN_PRIVATE_PATTERNS = (
    re.compile(r"/Users/"),
    re.compile(r"/home/[A-Za-z0-9._-]+/"),
    re.compile(r"Desktop/memory"),
    re.compile(r"/var/folders/"),
)

FRONT_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)
ANCHOR_RE = re.compile(r'<a\s+id="([^"]+)"\s*></a>')
CLAUSE_HEADING_RE = re.compile(r"^##\s+([A-Z]{2,12}-\d{2,})\b")
LINK_TEXT_RE = re.compile(r"!?\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


class PackageError(ValueError):
    pass


def is_skipped_path(path: Path) -> bool:
    parts = path.parts
    return any(part in SKIP_NAMES or part.startswith("._") for part in parts) or path.suffix in {".pyc", ".pyo"}


def iter_files(folder: Path):
    if not folder.exists():
        return
    for path in sorted(folder.rglob("*")):
        if path.is_symlink():
            raise PackageError("Symbolic links are not allowed in runtime resources: " + str(path))
        if path.is_file() and not is_skipped_path(path.relative_to(folder)):
            yield path


def parse_frontmatter(text: str, label: str) -> tuple[dict, str]:
    match = FRONT_RE.match(text)
    if not match:
        raise PackageError(f"{label}: missing YAML frontmatter")
    data = {}
    for raw in match.group(1).splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line or line.startswith("-"):
            raise PackageError(f"{label}: unsupported frontmatter line (expected flat key: value): {line}")
        key, value = line.split(":", 1)
        key, value = key.strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if key in data:
            raise PackageError(f"{label}: duplicate frontmatter key {key}")
        data[key] = value
    return data, text[match.end():]


def check_entry_metadata(data: dict, body: str, expected_name: str, label: str) -> None:
    name = data.get("name", "")
    if name != expected_name or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        raise PackageError(f"{label}: invalid frontmatter name {name!r}, expected {expected_name!r}")
    description = data.get("description", "")
    if not description.strip() or len(description) > 1024:
        raise PackageError(f"{label}: description must be 1..1024 characters")
    if not body.strip():
        raise PackageError(f"{label}: empty instructions body")


def code_ranges(text: str) -> list[tuple[int, int]]:
    """Character ranges of fenced code blocks and inline code spans to skip for link edits."""
    ranges: list[tuple[int, int]] = []
    pos = 0
    in_fence = False
    fence_char = ""
    fence_len = 0
    fence_start = 0
    for line in text.splitlines(keepends=True):
        stripped = line.lstrip()
        m = re.match(r"^(`{3,}|~{3,})", stripped)
        if m:
            token = m.group(1)
            if not in_fence:
                in_fence = True
                fence_char = token[0]
                fence_len = len(token)
                fence_start = pos
            elif token[0] == fence_char and len(token) >= fence_len:
                in_fence = False
                ranges.append((fence_start, pos + len(line)))
        pos += len(line)
    if in_fence:
        ranges.append((fence_start, len(text)))
    for m in re.finditer(r"(`+)(?:(?!\1).)*?\1", text, re.S):
        if not any(start <= m.start() < end for start, end in ranges):
            ranges.append((m.start(), m.end()))
    return sorted(ranges)


def in_ranges(index: int, ranges: list[tuple[int, int]]) -> bool:
    return any(start <= index < end for start, end in ranges)


def collect_links(text: str) -> list[tuple[int, int, str]]:
    """Return (start, end, href) for inline markdown links/images outside code."""
    ranges = code_ranges(text)
    result = []
    for m in LINK_TEXT_RE.finditer(text):
        if not in_ranges(m.start(), ranges):
            result.append((m.start(2), m.end(2), m.group(2)))
    return result


def anchors_of(text: str) -> set[str]:
    return set(ANCHOR_RE.findall(text))


def resolve_source_target(root: Path, source: Path, href: str) -> Path | None:
    parsed = urlsplit(href)
    if parsed.scheme or parsed.netloc:
        if parsed.scheme in ("http", "https"):
            return None
        raise PackageError(f"{source.relative_to(root)}: disallowed link scheme in {href}")
    if parsed.path.startswith("/") or parsed.path.startswith("~"):
        raise PackageError(f"{source.relative_to(root)}: absolute filesystem path link is forbidden: {href}")
    target = (source.parent / unquote(parsed.path)).resolve() if parsed.path else source.resolve()
    if not target.is_relative_to(root.resolve()):
        raise PackageError(f"{source.relative_to(root)}: link escapes repository root: {href}")
    return target


def mapping_for(root: Path, kind: str) -> dict[Path, PurePosixPath]:
    mapping: dict[Path, PurePosixPath] = {}

    def add_file(src: Path, dst: PurePosixPath) -> None:
        mapping[src.resolve()] = dst

    def add_tree(folder: Path, dst_folder: PurePosixPath) -> None:
        for src in iter_files(folder):
            rel = PurePosixPath(src.relative_to(folder).as_posix())
            add_file(src, dst_folder / rel)

    def add_role(role: str, standalone_entry: PurePosixPath, dst_ref: PurePosixPath) -> None:
        entry_rel = ROLE_ENTRIES[role]
        entry = root / entry_rel
        if not entry.is_file():
            raise PackageError(f"Missing role entry: {entry_rel}")
        add_file(entry, standalone_entry)
        ref_root = entry.parent / "references"
        for src in iter_files(ref_root):
            rel = PurePosixPath(src.relative_to(ref_root).as_posix())
            add_file(src, dst_ref / rel)

    if kind in ("audit", "guide"):
        add_role(kind, PurePosixPath("SKILL.md"), PurePosixPath("references"))
    elif kind == "combined":
        add_file(root / "SKILL.md", PurePosixPath("SKILL.md"))
        add_role("audit", PurePosixPath("roles/audit/SKILL.md"), PurePosixPath("roles/audit/references"))
        add_role("guide", PurePosixPath("roles/guide/SKILL.md"), PurePosixPath("roles/guide/references"))
    else:
        raise PackageError(f"Unknown package kind: {kind}")

    add_tree(root / "shared", PurePosixPath("shared"))
    if (root / "LICENSE").is_file():
        add_file(root / "LICENSE", PurePosixPath("LICENSE"))
    return mapping


def check_rule_ids_and_anchors(texts: dict[Path, str], label_prefix: str) -> dict[str, Path]:
    anchor_owners: dict[str, Path] = {}
    clause_owners: dict[str, Path] = {}
    for path, text in texts.items():
        label = f"{label_prefix}:{path.as_posix() if isinstance(path, Path) else path}"
        for aid in ANCHOR_RE.findall(text):
            if aid in anchor_owners:
                raise PackageError(f"{label}: duplicate explicit anchor <a id={aid}> (also in {anchor_owners[aid]})")
            anchor_owners[aid] = path
        lines = text.splitlines()
        for idx, line in enumerate(lines):
            m = CLAUSE_HEADING_RE.match(line)
            if m:
                cid = m.group(1)
                prev = lines[idx - 1].strip() if idx >= 1 else ""
                if prev != f'<a id="{cid.lower()}"></a>':
                    raise PackageError(f"{label}: clause {cid} must be immediately preceded by <a id={cid.lower()}>, got {prev!r}")
                if cid in clause_owners:
                    raise PackageError(f"{label}: clause {cid} defined more than once (also in {clause_owners[cid]})")
                clause_owners[cid] = path
    # Links whose link text is an exact rule ID must target that clause anchor.
    for path, text in texts.items():
        ranges = code_ranges(text)
        for m in LINK_TEXT_RE.finditer(text):
            if in_ranges(m.start(), ranges):
                continue
            label_text = m.group(1)
            if re.fullmatch(r"[A-Z]{2,12}-\d{2,}", label_text):
                href = m.group(2)
                parsed = urlsplit(href)
                if parsed.fragment != label_text.lower():
                    raise PackageError(f"{path}: link [{label_text}] must point to #{label_text.lower()}, got {href}")
    return clause_owners


def validate_text_links(texts: dict[Path, str], root_for_relative: Path, allow_external: bool = True) -> None:
    """Validate local relative links among a self-contained set of markdown files.

    texts maps resolved absolute Paths to their file contents. root_for_relative is used
    only for readable error labels.
    """
    anchor_sets = {p: anchors_of(t) for p, t in texts.items()}
    for path, text in texts.items():
        for _, _, href in collect_links(text):
            target = resolve_source_target(root_for_relative, path, href)
            if target is None:
                if not allow_external:
                    raise PackageError(f"{path}: external link not allowed: {href}")
                continue
            if target not in texts:
                raise PackageError(f"{path}: local link target not in package/resource set: {href}")
            parsed = urlsplit(href)
            frag = unquote(parsed.fragment)
            if frag and frag not in anchor_sets[target]:
                raise PackageError(f"{path}: missing explicit anchor {frag} in target {href}")


def check_source_boundaries(texts: dict[Path, str], root: Path) -> None:
    """Enforce one-way source links: shared -> shared; role files never link to the other role or root entry."""
    resolved = {p.resolve(): t for p, t in texts.items()}
    root_abs = root.resolve()
    for path, text in resolved.items():
        rel_self = path.relative_to(root_abs)
        source_is_shared = rel_self.parts[0] == "shared"
        source_role = None
        if rel_self.parts[0] == "skills" and len(rel_self.parts) > 1:
            if rel_self.parts[1] == "ui-design-guide":
                source_role = "guide"
            elif rel_self.parts[1] == "ui-design-audit":
                source_role = "audit"
        for _, _, href in collect_links(text):
            target = resolve_source_target(root, path, href)
            if target is None:
                continue
            target_rel = target.relative_to(root_abs)
            is_shared = target_rel.parts[0] == "shared"
            is_root_entry = target_rel == Path("SKILL.md")
            is_guide_file = target_rel.parts[0] == "skills" and len(target_rel.parts) > 1 and target_rel.parts[1] == "ui-design-guide"
            is_audit_file = target_rel.parts[0] == "skills" and len(target_rel.parts) > 1 and target_rel.parts[1] == "ui-design-audit"
            if source_is_shared and not is_shared:
                raise PackageError(f"{rel_self}: shared file links outside shared/: {href}")
            if source_role and not is_shared:
                if is_root_entry or (is_guide_file and source_role != "guide") or (is_audit_file and source_role != "audit"):
                    raise PackageError(f"{rel_self}: role file links to other role/root entry: {href}")


def source_runtime_markdown(root: Path) -> list[Path]:
    files: list[Path] = []
    if (root / "SKILL.md").is_file():
        files.append(root / "SKILL.md")
    for folder in (root / "skills", root / "shared"):
        for p in iter_files(folder):
            if p.suffix == ".md":
                files.append(p)
    return sorted(set(p.resolve() for p in files))


def check_source(root: Path) -> None:
    for role, rel in ROLE_ENTRIES.items():
        entry = root / rel
        if not entry.is_file():
            raise PackageError(f"Missing role entry: {rel}")
        data, body = parse_frontmatter(entry.read_text(encoding="utf-8"), str(rel))
        check_entry_metadata(data, body, ROLE_NAMES[role], str(rel))
    root_entry = root / "SKILL.md"
    if not root_entry.is_file():
        raise PackageError("Missing root coordination SKILL.md")
    data, body = parse_frontmatter(root_entry.read_text(encoding="utf-8"), "SKILL.md")
    check_entry_metadata(data, body, COMBINED_NAME, "SKILL.md")

    if not (root / "shared/gallery/index.md").is_file():
        raise PackageError("Missing shared/gallery/index.md")

    texts = {p: p.read_text(encoding="utf-8") for p in source_runtime_markdown(root)}
    check_rule_ids_and_anchors(texts, "source")
    validate_text_links(texts, root)
    check_source_boundaries(texts, root)

    arch = root / "docs/architecture.md"
    if arch.is_file():
        arch_text = arch.read_text(encoding="utf-8")
        for _, href in re.findall(r'\[([^\]]*)\]\(([^)\s]+)\)', arch_text):
            if href.startswith("http"):
                continue
            target = resolve_source_target(root, arch, href)
            if target is not None and not target.exists():
                raise PackageError(f"docs/architecture.md broken link: {href}")


def rewrite_links(text: str, src_abs: Path, dst_rel: PurePosixPath, mapping: dict[Path, PurePosixPath], root: Path) -> str:
    replacements: dict[tuple[int, int], str] = {}
    for start, end, href in collect_links(text):
        parsed = urlsplit(href)
        target = resolve_source_target(root, src_abs, href)
        if target is None:
            continue  # external http(s) link untouched
        if target not in mapping:
            raise PackageError(f"{src_abs.relative_to(root)}: runtime link target not included in package: {href}")
        frag = parsed.fragment
        if not parsed.path:
            # Pure same-file anchor (#...), keep unchanged.
            continue
        rel = PurePosixPath(os.path.relpath(str(mapping[target]), str(PurePosixPath(dst_rel).parent))).as_posix()
        if rel == ".":
            rel = PurePosixPath(dst_rel).name
        new_href = rel + ("#" + frag if frag else "")
        replacements[(start, end)] = new_href

    out = []
    last = 0
    for (start, end), new_href in sorted(replacements.items()):
        out.append(text[last:start])
        out.append(new_href)
        last = end
    out.append(text[last:])
    return "".join(out)


def populate_package(root: Path, stage_parent: Path, kind: str) -> Path:
    mapping = mapping_for(root, kind)
    pkg_name = KIND_PACKAGE_NAMES[kind]
    pkg_root = stage_parent / pkg_name
    role_entries_abs = {(root / rel).resolve() for rel in ROLE_ENTRIES.values()}

    for src, dst_rel in sorted(mapping.items(), key=lambda kv: str(kv[1])):
        dst = pkg_root / Path(str(dst_rel))
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix == ".md":
            text = src.read_text(encoding="utf-8")
            if kind == "combined" and src in role_entries_abs:
                _, text = parse_frontmatter(text, src.name)
            new_text = rewrite_links(text, src, dst_rel, mapping, root)
            dst.write_text(new_text, encoding="utf-8")
        else:
            shutil.copyfile(src, dst)
    return pkg_root


def validate_package_tree(pkg_root: Path, kind: str) -> None:
    pkg_name = KIND_PACKAGE_NAMES[kind]
    if pkg_root.name != pkg_name:
        raise PackageError(f"Expected package folder name {pkg_name}, got {pkg_root.name}")
    if not pkg_root.is_dir():
        raise PackageError(f"Missing staged package directory: {pkg_root}")

    all_files = list(iter_files(pkg_root))
    for f in pkg_root.rglob("*"):
        if f.is_symlink() or (f.is_file() and is_skipped_path(f.relative_to(pkg_root))):
            raise PackageError(f"{pkg_root}: forbidden file or symlink inside package: {f.relative_to(pkg_root)}")

    rel_paths = {PurePosixPath(p.relative_to(pkg_root).as_posix()) for p in all_files}
    for rel in rel_paths:
        if "docs" in rel.parts or "scripts" in rel.parts or "AGENTS.md" in rel.parts:
            raise PackageError(f"{pkg_name}: forbidden non-runtime path packaged: {rel}")
        if rel.parts[0] == "skills":
            raise PackageError(f"{pkg_name}: source skills/ path left unmapped: {rel}")

    entry = pkg_root / "SKILL.md"
    data, body = parse_frontmatter(entry.read_text(encoding="utf-8"), f"{pkg_name}/SKILL.md")
    check_entry_metadata(data, body, pkg_name, f"{pkg_name}/SKILL.md")

    # Role layout checks
    for role in ("audit", "guide"):
        role_ref_files = set()
        if kind == "combined":
            r_entry = pkg_root / "roles" / role / "SKILL.md"
            if not r_entry.is_file():
                raise PackageError(f"{pkg_name}: missing combined role entry {r_entry.relative_to(pkg_root)}")
            r_text = r_entry.read_text(encoding="utf-8")
            if r_text.startswith("---"):
                raise PackageError(f"{pkg_name}: combined role entry still has frontmatter: {r_entry.relative_to(pkg_root)}")
            ref_dir = pkg_root / "roles" / role / "references"
            for p in ref_dir.glob("*"):
                if p.is_file() and p.suffix == ".md":
                    role_ref_files.add(p.name)
            if role_ref_files != EXPECTED_REFERENCE_FILES[role]:
                raise PackageError(f"{pkg_name}: unexpected role references for {role}: {sorted(role_ref_files)}")
        else:
            if (pkg_root / "roles").exists():
                raise PackageError(f"{pkg_name}: standalone package must not contain roles/")
            if kind == role:
                ref_dir = pkg_root / "references"
                for p in ref_dir.glob("*"):
                    if p.is_file() and p.suffix == ".md":
                        role_ref_files.add(p.name)
                if role_ref_files != EXPECTED_REFERENCE_FILES[role]:
                    raise PackageError(f"{pkg_name}: unexpected references in standalone {role} package: {sorted(role_ref_files)}")
            else:
                # Other role's references must not be present at package root references/.
                if (pkg_root / "references").exists():
                    found = {p.name for p in (pkg_root / "references").glob("*.md")}
                    overlap = found & EXPECTED_REFERENCE_FILES[role]
                    if overlap:
                        raise PackageError(f"{pkg_name}: other role reference files leaked: {sorted(overlap)}")

    # Shared resources must include both standards and gallery (defaults.md links to gallery).
    if not (pkg_root / "shared/standards").is_dir() or not (pkg_root / "shared/gallery/index.md").is_file():
        raise PackageError(f"{pkg_name}: missing shared/standards or shared/gallery/index.md")

    md_texts: dict[Path, str] = {}
    for p in all_files:
        raw = p.read_bytes()
        if b"\x00" not in raw:
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                continue
            for pat in FORBIDDEN_PRIVATE_PATTERNS:
                if pat.search(text):
                    raise PackageError(f"{pkg_name}: private machine path content found in {p.relative_to(pkg_root)}: {pat.pattern}")
            if p.suffix == ".md":
                md_texts[p.resolve()] = text

    # Links must resolve within the package root and never escape it.
    anchor_map = {p: anchors_of(t) for p, t in md_texts.items()}
    for path, text in md_texts.items():
        for _, _, href in collect_links(text):
            parsed = urlsplit(href)
            if parsed.scheme or parsed.netloc:
                if parsed.scheme not in ("http", "https"):
                    raise PackageError(f"{path}: disallowed link scheme {href}")
                continue
            if parsed.path.startswith("/"):
                raise PackageError(f"{path}: absolute path link inside package: {href}")
            target = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path.resolve()
            if not target.is_relative_to(pkg_root.resolve()):
                raise PackageError(f"{path.relative_to(pkg_root)}: link escapes package root: {href}")
            if target not in md_texts and not target.is_file():
                raise PackageError(f"{path.relative_to(pkg_root)}: broken package link: {href}")
            frag = unquote(parsed.fragment)
            if frag:
                if target not in anchor_map:
                    raise PackageError(f"{path.relative_to(pkg_root)}: fragment link to non-markdown or missing file: {href}")
                if frag not in anchor_map[target]:
                    raise PackageError(f"{path.relative_to(pkg_root)}: missing fragment #{frag} in {href}")

    check_rule_ids_and_anchors(md_texts, f"{pkg_name} package")


def hash_tree(folder: Path) -> dict[str, str]:
    result = {}
    for p in iter_files(folder):
        rel = p.relative_to(folder).as_posix()
        result[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def build_all(root: Path, output_dir: Path, kinds: list[str]) -> None:
    check_source(root)
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ui-design-build-") as tmp:
        stage_root = Path(tmp) / "stage"
        stage_root.mkdir(parents=True, exist_ok=True)
        results = []
        for kind in kinds:
            pkg_root = populate_package(root, stage_root, kind)
            validate_package_tree(pkg_root, kind)
            stage_hash = hash_tree(pkg_root)

            # Persist installable folder in output_dir/<pkg_name>
            final_dir = output_dir / KIND_PACKAGE_NAMES[kind]
            if final_dir.exists():
                shutil.rmtree(final_dir)
            shutil.copytree(pkg_root, final_dir)
            validate_package_tree(final_dir, kind)

            # Write zip with top-level folder <pkg_name>/
            zip_path = output_dir / f"{KIND_PACKAGE_NAMES[kind]}.zip"
            tmp_zip = output_dir / f".{KIND_PACKAGE_NAMES[kind]}.tmp.zip"
            if tmp_zip.exists():
                tmp_zip.unlink()
            with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for rel_str in sorted(stage_hash.keys()):
                    src_file = pkg_root / Path(rel_str)
                    zf.write(src_file, f"{KIND_PACKAGE_NAMES[kind]}/{rel_str}")
            os.replace(tmp_zip, zip_path)

            # Verify unpacked zip in clean temp dir
            unpack_dir = Path(tmp) / f"unpack-{kind}"
            with zipfile.ZipFile(zip_path, "r") as zf:
                for info in zf.infolist():
                    parts = PurePosixPath(info.filename).parts
                    if info.filename.startswith("/") or ".." in parts:
                        raise PackageError(f"Unsafe zip member: {info.filename}")
                zf.extractall(unpack_dir)
            unpacked_root = unpack_dir / KIND_PACKAGE_NAMES[kind]
            validate_package_tree(unpacked_root, kind)
            unpack_hash = hash_tree(unpacked_root)
            if unpack_hash != stage_hash:
                raise PackageError(f"{kind}: unpacked zip hash mismatch with staged package")

            file_count = len(stage_hash)
            zip_size = zip_path.stat().st_size
            results.append((kind, KIND_PACKAGE_NAMES[kind], final_dir, zip_path, file_count, zip_size))

        for kind, name, final_dir, zip_path, file_count, zip_size in results:
            print(f"[PASS] {kind}: package '{name}' verified (source, staged dir, unpacked zip)")
            print(f"       directory: {final_dir}")
            print(f"       archive:   {zip_path} ({file_count} files, {zip_size} bytes)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="Validate source runtime files, links, anchors, IDs and boundaries")
    b = sub.add_parser("build", help="Build and verify independent Audit, independent Guide and combined packages")
    b.add_argument("--kind", choices=["all", "audit", "guide", "combined"], default="all")
    b.add_argument("--output-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()

    try:
        if args.command == "check":
            check_source(ROOT)
            print("Source runtime entries, boundaries, rule IDs, anchors and links are valid.")
        else:
            kinds = ["audit", "guide", "combined"] if args.kind == "all" else [args.kind]
            build_all(ROOT, args.output_dir.resolve(), kinds)
    except (PackageError, OSError, UnicodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
