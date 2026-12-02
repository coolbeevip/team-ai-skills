#!/usr/bin/env python3
import argparse
import fnmatch
import json
import os
from pathlib import Path

DEFAULT_EXCLUDE_NAMES = {
    ".git",
    "docs",
    "doc",
    "documentation",
    "team-spec",
    ".hg",
    ".svn",
    "node_modules",
    "vendor",
    "dist",
    "build",
    "target",
    ".next",
    ".nuxt",
    "coverage",
    "out",
    "bin",
    "obj",
    "Pods",
    "DerivedData",
    "__pycache__",
    ".venv",
    "venv",
    ".idea",
    ".vscode",
}

SOURCE_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".go",
    ".rs",
    ".java",
    ".kt",
    ".kts",
    ".swift",
    ".c",
    ".cc",
    ".cpp",
    ".cxx",
    ".h",
    ".hpp",
    ".hh",
    ".cs",
    ".rb",
    ".php",
    ".ex",
    ".exs",
    ".scala",
    ".sh",
    ".sql",
    ".proto",
    ".m",
    ".mm",
    ".vue",
    ".svelte",
    ".dart",
    ".lua",
    ".clj",
    ".fs",
    ".zig",
}


def scan_repo(args):
    root = Path(args.repo_path).resolve()
    paths = []
    directories = 0
    unknowns = []

    def excluded(path):
        relative = path.relative_to(root).as_posix()
        return any(fnmatch.fnmatch(value, pattern) for pattern in args.exclude
                   for value in (relative, path.name, relative + "/"))

    for directory, children, files in os.walk(root):
        parent = Path(directory)
        children[:] = sorted(name for name in children
                             if name.lower() not in DEFAULT_EXCLUDE_NAMES
                             and name not in DEFAULT_EXCLUDE_NAMES
                             and not excluded(parent / name))
        directories += 1
        for name in sorted(files):
            path = parent / name
            if path.suffix.lower() not in SOURCE_EXTENSIONS or path.is_symlink() or excluded(path):
                continue
            if len(paths) >= args.max_files:
                unknowns.append({"item": "file-scan-limit"})
                break
            paths.append(path.relative_to(root).as_posix())
        if unknowns:
            break
    return {"source_paths": paths, "repo_size": {"files": len(paths), "directories": directories},
            "unknowns": unknowns}


def main():
    parser = argparse.ArgumentParser(description="List candidate source paths without reading file contents.")
    parser.add_argument("repo_path", type=Path)
    parser.add_argument("--exclude", action="append", default=[])
    parser.add_argument("--max-files", type=int, default=200000)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.repo_path.is_dir() or args.max_files < 1:
        parser.error("expected a repository directory and a positive file limit")
    data = json.dumps(scan_repo(args), ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(data + "\n", encoding="utf-8")
    else:
        print(data)


if __name__ == "__main__":
    main()
