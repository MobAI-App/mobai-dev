# mobai-dev

Everything a coding agent needs to build iOS apps from a Linux sandbox.
`mobai-dev` is one binary that previews the app, builds it, runs it on
simulators, and drives a real phone, from the environments where cloud
agents live.

![A Flutter screen rendered by the preview beside the semantic tree the agent reads](docs/preview.png)

## What an agent can do

### 1. Preview SwiftUI, React Native and Flutter (free)

The preview runs the app's real code in a phone-sized viewport on plain
Linux: no device, no simulator, no Mac. The agent reads the screen as a
semantic tree, taps and types by label, screenshots, and hot reloads after
edits. Location, permissions, the camera, the network and the signed-in user
are all mockable, so unhappy paths are one line away. Packages that need real
hardware are repaired with small adapters; a catalogue of ready-made ones
lives in [adapters/](adapters/INDEX.md). The whole workflow is taught to the
agent by the previewing-mobile-apps skill, which `mobai-dev setup` installs
from inside the binary, so it always matches the CLI version.

### 2. Build apps on GitHub Actions (free)

A sandbox has no Xcode, so iOS builds run on a macOS runner in CI, driven by
the embedded [ios-builder](https://github.com/MobAI-App/ios-builder) engine.
GitHub Actions is the default: the first `mobai-dev build --ios` writes the
workflow file and asks for one commit; after that it dispatches the build and
hands the agent the artifact. Signed builds need one extra one-time step on
your machine: your certificate and provisioning profile go into the repo's
secrets, and the desktop app's remote device wizard shows exactly how. Android
builds run right in the sandbox when the Android toolchain is present.

Codemagic and Bitrise work too, with `--provider codemagic` or
`--provider bitrise` (or `"provider"` in `builder.json`). They build the
same pushed snapshot from your GitHub repository. One-time setup: create the
app in the provider and connect it to the repository, run `mobai-dev build
init --provider <provider> --app-id <id> --branch <branch>` (local, no
network, fine from the sandbox), commit the `codemagic.yaml` or `bitrise.yml`
plus `.builder/ci/runner.sh` it writes to that branch, and give the sandbox
the token as `CODEMAGIC_API_TOKEN` or `BITRISE_API_TOKEN`. Signed
builds need `IOS_CERTIFICATE`, `IOS_CERTIFICATE_PASSWORD` and
`IOS_PROVISIONING_PROFILE` in the provider's secret store (Codemagic: the
`builder` environment group; Bitrise: the project's Secrets). Guides:
[provider setup](https://github.com/MobAI-App/ios-builder/blob/main/docs/provider-setup.md),
[signing and MobAI secrets](https://github.com/MobAI-App/ios-builder/blob/main/docs/provider-secrets.md).

### 3. Give the agent a simulator (free)

`mobai-dev sim start` (add `--provider codemagic` or `bitrise` to run it there;
the run publishes with `MOBAI_API_KEY` from that provider's secrets) builds the project and attaches an iOS simulator
running it to your account, on a GitHub Actions macOS runner. The agent
drives it like any MobAI device, and you can watch and take over from the
MobAI app.

### 4. Drive your physical phone (free allowance, then Pro)

With the one-time phone setup done, the agent reaches your iPhone from the
sandbox over your tailnet: it can install the app it just built, launch it,
tap, type, scroll, screenshot, and run UI tests, almost as if the phone were
plugged into the sandbox over USB. A metered free allowance is included;
sustained use needs Pro.

## Set up your sandbox

One setup command for every platform. The script installs the tools and the
agent skills, and reads nothing it does not have to: with `MOBAI_API_KEY`,
`MOBAI_ACCOUNT_EMAIL` or `MOBAI_TAILSCALE_KEY` in the environment the agent
uses them, and for whatever is missing it asks you in the session (an emailed
sign-in code, a Tailscale login link).

It talks to your MobAI account: an API key from the [MobAI](https://mobai.run)
desktop app, or a sign-in from the session with an emailed code, which creates
the account when the email is new. The desktop app is needed only for your
own phone.

### The prebuilt environment image

`ghcr.io/mobai-app/mobai-dev` is the whole environment, installed and waiting
for your app: the Swift toolchain, Flutter, Node, the three preview engines,
the adapters catalogue, mobai-dev with its skills, and tailscale, on Ubuntu
24.04 as the `ubuntu` user. It is tagged by mobai-dev version
(`1.3.4`, `latest`); the toolchain versions are image labels. Nothing in it is
yours: the account, the tailnet, secrets and Apple's fonts are set up at first
start, the same as with the script. Where it fits:

- **Cursor cloud agents**: `FROM` it in `.cursor/Dockerfile`, see the Cursor
  section below.
- **Devcontainers** (Claude Code, GitHub Codespaces, VS Code):
  [integrations/devcontainer/devcontainer.json](integrations/devcontainer/devcontainer.json)
  uses it as the image and adds Claude Code through Anthropic's own feature.
- **Floo sandboxes**: [integrations/floo/sandbox.py](integrations/floo/sandbox.py)
  starts one on the image and runs your command in it, see the Floo section
  below.
- **Codex Cloud and Claude Code on the web** take no custom image; use the
  setup script there.
- **Anything that runs a container**: `docker run -it ghcr.io/mobai-app/mobai-dev:1.3.4`.

The image is built by [.github/workflows/image.yml](.github/workflows/image.yml)
from [docker/Dockerfile](docker/Dockerfile).

<details>
<summary><b>Claude Code</b></summary>

In the repo settings, set the environment setup command to:

```bash
curl -fsSL https://mobai.run/cloud/install.sh | sh
```

Claude Code's environment variables are visible to everyone in the environment
and are not available while the setup command runs, so nothing secret goes
there. The script only installs tools; you connect inside the chat instead,
by approving a Tailscale login link and an emailed code. The one variable
worth setting is plain and not a secret:

```
MOBAI_ACCOUNT_EMAIL=<your mobai account email>
```

The sandbox filters outbound traffic. The simplest option is to allow full
internet access for the environment; if you prefer an allowlist, these are
the hosts we know about (your project's own tooling may need more):

```
mobai.run
*.mobai.run
tailscale.com
*.tailscale.com
controlplane.tailscale.com
pkgs.tailscale.com
github.com
*.githubusercontent.com
registry.npmjs.org
deviceboxhq.com
gs.apple.com
pdomnyovfhqsjhgtixub.supabase.co
```

</details>

<details>
<summary><b>Cursor</b></summary>

Cursor builds its cloud environment from a Dockerfile in your repository, so
the fastest path is the prebuilt image: copy
[integrations/cursor/Dockerfile](integrations/cursor/Dockerfile) and
[integrations/cursor/environment.json](integrations/cursor/environment.json)
into your repository's `.cursor/` directory and commit them to the default
branch. The Dockerfile is one line, `FROM ghcr.io/mobai-app/mobai-dev:1.3.4`,
and the environment file sets the install and start commands below.

The files alone change nothing until Cursor has built them. In the Cloud
Agents dashboard:

1. Create a new environment and select the repository.
2. Click **Skip & Save** (not the agent setup, which installs onto Cursor's
   stock Ubuntu and ignores the Dockerfile).
3. Open the environment and click **Trigger New Build**, with **Draft build**
   off. Cursor pulls the image, runs the install command and saves the
   result.
4. Agents started after that build run in the image. In one,
   `echo $FLUTTER_ROOT` prints `/opt/flutter`; empty means the agent is still
   on the stock image.

Without the image, in `.cursor/environment.json` set the install command to:

```bash
curl -fsSL https://mobai.run/cloud/install.sh | sh
```

Either way, add these as secrets in the Cursor dashboard, under Cloud Agents,
Secrets tab. Scope them to the environment above so only its agents get them;
Cursor hands each one to the agent as an environment variable:

```
MOBAI_API_KEY=<your mobai API key>
MOBAI_TAILSCALE_KEY=<tailscale ephemeral auth key>
MOBAI_ACCOUNT_EMAIL=<your mobai account email>
```

To ship to TestFlight or the App Store from the agent, add the App Store
Connect key the same way: `ASC_ISSUER_ID`, `ASC_KEY_ID` and `ASC_PRIVATE_KEY`.

Cursor allows all traffic by default, which is the simplest thing to keep.
If you turned filtering on, allow the hosts listed in the Claude Code
section, and expect that list to grow: your project's own tooling may need
more.

</details>

<details>
<summary><b>Codex</b></summary>

In the environment settings, set the setup script to:

```bash
curl -fsSL https://mobai.run/cloud/install.sh | sh
```

and put `MOBAI_API_KEY=<your mobai API key>` in the environment's secrets, or
let the agent sign in from the session with an emailed code (free; it creates
the account when the email is new). `MOBAI_TAILSCALE_KEY` is optional the same
way: without it the agent asks you to approve a Tailscale login link.

Codex filters outbound traffic as well: the simplest option is full internet
access, otherwise allow the hosts from the Claude Code section, and expect the
list to be incomplete for your project's own tooling.

Codex's sandbox currently blocks the connection a tailnet join needs. The
script installs Tailscale and tries anyway, and the agent is told why the join
fails, so nothing needs re-pasting the day Codex allows it. Previews, builds
and simulators all work; driving a physical phone does not, yet. Use Claude
Code or Cursor when the phone is the point.

</details>

<details>
<summary><b>Grok bot</b></summary>

Grok has no setup command field. Paste the same setup command into the
chat and the bot runs it in its sandbox:

```bash
curl -fsSL https://mobai.run/cloud/install.sh | sh
```

No environment variables needed. The agent signs in from the chat with an
emailed code.

</details>

<details>
<summary><b>Floo</b></summary>

[Floo](https://getfloo.com) runs isolated sandboxes through its API, so
there is no dashboard environment to configure: a small program creates
the sandbox on the prebuilt image, runs the same install and start
commands as the Cursor integration, and then runs your command in it.
[integrations/floo/sandbox.py](integrations/floo/sandbox.py) is that
program:

```bash
pip install floo-sandbox
export FLOO_API_KEY=<your Floo API key>
python integrations/floo/sandbox.py -- mobai-dev --help
```

Set `MOBAI_API_KEY`, `MOBAI_TAILSCALE_KEY` and `MOBAI_ACCOUNT_EMAIL` in
your environment and the script passes them into the sandbox, along with
the App Store Connect key (`ASC_ISSUER_ID`, `ASC_KEY_ID`,
`ASC_PRIVATE_KEY`) when you set it. For whatever is missing the agent
signs in from the session with an emailed code, the same as everywhere
else. `FLOO_API_KEY` itself stays on your machine.

</details>

## First session

Just ask the agent. The sandbox setup already taught it what mobai-dev is, so
open a session in your project and say something like:

> Set up the mobai preview for this project and show me the main screen.

The agent runs setup, installs the engine, starts the preview and comes back
with a screenshot. From there you ask for things across the whole toolchain:
show the paywall in dark mode, build the app, run it on a simulator, install
it on my phone and tap through onboarding there.

## Reaching your phone from a sandbox

Driving a physical device goes over your own tailnet, and the phone side is a
one-time setup: connect the iPhone to the MobAI app and run its remote device
wizard, which pairs the phone and puts it on the tailnet. Details are in the
[cloud agents docs](https://mobai.run/docs/cloud-agents/).

A signed build can also go onto the phone without the bridge: `mobai-dev ota
App.ipa` serves it over your tailnet with a real certificate and prints the
link to open on the phone. It checks the provisioning profile against your
onboarded phones first, and names the one Tailscale setting that is missing
(Serve approval, HTTPS certificates) when there is one. Install only; driving
the app still needs the bridge.

## Signing

Optional. With signing configured, a session can sign the apps it builds and
keep your device ready on its own. The remote device wizard shows the exact
steps: a wildcard provisioning profile and an exported certificate,
base64-encoded into two environment secrets. A phone set up with a free Apple
ID needs reconnecting weekly; a paid Apple Developer account lasts a year.

Without any of that, the agent can sign a build with your Apple ID from the
sandbox: `mobai-dev sign` runs in the background, asks you through the agent
for the two-factor code when Apple wants one, and hands back an IPA for your
phone. A free Apple ID works; its profile lasts seven days and covers three
apps. The credentials are two sandbox secrets, `APPLE_ID` and
`APPLE_ID_PASSWORD`; the agent asks you to set them, never for the password
itself.

## Publishing

The agent can take a build to TestFlight or to App Review from the sandbox.
The upload and the submission go through the App Store Connect API, so no
Mac, Transporter or altool is involved; the CI runner only builds and signs.

It needs an App Store Connect API key (App Store Connect > Users and Access >
Integrations, a team key with role App Manager or Admin), never your Apple
ID password. Set `ASC_ISSUER_ID`, `ASC_KEY_ID` and `ASC_PRIVATE_KEY` (or
`ASC_KEY_PATH`) as sandbox secrets, or store the key once:

```sh
mobai-dev asc login --issuer-id <id> --key-id <id> --key ./AuthKey_XXXX.p8
```

Store signing is provisioned once, without the developer portal: the bundle
ID, an Apple Distribution certificate from a key generated in the sandbox,
the App Store profile, the four `IOS_*_STORE` repository secrets, and a
`store` profile in `builder.json`. It creates resources in your Apple
account, so the agent asks before running it:

```sh
mobai-dev signing setup --distribution store --yes
```

Then every build is one command:

```sh
mobai-dev release --profile store --group "Beta Testers" --notes "What to test"
mobai-dev release --profile store --app-store --release after-approval
```

It picks the next build number from App Store Connect, builds on your CI
provider, checks the IPA, uploads it, waits for processing, answers export
compliance, and adds the build to the TestFlight groups (created when
missing) or submits the version for review. The pieces are separate verbs
too: `mobai-dev upload --wait`, `mobai-dev submit --testflight`,
`mobai-dev submit --app-store`, and `mobai-dev asc` for apps, builds, groups,
testers and the team. `mobai-dev build --ios --profile <name>` builds with any
`builder.json` profile.

The `releasing-to-app-store` skill installed beside the binary carries the
rest: the pre-submission checklist App Review actually rejects on, what each
App Store Connect status means, and how to read and answer a rejection. The
listing itself (description, screenshots, pricing, privacy answers) stays
yours to finish in App Store Connect.

The flows are the ones in [ios-builder](https://github.com/MobAI-App/ios-builder),
used as a library; its README documents the profiles, signing sets and the
`builder.json` schema in full.

## Issues

This is the tracker for the CLI and all the preview engines. Paste the JSON
diagnostic the tool printed; it is designed to carry everything a report
needs.

## Licensing

The source in this repository is MIT, in [LICENSE](LICENSE). The CLI binaries
and engine archives ship on this repository's
[Releases page](https://github.com/MobAI-App/mobai-dev/releases), are free to
download and run, and are covered by [LICENSE-BINARY.md](LICENSE-BINARY.md),
which also travels with every release as an asset.
