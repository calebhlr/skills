#!/usr/bin/env python3
"""Copia as skills listadas em sources.json dos repositórios originais e gera o marketplace.

Uso: python3 scripts/sync.py [--cache DIR]

- packs: cada skill é copiada para plugins/<pack>/skills/<nome>/.
- plugins: um plugin inteiro do autor é copiado para plugins/<nome>/.
- external: entra no marketplace como referência ao repositório original, sem cópia.
- Uma skill com "sha" fica congelada naquele commit (usado nas que o autor apagou).
"""
import argparse
import fnmatch
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGINS = ROOT / "plugins"
LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENSE-MIT", "COPYING")
SKIP_ALWAYS = {".git", "node_modules", "__pycache__", ".DS_Store"}


def run(*args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True, stdout=subprocess.DEVNULL)


def fetch(cache: Path, repo: str, sha: str | None) -> Path:
    """Baixa o repositório (uma vez por repo+commit) e devolve a pasta."""
    key = repo.replace("/", "__") + (f"@{sha[:12]}" if sha else "")
    dest = cache / key
    if dest.exists():
        return dest
    url = f"https://github.com/{repo}.git"
    if sha:
        dest.mkdir(parents=True)
        run("git", "init", "-q", cwd=dest)
        run("git", "fetch", "-q", "--depth", "1", url, sha, cwd=dest)
        run("git", "checkout", "-q", "FETCH_HEAD", cwd=dest)
    else:
        run("git", "clone", "-q", "--depth", "1", url, str(dest))
    return dest


def ignored(rel: str, patterns: list[str]) -> bool:
    return any(rel == p or rel.startswith(p.rstrip("/") + "/") or fnmatch.fnmatch(rel, p) for p in patterns)


def copy_tree(src: Path, dst: Path, include=None, exclude=None):
    exclude = exclude or []
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    entries = [src / name for name in include] if include else sorted(src.iterdir())
    for entry in entries:
        if not entry.exists():
            sys.exit(f"ERRO: {entry} não existe")
        for path in [entry, *entry.rglob("*")] if entry.is_dir() else [entry]:
            rel = path.relative_to(src).as_posix()
            if set(path.relative_to(src).parts) & SKIP_ALWAYS or ignored(rel, exclude):
                continue
            target = dst / rel
            if path.is_symlink():
                continue
            if path.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)


def add_license(repo_dir: Path, dst: Path, name: str | None):
    """Garante que a licença do autor vá junto com a cópia."""
    if any((dst / n).exists() for n in LICENSE_NAMES):
        return
    candidates = [name] if name else LICENSE_NAMES
    for n in candidates:
        if (repo_dir / n).exists():
            shutil.copy2(repo_dir / n, dst / n)
            return


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="/tmp/skills-cache")
    args = ap.parse_args()
    cache = Path(args.cache)
    cache.mkdir(parents=True, exist_ok=True)

    cfg = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    owner = cfg["marketplace"]["owner"]
    keep = set()
    entries = []
    lock = {}

    for pack in cfg["packs"]:
        pdir = PLUGINS / pack["name"]
        keep.add(pack["name"])
        if (pdir / "skills").exists():
            shutil.rmtree(pdir / "skills")
        for item in pack["skills"]:
            repo_dir = fetch(cache, item["repo"], item.get("sha"))
            sources = sorted(p for p in repo_dir.glob(item["path"]) if (p / "SKILL.md").exists()) \
                if "*" in item["path"] else [repo_dir / item["path"]]
            for src in sources:
                if not (src / "SKILL.md").exists():
                    sys.exit(f"ERRO: sem SKILL.md em {item['repo']}/{item['path']}")
                name = item.get("name") if len(sources) == 1 and item.get("name") else src.name
                dst = pdir / "skills" / name
                copy_tree(src, dst, item.get("include"), item.get("exclude"))
                add_license(repo_dir, dst, item.get("extra_license"))
                if item.get("license_note"):
                    (dst / "LICENSE-NOTE.md").write_text(
                        f"Licença: {item['license_note']}.\nOrigem: https://github.com/{item['repo']}\n", encoding="utf-8")
                lock[f"{pack['name']}/{name}"] = {
                    "repo": item["repo"], "path": src.relative_to(repo_dir).as_posix(),
                    **({"commit": item["sha"], "frozen": item["frozen"]} if "sha" in item else {}),
                }
        write_json(pdir / ".claude-plugin" / "plugin.json",
                   {"name": pack["name"], "description": pack["description"], "author": owner})
        entries.append({"name": pack["name"], "source": f"./plugins/{pack['name']}", "description": pack["description"]})

    for plug in cfg.get("plugins", []):
        repo_dir = fetch(cache, plug["repo"], plug.get("sha"))
        dst = PLUGINS / plug["name"]
        keep.add(plug["name"])
        copy_tree(repo_dir / plug["path"], dst, exclude=plug.get("exclude"))
        add_license(repo_dir, dst, plug.get("extra_license"))
        manifest = dst / ".claude-plugin" / "plugin.json"
        if plug.get("manifest"):
            manifest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(repo_dir / plug["manifest"], manifest)
        if manifest.exists():
            data = json.loads(manifest.read_text(encoding="utf-8"))
            data.pop("version", None)  # sem versão fixa: cada commit conta como atualização
            for key in plug.get("drop_keys", []):  # caminhos que só valem na raiz do repo do autor
                data.pop(key, None)
            write_json(manifest, data)
        lock[plug["name"]] = {"repo": plug["repo"], "path": plug["path"]}
        entries.append({"name": plug["name"], "source": f"./plugins/{plug['name']}", "description": plug["description"]})

    for ext in cfg.get("external", []):
        entries.append({k: ext[k] for k in ("name", "source", "description", "skills") if k in ext})

    for old in PLUGINS.iterdir() if PLUGINS.exists() else []:
        if old.is_dir() and old.name not in keep:
            shutil.rmtree(old)

    write_json(ROOT / ".claude-plugin" / "marketplace.json", {
        "name": cfg["marketplace"]["name"], "owner": owner,
        "metadata": {"description": cfg["marketplace"]["description"]}, "plugins": entries,
    })
    write_json(ROOT / "sources.lock.json", lock)
    print(f"{len(lock)} itens sincronizados, {len(entries)} plugins no marketplace")


if __name__ == "__main__":
    main()
