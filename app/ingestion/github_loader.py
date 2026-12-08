
import os
import shutil
import stat
from pathlib import Path

from git import Repo, GitCommandError


BASE_DIR = Path("data/repos")


def remove_readonly(func, path, exc_info):
    """Allow deletion of read-only files on Windows."""
    os.chmod(path, stat.S_IWRITE)
    func(path)


def remove_repository_folder(repo_path: Path):
    """Safely remove an existing cloned repository."""
    if repo_path.exists():
        shutil.rmtree(repo_path, onerror=remove_readonly)


def clone_repository(repo_url: str, repository_id: int) -> str:
    """
    Clone a GitHub repository into the local data/repos directory.
    Returns the absolute local path.
    """

    BASE_DIR.mkdir(parents=True, exist_ok=True)

    repo_path = BASE_DIR / str(repository_id)

    # Remove previous clone if it exists
    remove_repository_folder(repo_path)

    try:
        Repo.clone_from(
            repo_url,
            repo_path,
            depth=1
        )

        return str(repo_path.resolve())

    except GitCommandError as error:
        remove_repository_folder(repo_path)

        raise ValueError(
            f"Unable to clone repository: {error}"
        ) from error
