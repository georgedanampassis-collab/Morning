"""
GWS CLI account switcher.
Wraps any gws command with the correct account credentials by exchanging
a refresh token for a short-lived access token.

Accounts are discovered automatically from ~/.config/gws/*.json
(any .json file that is NOT named client_secret*.json is treated as an account token).

Usage:
    python tools/gws_account.py main -- gws gmail +triage
    python tools/gws_account.py bookings -- gws gmail users messages list --params '{"userId": "me"}'

Account aliases match the filename in ~/.config/gws/ (without .json extension).
Set up aliases during initial setup using: gws auth login --alias <name>
"""

import os
import sys
import json
import glob
import subprocess
import requests

from dotenv import load_dotenv
load_dotenv()

GWS_CONFIG_DIR = os.path.expanduser("~/.config/gws")
TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"


def discover_accounts():
    """Discover available account aliases from ~/.config/gws/*.json token files."""
    pattern = os.path.join(GWS_CONFIG_DIR, "*.json")
    accounts = {}
    for path in glob.glob(pattern):
        filename = os.path.basename(path)
        # Skip client secret files
        if filename.startswith("client_secret"):
            continue
        alias = filename[:-5]  # strip .json
        accounts[alias] = filename
    return accounts


def get_access_token(alias, accounts):
    """Exchange a refresh token for a short-lived access token."""
    token_file = os.path.join(GWS_CONFIG_DIR, accounts[alias])
    if not os.path.exists(token_file):
        print(f"Error: Token file not found: {token_file}")
        sys.exit(2)

    with open(token_file) as f:
        creds = json.load(f)

    response = requests.post(TOKEN_ENDPOINT, data={
        "grant_type": "refresh_token",
        "client_id": creds["client_id"],
        "client_secret": creds["client_secret"],
        "refresh_token": creds["refresh_token"],
    })

    if response.status_code != 200:
        print(f"Error: Token exchange failed ({response.status_code}): {response.text}")
        sys.exit(2)

    return response.json()["access_token"]


def find_credentials_file():
    """Find the OAuth client credentials file in ~/.config/gws/."""
    # 1. Check env var override
    env_file = os.getenv("GOOGLE_WORKSPACE_CREDENTIALS_FILE")
    if env_file:
        return os.path.expanduser(env_file)

    # 2. Discover any client_secret_*.json in the config dir
    pattern = os.path.join(GWS_CONFIG_DIR, "client_secret*.json")
    matches = glob.glob(pattern)
    if matches:
        return matches[0]

    return None


def main():
    accounts = discover_accounts()

    if len(sys.argv) < 2:
        print("Usage: python tools/gws_account.py <alias> -- <gws command...>")
        if accounts:
            print(f"Available aliases: {', '.join(sorted(accounts.keys()))}")
        else:
            print("No accounts found. Run setup first.")
        sys.exit(3)

    alias = sys.argv[1]
    if alias not in accounts:
        if accounts:
            print(f"Error: Unknown alias '{alias}'. Available: {', '.join(sorted(accounts.keys()))}")
        else:
            print(f"Error: No accounts configured in {GWS_CONFIG_DIR}")
            print("Run the setup prompt to authenticate your email accounts.")
        sys.exit(3)

    # Find the '--' separator
    try:
        sep_index = sys.argv.index("--")
    except ValueError:
        print("Error: Use '--' to separate the alias from the gws command.")
        print("Example: python tools/gws_account.py main -- gws gmail +triage")
        sys.exit(3)

    command = sys.argv[sep_index + 1:]
    if not command:
        print("Error: No command provided after '--'.")
        sys.exit(3)

    access_token = get_access_token(alias, accounts)
    credentials_file = find_credentials_file()

    env = os.environ.copy()
    env["GOOGLE_WORKSPACE_CLI_TOKEN"] = access_token

    project_id = os.getenv("GOOGLE_WORKSPACE_PROJECT_ID")
    if project_id:
        env["GOOGLE_WORKSPACE_PROJECT_ID"] = project_id

    if credentials_file and os.path.exists(credentials_file):
        env["GOOGLE_WORKSPACE_CLI_CREDENTIALS_FILE"] = credentials_file

    result = subprocess.run(command, env=env)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
