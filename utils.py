import subprocess
import hashlib

def get_sha256sum(file_path):
    """Compute the SHA256 hash of a file."""
    hash_sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()


def get_current_branch():
    try:
        # Run the git command to get the current branch name
        branch_name = subprocess.check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            stderr=subprocess.STDOUT
        ).strip().decode('utf-8')

        return branch_name
    except subprocess.CalledProcessError as e:
        # Handle cases where the current directory is not a git repository
        print(f"Error: {e.output.decode('utf-8')}")
        return None


if __name__ == '__main__':
    branch = get_current_branch()
    if branch is not None:
        print(f"Current branch: {branch}")
