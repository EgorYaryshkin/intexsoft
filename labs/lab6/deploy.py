from datetime import datetime, timezone
import os
from pathlib import Path
from cache import VERSION


def main():
    output_dir = Path("deployed")
    output_dir.mkdir(parents=True, exist_ok=True)

    deployed_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    commit_sha = os.getenv("GITHUB_SHA", "local")[:7]
    branch = os.getenv("GITHUB_REF_NAME", "local")

    version_file = output_dir / "VERSION"
    version_file.write_text(f"{VERSION}\n", encoding="utf-8")

    log_file = output_dir / "deploy.log"
    log_entry = (
        f"[{deployed_at}] Deployed TTLCache v{VERSION} "
        f"(branch={branch}, commit={commit_sha})\n"
    )
    with log_file.open("a", encoding="utf-8") as f:
        f.write(log_entry)

    print(log_entry.strip())


if __name__ == "__main__":
    main()
