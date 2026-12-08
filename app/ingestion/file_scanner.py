
import os
from pathlib import Path


# Directories that should not be scanned
IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    "dist",
    "build",
    ".next",
    ".idea",
    ".vscode",
    "data",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache"
}


# File extensions and their programming languages
LANGUAGE_MAP = {
    ".py": "Python",
    ".cpp": "C++",
    ".cc": "C++",
    ".c": "C",
    ".h": "C/C++",
    ".hpp": "C++",
    ".java": "Java",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".html": "HTML",
    ".css": "CSS",
    ".sql": "SQL",
    ".go": "Go",
    ".rs": "Rust",
    ".php": "PHP",
    ".rb": "Ruby",
    ".md": "Markdown",
    ".json": "JSON",
    ".yml": "YAML",
    ".yaml": "YAML",
    ".toml": "TOML",
    ".txt": "Text",
    ".ps1": "PowerShell",
    ".sh": "Shell",
    ".bat": "Batch"
}


def scan_repository(repo_path: str) -> list[dict]:
    """
    Scan a repository and identify supported files.
    Returns file paths and their detected languages.
    """

    root = Path(repo_path)

    if not root.exists() or not root.is_dir():
        raise ValueError("Repository directory does not exist")

    scanned_files = []

    for current_root, directories, filenames in os.walk(root):

        directories[:] = [
            directory
            for directory in directories
            if directory not in IGNORED_DIRS
        ]

        for filename in filenames:
            file_path = Path(current_root) / filename

            language = LANGUAGE_MAP.get(file_path.suffix.lower())

            if filename.lower() in {
                "readme",
                "license",
                "makefile",
                "dockerfile"
            }:
                language = {
                    "readme": "Markdown",
                    "license": "Text",
                    "makefile": "Makefile",
                    "dockerfile": "Dockerfile"
                }[filename.lower()]

            if language is None:
                continue

            scanned_files.append({
                "file_path": file_path.relative_to(root).as_posix(),
                "language": language
            })

    return scanned_files
