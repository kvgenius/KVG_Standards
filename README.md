# KVG_Standards

Source of truth for how kvgenius app repos build, release, and theme
themselves — so that "the standard" lives in one place and repos pull from
it, instead of each repo growing its own copy that quietly drifts.

See **[`REPO_SCOPE.md`](REPO_SCOPE.md)** for which standards apply to which
active app repo, plus historical per-repo audit findings.

## What lives here

- **`.github/workflows/`** — reusable (`workflow_call`) build+release
  workflows. Repos don't copy these; they call them by tag
  (`uses: kvgenius/KVG_Standards/.github/workflows/<name>.yml@main`).
- **`templates/`** — small per-repo entry-point workflows that *do* get
  copied in (GitHub requires `workflow_dispatch` triggers to live in the
  calling repo — see comments in each template for why). These are
  intentionally thin; all the real logic lives in `.github/workflows/`.
- **`.claude/skills/app-standards/`** — a Claude Code skill encoding these
  conventions, so a new app repo (or an audit of an existing one) picks
  them up automatically. See its `SKILL.md` for what it checks.

## Games (Godot)

Godot game repos are a distinct category from the desktop-GUI-app stacks
below — release/CI and update-check are covered, theming and icon
generation are not yet. See [`game-repos.md`](game-repos.md) for the full
breakdown. Reference: [kvgenius/airport](https://github.com/kvgenius/airport).

## Static sites (directory engine)

Websites generated from data, built with the private
[`directory-engine`](https://github.com/kvgenius/directory-engine) Go generator, are a
category of their own: an engine repo plus one thin repo per niche site. See
[`static-sites.md`](static-sites.md) for the rules, including the per-niche theming
decision and the not-yet-standardized build/publish step.

## Cloudflare Workers

A Worker that deploys with wrangler (for example an MCP server for Claude) is a category
of its own: no release artifact, merging to `main` is the release. See
[`cloudflare-workers.md`](cloudflare-workers.md) for what lives where (secrets stay in
Cloudflare) and the pipeline. Reference: [kvgenius/RecipeConnector](https://github.com/kvgenius/RecipeConnector).

## .NET / Avalonia desktop apps

C# desktop apps built on Avalonia (Windows + Linux) are a category of their own: packaged and
self-updating through Velopack, themed with VisualAssault's Avalonia package, with a shared
SQLite-location helper. See [`dotnet-avalonia.md`](dotnet-avalonia.md) for the rules and
`release-avalonia.yml` / `ci-dotnet.yml` below. First consumer:
[kvgenius/KVGuzzler](https://github.com/kvgenius/KVGuzzler).

## Theming

Theme source of truth is [VisualAssault](https://github.com/kvgenius/VisualAssault)
(CSS, Tkinter, Flet, Angular, and Avalonia packages, deterministically generated from
`themes/THEMES.md`). Consumers must pin to a released tag
(`@vX.Y.Z`), never `@main` — see `themes-versioning.md`.

## Licensing

Default license for every active repo is **AGPL-3.0**, checked against that
repo's actual dependencies case by case (permissive/LGPL/GPL-or-later
dependencies are fine; anything more restrictive is a real blocker) — see
`licensing.md`.

## Windows installer

Any Windows build produced by `release-python-gui.yml`, `release-go-gui.yml`,
or `release-flet.yml` also gets wrapped into a proper `Setup.exe` installer
(Start Menu shortcut, optional desktop icon, uninstaller registered in Add/
Remove Programs) via the
[`windows-installer`](.github/actions/windows-installer) composite action —
a shared Inno Setup script templated per app. The release still includes the
plain portable exe/zip too; the installer is an additional download, not a
replacement. Because these are reusable `workflow_call` workflows called by
tag, every current and future consumer of the three workflows above picks
this up automatically on its next release — no per-repo change needed.
Electron apps already get a real installer from `electron-builder`
(`release-electron.yml`), and Avalonia apps from Velopack
(`release-avalonia.yml`), so this doesn't apply there; Godot
(`release-godot.yml`) and the Stream Deck plugin workflow are excluded too —
see `REPO_SCOPE.md` for why.

Two workflow-level inputs (`windows_installer_scope`, defaulting to
`perMachine`; `windows_installer_preserve_paths`, defaulting to none) pass
straight through to the `windows-installer` action's `install_scope`/
`preserve_paths` — see gameshell-deploy's `auto-release.yml`/`cut-release.yml`
for the one case so far that needs them: an app that self-updates by
rewriting its own install directory at runtime needs a `perUser` install
(no admin elevation, so the unelevated running process can actually write
there), and `preserve_paths` protects any operator-data directory the app
ships a seed copy of (games/) from being clobbered on every reinstall.



## Debian package (.deb)

A Python app that also runs on Debian/Ubuntu servers, or a headless scripts-and-systemd tool (no GUI), ships a
`.deb` next to its other release assets, built by `release-deb.yml` from the **same source files, commit and tag**
as the rest of the release, with a smoke test that installs it and checks it reports the tag's version, so it
cannot drift from the app. See [`deb-packaging.md`](deb-packaging.md). A headless **Node** service ships the same way
as one self-contained program (its own Node runtime, built with Node's single-executable feature) in an `amd64` `.deb`
with systemd units, plus an optional Windows `.exe` zip; see [`node-service-deb.md`](node-service-deb.md). A headless
**Go** service ships as one static binary in an `amd64` `.deb`; see [`go-service-deb.md`](go-service-deb.md), which also
sets the rules for the one internet-facing service allowed on a box, its remote MCP gateway.

## Holocron deploy

An app that runs on the Holocron (the house server) is deployed from GitHub Actions by the reusable
[`deploy-holocron.yml`](.github/workflows/deploy-holocron.yml), through **one self-hosted runner on the box**
(label `holocron`) that connects outward only: no SSH from GitHub, no inbound port. Three types: `deb`, `docker`,
`script`. Only the deploy job runs on the box, in the protected environment `holocron`, only for a push to the default branch
(or a `workflow_run` of a successful push run on it) on the repo itself (never for pull requests, forks, tags, releases
or manual runs), and it can use just three allowlisted root helpers (no docker access for the runner). It health-checks and
fails loudly. See [`holocron-deploy.md`](holocron-deploy.md) for the contract with the box, the security rules, the
inputs and caller examples. The runner is registered once at org level (`kvgenius`, runner group `holocron`).

## Holocron auto-install (superseded)

**Superseded by Holocron deploy above**, kept for apps not yet migrated. An app that runs on the Holocron (the house server) and ships a server `.deb` can opt in to installing its own
releases: the box polls GitHub over outbound HTTPS, verifies the new `.deb`, installs it, health-checks it and rolls
back on failure, with nothing inbound and no CI access into the house. Opt-in takes two keys (a manifest on the
release and a line in the box's own config). See [`holocron-auto-install.md`](holocron-auto-install.md),
`release-holocron-manifest.yml` and [`packages/holocron/holocron-updater`](packages/holocron/holocron-updater).
Manual `apt install` stays the default.

## Update-check

Self-update (check GitHub Releases, download, replace the running build —
the whole staged release package, not just the binary, so an app that
ships scripts/templates/etc. alongside its executable doesn't drift out of
sync with them) is a shared component too, not something each app
reinvents:
[`packages/python/kvg_updater`](packages/python/kvg_updater) (PyInstaller
apps) and [`packages/go/kvgupdate`](packages/go/kvgupdate) (Wails/Go apps). The Holocron's own
installer of opted-in server `.deb` releases is a separate box-side package,
[`packages/holocron/holocron-updater`](packages/holocron/holocron-updater) (see Holocron auto-install above).
Electron apps use `electron-updater` directly (see Sweeper's
`src/main/main.ts`) — no KVG_Standards package needed there — and Avalonia/.NET
apps use Velopack directly the same way (wiring in `dotnet-avalonia.md`). Consumers pin
to a released tag, never `@main` — see `update-check-versioning.md`.

## SQLite database location

Any app storing its own data in SQLite should let the user relocate that
file (for backup/syncing), not hardcode a fixed path:
[`packages/python/kvg_dblocation`](packages/python/kvg_dblocation) for
Python apps. Electron apps follow Sweeper's `src/main/dbLocation.ts`
directly as the reference pattern. Avalonia/.NET apps vendor
[`packages/dotnet/KvgDbLocation`](packages/dotnet/KvgDbLocation) (one source file, from a tag). The Settings UI should also show the
current database file size, formatted in whichever unit (KB/MB/GB) fits
its size — see `db-location-versioning.md`.

## Secrets

Secrets never go in the repo or its history; tracked config holds only their names. Keys a user
enters in an app are stored encrypted with the OS secret store, in a file of their own and never in
the relocatable SQLite database, and are write-only in the UI. See [`secrets.md`](secrets.md).

## Fork pull request workflows

Every repo and the organization requires approval before workflows run for fork pull requests from all external contributors. Private repos can't be set (GitHub rejects it). See [`fork-pr-approval.md`](fork-pr-approval.md).

## Agent Board handoffs

Every in-scope app repo's `CLAUDE.md` carries a managed block telling agents (cloud sessions
included) to read their repo's lane on the Shipwatch Agent Board and post a handoff through the
kvg-mcp-gateway `board_*` tools. A workflow here opens the PRs that add and refresh it. See
[`agent-board.md`](agent-board.md); the repo list is [`agent-board-repos.txt`](agent-board-repos.txt).

## Electron application menu

Electron apps replace the noisy default menu bar (File/Edit/View/Window/Help,
full of items that don't apply to a single-window, non-document app) with an
explicit template keeping only View (dev tools gated behind
`!app.isPackaged`, zoom, fullscreen) and Help (repo link, issues link,
version) — plus a right-click context menu so dropping the Edit menu doesn't
lose Cut/Copy/Paste/Select All. [kvgenius/RolePlaymate](https://github.com/kvgenius/RolePlaymate)
(`src/main/main.ts`) is the reference implementation;
[kvgenius/Bracketeer](https://github.com/kvgenius/Bracketeer) (`src/main/menu.ts`)
is a smaller second example. See `electron-menu.md`.

## Logo & branding

Every new app repo checks in a source logo (`assets/logo.png`) and generates
every other size/format from it via a one-off `scripts/generate-icons.*`
script — README header, in-app window/taskbar icon, in-app UI usage, and the
packaged binary/installer icon. See the `app-standards` skill's "Logo &
branding" checklist for the full per-surface breakdown. Sweeper
(`scripts/generate-icons.js`, Electron/sharp) and KVGrainy
(`scripts/generate_icons.py`, PyInstaller/Pillow) are the reference
implementations; `release-python-gui.yml`'s `icon_path` input embeds the
generated icon into PyInstaller-built executables.

## Web app identity

Apps that serve a web page (hub, dashboard, game lobby, including headless builds and Electron web modes) ship an
`apple-touch-icon`, a web manifest, a favicon and the iOS meta tags, generated from `assets/logo.png` and served
without sign-in. See [`web-app-identity.md`](web-app-identity.md), which also holds the 2026-11-29 audit of which
apps are missing it.

## Release notes

Every `release-*.yml` build variant prepends install instructions to the
release body (`softprops/action-gh-release`'s `body:` +
`generate_release_notes: true` puts them ahead of the auto-generated
changelog; `release-electron.yml` patches them on afterward since
electron-builder self-publishes). Not retroactive — only releases cut after
a repo picks up the updated workflow get it. See the `app-standards`
skill's "Release notes" section.

## Per-repo TODO.md

Every active app repo gets a `TODO.md` at its root (`templates/TODO.md`) —
its own backlog of future features and fixes, separate from
`REPO_SCOPE.md`'s standards-compliance tracking.

## 1.0 readiness

Version numbers can't tell you whether an app is ready for `1.0` —
`auto-release.yml` bumps on every push, and a single `feat!:` commit jumps
the major. [`app-1-0-readiness.md`](app-1-0-readiness.md) defines the bar
instead: twelve pass/fail gates (seven computed from the repo and GitHub,
five attested in a per-app `READINESS.md` copied from
`templates/READINESS.md`), and five verdicts the audit reports per app
(`PRE-1.0`, `READY-FOR-1.0`, `OK-1.0`, `PREMATURE-1.0`, `N/A`). First
evaluation results are in `REPO_SCOPE.md`.

## Release workflow catalog

| Workflow | For | Used by |
|---|---|---|
| `release-python-gui.yml` | PyInstaller-packaged Python GUI apps; optional `test_command` | KVGrainy, KVGroove, kvg_converter |
| `release-deb.yml` | A `.deb` for a standard-library-only Python app, or for a scripts-and-systemd package (file map, conffiles, maintainer scripts), built from the same files, commit and tag as its other release builds (add after the build job, or straight after the tag job in a package-only repo); see [`deb-packaging.md`](deb-packaging.md) | SoSmartButNeverPunctual, Netwatch |
| `release-node-deb.yml` | A headless Node service as one self-contained program (Node SEA, own runtime) in an `amd64` `.deb` with systemd units, plus an optional Windows `.exe` zip, built from the app's own bundle, same commit and tag as its other release builds; see [`node-service-deb.md`](node-service-deb.md) | FileShuttle (hub/worker server; to be wired) |
| `release-go-deb.yml` | A headless Go service as one static binary in an `amd64` `.deb` with its systemd unit, conffiles and maintainer scripts, version baked in with `-ldflags -X`, tests run first, install/remove/purge smoke test; see [`go-service-deb.md`](go-service-deb.md) | kvg-mcp-gateway |
| `deploy-holocron.yml` | Deploys an app onto the Holocron from GitHub Actions through the one self-hosted runner (`runs-on: [self-hosted, holocron]`, outward connection only): `type` `deb`, `docker` or `script`, build job on GitHub-hosted, deploy job on the box through three allowlisted root helpers, never docker as the runner, per-app concurrency, health check that fails the job; runs only for a push to the default branch, in environment `holocron`; see [`holocron-deploy.md`](holocron-deploy.md) | none yet |
| `release-holocron-manifest.yml` | **Superseded** by `deploy-holocron.yml`. Opt-in step after a deb job: attaches `<deb>.sha256` and `holocron.json` (package, version, sha256, loopback health check, units, snapshot paths) to the release, so the Holocron's updater can install it; see [`holocron-auto-install.md`](holocron-auto-install.md) | none yet |
| `release-go-gui.yml` | Wails (Go) desktop apps; optional `test_command`; optional `platforms` (default `windows,linux,macos`) to skip a platform, e.g. `windows,linux` | gameshell-deploy (gui/) |
| `release-electron.yml` | Electron desktop apps; `app_dir` for an app in a subfolder, `skip_release_notes` when sharing a release with a plugin, optional `test_command` | sweeper, Shipwatch (app/) |
| `release-flet.yml` | Flet desktop apps; optional `test_command` | kvgenius |
| `release-streamdeck.yml` | Elgato Stream Deck plugins (plain Node.js, no compiler); optional `test_command` | kvgauge |
| `release-avalonia.yml` | Avalonia (.NET) desktop apps, packaged with Velopack: Windows `Setup.exe`, Linux AppImage; optional `test_path` | KVGuzzler |
| `ci-dotnet.yml` | .NET build gate (`-warnaserror`); optional `run_tests: true` | KVGuzzler |
| `release-godot.yml` | Godot desktop games (GDScript only, no C#/.NET); optional `test_command` | airport |
| `ci-go.yml` | Go build+vet gate (library, web app or generator); optional `run_tests: true` also runs `go test ./...` | gameshell-framework, card-judge, timeline-trivia, directory-engine |
| `release-claude-plugin.yml` | Claude Code plugins and mods (no build artifact; validate, test, release with install commands) | Shipwatch |
| `ci-claude-plugin.yml` | Claude Code plugin validate+test gate | Shipwatch |
| `release-python-mcp.yml` | uv Python packages with no GUI (MCP servers, CLIs): lint, test, `uv build`, wheel+sdist release; see [`python-mcp-servers.md`](python-mcp-servers.md) | ColorBookForge |
| `ci-python.yml` | uv Python lint (ruff) + pytest gate; the `os` input accepts GitHub-hosted labels only (`self-hosted` is refused) | ColorBookForge |
| `deploy-cloudflare-worker.yml` | Cloudflare Worker: typecheck+test on PRs, then `wrangler deploy` on push to `main` (no release artifact) | RecipeConnector |

Claude Code plugins and mods have their own category: see [`claude-plugins.md`](claude-plugins.md).

There's no `release-go-binary.yml`/similar for plain CLI-only Go apps in
this catalog on purpose: `card-judge` and `timeline-trivia` are Go *web
apps* deployed by [gameshell-deploy](https://github.com/kvgenius/gameshell-deploy)
via DigitalOcean App Platform's own GitHub integration (it builds their
`Dockerfile` directly on push) — they have no GitHub-Release-binary release
step at all, just the CI gate above. `gameshell-framework` is a Go
*library*; its "release" is a bare semver tag for `go.mod` pinning
(`templates/cut-tag.yml`), no build artifact either.

## Release triggers: both, always

Every repo with a `release-*.yml` pipeline gets **both**:

- **`templates/auto-release.yml`** — fires on every push to `main`.
  Conventional-commit-driven version bump (`mathieudutour/github-tag-action`),
  no manual step. This is the default, always-on path.
- **`templates/cut-release.yml`** — `workflow_dispatch` with an explicit
  version, for when you want a specific number instead of whatever the
  auto-bump would produce.

Both call the same `release-*.yml` build variant; they just get the version
number differently. Don't ship a repo with only one of the two.

A Claude Code plugin that also ships a companion Electron app from `app/` uses
`templates/auto-release-plugin-app.yml` and `templates/cut-release-plugin-app.yml`
instead: the plugin job always runs, the app job only when the app or its shared code
changed, both under one tag and one release. See `claude-plugins.md`.

## Tests run at release

**A repo that has automated tests must pass `test_command` (or `test_path` for Avalonia) to its release
workflow**, so a release never ships from a commit whose tests fail. The step runs on every OS in the
build matrix, before anything is built or published. It is opt-in with an empty default: the workflows are
called at `@main` by many repos, and a default-on step would break every caller that has no tests.
A repo with no tests yet says so in its `TODO.md`.

```yaml
    with:
      version: ${{ needs.version.outputs.new_tag }}
      test_command: npm test
```

`release-python-mcp.yml` and `release-claude-plugin.yml` always run their tests. `ci-go.yml` and
`ci-dotnet.yml` take `run_tests: true` for the PR gate; that is separate from the release step.

## Adding a new consumer repo

1. Pick the right release workflow from the table above (or note that none
   apply, like the Go-web-app case).
2. Copy **both** `templates/auto-release.yml` and `templates/cut-release.yml`
   into the repo's `.github/workflows/`, filling in the `TODO`s in each.
3. Copy `templates/VERSION_BUMP.md` to the repo root as `VERSION_BUMP.md` —
   the tracked way to force a release with no code change (edit + a dated
   entry) instead of an empty commit.
4. Copy `templates/TODO.md` to the repo root as `TODO.md` — that app's own
   feature/fix backlog.
5. Add the new repo to `REPO_SCOPE.md`'s scope matrix.
6. Add a pointer to KVG_Standards in the repo's `README.md` and/or
   `CLAUDE.md`, stating that it follows these standards — not just an
   incidental link buried in one topic's notes.
7. If it's an existing repo with a local release/build workflow already,
   remove that workflow — don't run both.
