"""
Interactive .env population script.

Creates a `.env` file in the project root with values prompted from the user.
This script avoids storing secrets in the repository and makes it easy to bootstrap
local development. It will not overwrite an existing `.env` unless the user
confirms.
"""
from pathlib import Path
import getpass


def prompt(name: str, default: str = "", secret: bool = False) -> str:
    if secret:
        val = getpass.getpass(f"{name} (will be hidden) [{default}]: ")
    else:
        val = input(f"{name} [{default}]: ")
    if not val:
        return default
    return val


def main():
    root = Path(__file__).resolve().parent
    env_path = root / ".env"

    if env_path.exists():
        resp = input(".env already exists. Overwrite? (y/N): ").strip().lower()
        if resp != "y":
            print("Aborting. .env left unchanged.")
            return

    print("This script will create a .env file in the project root.")
    print("Leave values blank to accept the shown defaults.")

    values = {}
    values["LLM_API_KEY"] = prompt("LLM API key", "", secret=True)
    values["EMAIL_HOST"] = prompt("Email SMTP host", "smtp.gmail.com")
    values["EMAIL_PORT"] = prompt("Email SMTP port", "587")
    values["EMAIL_USER"] = prompt("Email username", "")
    values["EMAIL_PASSWORD"] = prompt("Email password / app password", "", secret=True)
    values["EMAIL_TO"] = prompt("Default recipient email (for tests)", "")

    lines = []
    for k, v in values.items():
        if v is None:
            v = ""
        # Escape any existing newlines
        v = v.replace("\n", "\\n")
        lines.append(f"{k}={v}")

    env_path.write_text("\n".join(lines) + "\n")
    print(f"Wrote {env_path}. Keep this file secret. Add it to .gitignore if necessary.")


if __name__ == "__main__":
    main()
