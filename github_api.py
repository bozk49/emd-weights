"""GitHub API helper using the Git credential manager configured for this repo."""
import os
import subprocess
import requests

repo = "bozk49/emd-weights"
api = "https://api.github.com/repos/" + repo

def github(method, url, **kwargs):
    if not (url == api or url.startswith((api + "/", api + "?", "https://uploads.github.com/repos/" + repo + "/"))):
        raise ValueError("Unexpected GitHub endpoint")
    result = subprocess.run(["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\npath=" + repo + ".git\n\n",
        capture_output=True, text=True, check=True,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "Never"})
    auth = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
    headers = kwargs.pop("headers", {})
    headers.update({"Accept": "application/vnd.github+json", "Authorization": "Bearer " + auth["password"]})
    response = requests.request(method, url, headers=headers, timeout=(30, 300), allow_redirects=False, **kwargs)
    response.raise_for_status()
    return response.json()
