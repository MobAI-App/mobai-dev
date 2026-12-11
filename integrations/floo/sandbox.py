"""Run mobai-dev inside a Floo sandbox.

Floo sandboxes are created from a program rather than a dashboard, so this
script is the whole integration: it starts a sandbox on the prebuilt
mobai-dev image, runs the same install and start commands the Cursor and
devcontainer integrations run, then runs your command in the sandbox and
exits with its exit code.

    pip install floo-sandbox
    export FLOO_API_KEY=<your Floo API key>
    python integrations/floo/sandbox.py -- mobai-dev --help

Any of MOBAI_API_KEY, MOBAI_TAILSCALE_KEY, MOBAI_ACCOUNT_EMAIL,
ASC_ISSUER_ID, ASC_KEY_ID and ASC_PRIVATE_KEY set in your environment are
passed through to the sandbox, the same secrets the Cursor section of the
README sets in its dashboard. Without them the agent signs in from the
session with an emailed code, as on the other platforms. FLOO_API_KEY
stays on your machine; it is not passed into the sandbox.
"""

import os
import shlex
import sys

import floo_sandbox as floo

# Pin the tag to the mobai-dev version you want; the setup script the
# sandbox runs at start refreshes mobai-dev to the current build either way.
IMAGE = "ghcr.io/mobai-app/mobai-dev:1.3.4"

PASSED_THROUGH = (
    "MOBAI_API_KEY",
    "MOBAI_TAILSCALE_KEY",
    "MOBAI_ACCOUNT_EMAIL",
    "ASC_ISSUER_ID",
    "ASC_KEY_ID",
    "ASC_PRIVATE_KEY",
)


def main(argv: list[str]) -> int:
    command = argv[1:] if argv[:1] == ["--"] else argv
    if not command:
        command = ["mobai-dev", "--help"]

    app = floo.App.lookup("mobai-dev", create_if_missing=True)
    sandbox = floo.Sandbox.create(
        app=app,
        image=floo.Image.from_registry(IMAGE),
        env={name: os.environ[name] for name in PASSED_THROUGH if name in os.environ},
        timeout=3600,
    )
    try:
        # The install and start commands from integrations/cursor, then the
        # command itself, in one shell so mobai-up's background processes
        # are still up while it runs.
        script = " && ".join(
            [
                "curl -fsSL https://mobai.run/cloud/install.sh | sh",
                '"$HOME/.mobai/bin/mobai-up" || true',
                shlex.join(command),
            ]
        )
        process = sandbox.exec("bash", "-lc", f"{script} 2>&1")
        print(process.stdout.read(), end="")
        return process.wait()
    finally:
        sandbox.terminate()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
