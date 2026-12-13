import subprocess


def update() -> None:
    local_commit = get_commit(["git", "rev-parse", "HEAD"])
    remote_commit = get_commit(
        ["git", "ls-remote", "origin", "refs/heads/stable"]
        )
    if not local_commit or not remote_commit:
        print('Unable to check for updates.')
    elif local_commit == remote_commit:
        print('Already up to date.')
    else:
        if not fetch_stable():
            print('Failed to fetch update.')
            return
        if not can_update():
            print('Automatic update is impossible.')
            return
        answer: str = input('Install update? [y/N]: ').strip().lower()
        if answer not in ('y', 'yes'):
            print('Update is postponed.')
            return
        if not install_update():
            print('Update failed.')
            return
        print('Update completed.')


def can_update() -> bool:
    try:
        result = subprocess.run(
            ["git", "merge-base", "--is-ancestor", "HEAD", "FETCH_HEAD"],
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.returncode == 0
    except FileNotFoundError:
        return False
    except subprocess.TimeoutExpired:
        return False


def install_update() -> bool:
    try:
        result = subprocess.run(
            [
                "git",
                "merge",
                "--no-overwrite-ignore",
                "--ff-only",
                "FETCH_HEAD"
                ],
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.returncode == 0
    except FileNotFoundError:
        return False
    except subprocess.TimeoutExpired:
        return False


def fetch_stable() -> bool:
    try:
        result = subprocess.run(
            ["git", "fetch", "origin", "stable"],
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.returncode == 0
    except FileNotFoundError:
        return False
    except subprocess.TimeoutExpired:
        return False


def get_commit(command: list[str]) -> str | None:
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode != 0:
            return None
        parts = result.stdout.split()
        if not parts:
            return None
        return parts[0]
    except FileNotFoundError:
        print('Git is not installed.')
        return None
    except subprocess.TimeoutExpired:
        print('Update check timed out.')
        return None


if __name__ == "__main__":
    update()
