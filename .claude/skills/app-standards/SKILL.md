---
name: app-standards
description: kvgenius app-repo conventions — theming (VisualAssault, pinned by tag), release/CI pipelines (KVG_Standards reusable workflows), Claude Code plugins/mods (version-less, marketplace-installed, validate+test CI), self-update (kvg_updater/kvgupdate, pinned by tag), licensing (AGPL-3.0 by default), SQLite database location (kvg_dblocation, pinned by tag), secrets (never committed, OS-encrypted for user-entered keys), tests run at release (`test_command`), Electron application menu (minimal View+Help, no File/Edit/Window), Cloudflare Workers/MCP connectors (deploy on push to main, secrets stay in Cloudflare), Avalonia/.NET desktop apps (Velopack release+update, vendored VisualAssault theme and KvgDbLocation), logo & branding, release notes, VERSION_BUMP.md, per-repo TODO.md, 1.0 readiness (pass/fail gates, PRE-1.0/READY-FOR-1.0/OK-1.0/PREMATURE-1.0 verdicts), and docs linking back to KVG_Standards. Use when scaffolding a new kvgenius app repo, or auditing/retrofitting an existing one for compliance with these standards.
---

# App standards

Source of truth: [kvgenius/KVG_Standards](https://github.com/kvgenius/KVG_Standards).
This skill is a checklist, not a copy of the standard — always defer to that
repo's current `README.md` / `themes-versioning.md` /
`update-check-versioning.md` / `licensing.md` / `db-location-versioning.md`
/ `electron-menu.md` / `secrets.md` / `game-repos.md` / `deb-packaging.md` / `node-service-deb.md` / `go-service-deb.md` / `holocron-auto-install.md` / `holocron-deploy.md` / `agent-board.md` / `.github/workflows/` over anything
cached here.

## Docs must point back here

Every consumer repo's `README.md` and/or `CLAUDE.md` must link to
[kvgenius/KVG_Standards](https://github.com/kvgenius/KVG_Standards) and state
that the repo follows it — not just scattered incidental links to one
specific doc (a `themes-versioning.md` link buried in a dependency note
doesn't count on its own). Someone reading the repo's own docs should be
able to tell it's a KVG_Standards consumer and know where to go for the
actual rules.
- **Violation to flag:** a consumer repo whose docs never mention
  KVG_Standards at all.
- **Violation to flag:** a consumer repo that only links to KVG_Standards
  in passing for a single topic (e.g. just the theming pin) without ever
  stating that it follows the standard as a whole.

## New tech stacks

Theming, release/CI, update-check, and licensing each cover a fixed list of
stacks today (Tkinter/Flet/Electron/Wails/CSS/Angular/Avalonia, PyInstaller/Wails/
Electron/Flet/Avalonia, etc.). If a new app needs a stack that isn't in one of these
checklists, **that's not something to solve locally in the app repo**:

1. Design the standard for that stack, following the shape of the existing
   pattern for its category (e.g. a new `packages/<lang>/<name>` for
   update-check, a new `release-*.yml` for release/CI, a new theming
   package alongside VisualAssault's existing ones).
2. **Ask the human to approve the design before implementing it.** This is
   a shared-API decision — every future repo on that stack inherits
   whatever gets decided here.
3. Once approved, add it to `kvgenius/KVG_Standards` itself (the package/
   workflow/template, plus a doc like `themes-versioning.md`/
   `update-check-versioning.md`/`licensing.md`), and update this skill so
   future audits and new repos pick it up automatically.
4. Only then wire it into the app repo that needed it.

A one-off implementation living only in the consumer app repo is exactly
the drift this whole standard exists to prevent — don't let "we'll
generalize it later" become permanent.

## Licensing

- Default license is **AGPL-3.0** for every active repo — copy an existing
  repo's `LICENSE` file rather than hand-typing it (they're all identical
  boilerplate).
- **Before assuming AGPL-3.0 is fine, check the repo's dependencies.**
  Permissive licenses (MIT/BSD/Apache-2.0/etc.) and LGPL are always
  compatible. GPL-2.0-**or-later** is compatible; plain GPL-2.0-only is
  **not** and blocks AGPL-3.0 for that repo. See `licensing.md` for how to
  actually check a dependency's declared license instead of guessing from
  its name or reputation.
- **Violation to flag:** a repo with no `LICENSE` file at all.
- **Violation to flag:** a repo whose dependencies are incompatible with its
  declared license (e.g. AGPL-3.0 declared, but something GPL-2.0-only or
  source-available/non-commercial is a dependency) — this needs a human
  decision (swap the dependency, or use a different license for that one
  repo), not a silent fix.

## Theming

- Theme source is [VisualAssault](https://github.com/kvgenius/VisualAssault).
  There should be exactly one theme dependency per repo, pinned to a tag.
- **Violation to flag:** a dependency on `@main` instead of `@vX.Y.Z`.
- **Violation to flag:** a dependency on anything other than VisualAssault
  for theming (e.g. the old `KVG_Themes`/`KVG_Themes_Flet` repos, or a
  hand-rolled theme file/struct that duplicates VisualAssault's palette
  instead of importing its package). Hand-copied palettes drift silently
  from the source of truth — flag even if the colors currently match.
  (`KVG_RGB` is not one of these — despite the name, it's an unrelated
  OpenRGB lighting-device controller, not a theme package. It's a normal
  VisualAssault CSS *consumer*, tracked like any other app repo.)
- Packages exist for CSS, Tkinter, Flet, Angular, and Avalonia (C#, **vendored from a tag**,
  see "Avalonia / .NET desktop apps" below). If a repo's stack
  isn't one of those, "vibe install" (see VisualAssault's README) is
  acceptable for prototypes but should not be treated as a real dependency
  in anything that gets a release pipeline.
- Godot games are a deliberate exception, not a gap to flag yet: no
  VisualAssault package exists for GDScript, so placeholder/no-theme is
  expected for now — see `game-repos.md`.

## Logo & branding

Every new app repo gets a logo checked in and wired into every surface a
user can see it, not just dropped into the README and forgotten.

- Source mark lives at `assets/logo.png` — a square (or squarable), high-res
  master. Everything else is generated from it by a one-off
  `scripts/generate-icons.*` script (Node+`sharp` for Electron repos,
  Python+Pillow for PyInstaller repos) — never hand-export each size
  separately, that's exactly the kind of copy drift this repo exists to
  prevent. See Sweeper's `scripts/generate-icons.js` (Electron/sharp
  reference) and KVGrainy's `scripts/generate_icons.py` (PyInstaller/Pillow
  reference) for the pattern: pad to square, then emit each size/format
  below from that one padded source.
- **Placement checklist — every surface below should exist, not just
  whichever one is easiest:**
  - **README** — logo image near the top of the file (`assets/logo.png` or
    a purpose-made hero crop), before the H1 title.
  - **In-app window/taskbar icon** — set at runtime so it shows while the
    app is running, independent of the packaged binary's own icon:
    Electron `BrowserWindow({ icon: ... })`, Tkinter
    `root.iconphoto(True, ...)`, Flet `page.window.icon`, Wails
    `options.App{ Icon: ... }`. Sweeper's `src/main/main.ts` and KVGrainy's
    `gui.py` (`setup_icon`) are the reference implementations for
    Electron/Tkinter respectively.
  - Avalonia: `Window.Icon` from an `AvaloniaResource` (window); `<ApplicationIcon>` and
    `release-avalonia.yml`'s `icon_ico`/`icon_png` inputs (installer, packaged exe, AppImage).
  - **In-app usage** — the logo shown somewhere in the app's own UI, next to
    the app name (Sweeper's sidebar, KVGrainy's header row next to the
    title/subtitle). Skip only if the app genuinely has no chrome to put it
    in.
  - **Packaged binary/installer icon** — the icon Explorer/Finder/the
    taskbar shows for the built artifact itself, before the app even
    launches: electron-builder's `build.icon` (from `build/icon.png`,
    auto-converted per platform), PyInstaller's `--icon` flag (`.ico` on
    Windows, `.icns` on macOS, unsupported on Linux — KVG_Standards'
    `release-python-gui.yml` takes this as the `icon_path` input), Wails'
    `wails.json` icon config.
  - **GitHub repo social preview** (optional, manual) — Settings → General
    → Social preview. Not scriptable via git; a human uploads it once. Skip
    for repos with no public-facing purpose.
- **Web page served?** Then the icon script also emits the web identity files: see "Web app identity" below.
- **Violation to flag:** a desktop GUI app/plugin repo with no
  `assets/logo.png` (or equivalent) at all.
- **Violation to flag:** a logo present in only one surface (e.g. README
  image but nothing wired into the app itself or the packaged binary) —
  that's an incomplete rollout, not a stylistic choice.
- **Violation to flag:** icon files hand-exported/hand-copied per size
  instead of generated from the one source mark by a checked-in script —
  same drift risk as a hand-rolled theme palette.

## Web app identity

Source of truth: [`web-app-identity.md`](https://github.com/kvgenius/KVG_Standards/blob/main/web-app-identity.md).
Applies to any app that serves a web page to a browser or phone (hub, dashboard, game lobby, headless build,
Electron web mode). Required, served without sign-in: opaque 180x180 `apple-touch-icon`, `manifest.webmanifest`
(192/512 + maskable), favicon, iOS meta tags (`apple-mobile-web-app-title`, `theme-color`, viewport), one app name,
all generated from `assets/logo.png` by the icon script, plus a test; after an icon change the home-screen
shortcut must be removed and re-added. Add it to the audit workflow's checks for any app that serves a page.
- **Violation to flag:** a web-serving app missing any of these (it counts against M1 in 1.0 readiness).
- **Not a violation:** desktop-only UIs and loopback-only helper servers: report `N/A, no web UI`.

## Release notes

Every `release-*.yml` build variant with a `softprops/action-gh-release` (or
equivalent) step prepends a short "## Installing" blurb to the release body
via `body:` + `generate_release_notes: true` (GitHub's API pre-pends `body`
to the auto-generated changelog, so both show up: install instructions on
top, changelog below). This isn't retroactive — it only applies to releases
cut after a repo's workflow is on the updated `release-*.yml`, existing
releases keep whatever notes they already had.
- **Violation to flag:** a `release-*.yml` variant whose publish step has
  `generate_release_notes: true` but no `body`.
- Electron is the odd one out: `electron-builder --publish always` uploads
  straight to the release with no `softprops/action-gh-release` step to
  hand a `body` to, so `release-electron.yml` patches the body onto the
  release electron-builder already created via a follow-up `gh api` PATCH
  job (`release-notes`, `needs: build`). Follow that pattern if a future
  stack's build tool similarly self-publishes instead of going through
  `softprops/action-gh-release`.

## Release / CI pipeline

First classify the repo — the shape of "release" differs by category:

| Category | Signal | What it needs |
|---|---|---|
| Go library | `go.mod` at root, no `main` package meant to run standalone, other repos import it | `templates/cut-tag.yml` only — bare semver tag, no build |
| Go web app | Has a `Dockerfile`, deployed via [gameshell-deploy](https://github.com/kvgenius/gameshell-deploy) / DigitalOcean App Platform | `templates/ci.yml` (build+vet) only. **No** GitHub-Release-binary workflow — deploy happens on push via DO's own GitHub integration, not a release artifact. If one exists, it's vestigial; remove it. |
| Desktop GUI app / plugin | Ships a binary/installer/plugin package end users download | **Both** `templates/auto-release.yml` (fires on every push to `main`) and `templates/cut-release.yml` (manual, explicit version) — see below. Calling the matching `release-*.yml` build variant (`release-python-gui.yml` for PyInstaller, `release-go-gui.yml` for Wails, `release-electron.yml` for Electron, `release-flet.yml` for Flet, `release-avalonia.yml` for Avalonia/.NET, `release-streamdeck.yml` for a Stream Deck plugin) |
| Godot game | GDScript project (no C#/.NET), ships a native desktop export end users download | Same as Desktop GUI app/plugin, calling `release-godot.yml` — see `game-repos.md` for the full breakdown (theming and icon generation are not yet covered for this category). |
| Claude Code plugin / mod | `.claude-plugin/plugin.json`; installed from the repo through a marketplace, no build artifact | **Both** `templates/auto-release.yml` and `templates/cut-release.yml` calling `release-claude-plugin.yml` (needs `plugin_name`), plus `templates/ci-claude-plugin.yml` as `ci.yml`. Omit `version` from the manifest and marketplace entry. Full rules: `claude-plugins.md`. With a companion Electron app in `app/`: the `*-plugin-app.yml` templates instead |
| Cloudflare Worker (MCP connector etc.) | `wrangler.toml`, deploys to Cloudflare; no downloadable artifact | **Neither** `auto-release.yml` nor `cut-release.yml`. `templates/deploy-cloudflare-worker.yml` as `ci.yml`, calling `deploy-cloudflare-worker.yml` (typecheck+test on PRs, `wrangler deploy` on push to `main`). Full rules: `cloudflare-workers.md` |
| Static site engine / niche site | `directory-engine` (Go generator, tag-only release) or a niche repo with `site.yaml` + listings, built by the engine, published not released | Engine: `templates/ci.yml` with `working_directory: .` and `run_tests: true`, plus `templates/cut-tag.yml`. Niche: no release pipeline; `directory-engine validate -strict` in CI. Full rules: `static-sites.md` |
| Node service shipped as a `.deb` | Headless Node server (hub/worker), no GUI, runs on Debian/Ubuntu and optionally Windows | The desktop job set plus a `node-deb` job in **both** `auto-release.yml` and `cut-release.yml` calling `release-node-deb.yml` (needs `package_name`, `command_name`, `description`, `build_command`, `bundle`), and a `publish: false` call in `ci.yml`. Full rules: `node-service-deb.md` |
| Go service shipped as a `.deb` | Headless Go server (`cmd/<name>`), no GUI, runs on the house server or another Debian/Ubuntu box | A `go-deb` job in **both** `auto-release.yml` and `cut-release.yml` calling `release-go-deb.yml` (needs `package_name`, `command_name`, `main_package`, `description`), plus `ci-go.yml` with `run_tests: true` and a `publish: false` call in `ci.yml`. Full rules, including the remote MCP gateway exception: `go-service-deb.md` |
| Python MCP server / headless uv package | `pyproject.toml` + `uv.lock`, console script, no GUI, no PyInstaller; users install from the tag with `uv tool install git+...` | **Both** `templates/auto-release.yml` and `templates/cut-release.yml` calling `release-python-mcp.yml` (needs `package_name`), `templates/VERSION_BUMP.md`, plus `templates/ci-python.yml` as `ci.yml`. Theming, logo, update-check, installer and menu are N/A. Full rules: `python-mcp-servers.md` |
| Anything else (CLI utility, plugin with its own distribution model, no code yet) | — | Don't force it into one of the above. This is the "New tech stacks" case above — ask the human before designing a new pattern. |

Desktop GUI apps/plugins get **both** release triggers, not one or the
other: `auto-release.yml` ships a release on every commit to `main` by
default (this is the org's actual expectation — don't default to
manual-only), and `cut-release.yml` stays available for a deliberately
chosen version number when you want one instead of the auto-bump.

Every repo with `auto-release.yml` also gets `templates/VERSION_BUMP.md`
copied in as `VERSION_BUMP.md` at the repo root. `auto-release.yml` bumps
on *every* push to `main` regardless of what changed, so when you need a
release with no real code change (e.g. to pick up an updated KVG_Standards
reusable workflow), editing this file and adding a dated one-line entry
gives a real, reviewable diff instead of an empty commit — see KVGrainy's
`VERSION_BUMP.md` for the reference implementation.

**Violations to flag:**
- A local copy of build/release logic that duplicates a `KVG_Standards`
  reusable workflow instead of calling it via `uses:`.
- A desktop GUI app/plugin repo with only `cut-release.yml` and no
  `auto-release.yml` (or vice versa) — it needs both.
- A hand-maintained `version_bump.sh` or other bespoke versioning script
  duplicating what `auto-release.yml`/`cut-release.yml` already do.
- Two repos independently reinventing the same script (e.g. a copy-pasted
  `version_bump.sh`) — that's exactly the drift this repo exists to stop;
  it belongs in `KVG_Standards` instead.
- A repo with `auto-release.yml` but no `VERSION_BUMP.md`, or empty
  `git commit --allow-empty` commits used to force a release instead of it.
- A repo that has automated tests but whose `auto-release.yml`/`cut-release.yml` don't pass `test_command`
  (or `test_path` for Avalonia) to the release workflow, so a release can ship from a commit whose tests
  fail. `test_command` is an opt-in input on `release-electron.yml`, `release-python-gui.yml`,
  `release-go-gui.yml`, `release-flet.yml`, `release-godot.yml` and `release-streamdeck.yml`; the other
  release workflows already test. **Not a violation:** a repo with no tests, if its `TODO.md` says so.
  See README's "Tests run at release".

## Claude Code plugins and mods

Source of truth: [`claude-plugins.md`](https://github.com/kvgenius/KVG_Standards/blob/main/claude-plugins.md).
A plugin is installed from its repo through a marketplace, so most app standards
don't apply (theming, installer, update-check, DB location, Electron items, logo
placement are N/A).

- **Layout**: `.claude-plugin/plugin.json`, a single-plugin `.claude-plugin/marketplace.json`
  (`source: "./"`), and for a mod `hooks/hooks.json` + `hooks/register.tsx` + pure
  logic files + `*.test.ts` (+ `types/index.d.ts` if it keeps `$.state`). README has an
  Install section with the `marketplace add` / `install` commands.
- **Versioning**: `version` is omitted from `plugin.json` and the marketplace entry, so
  the commit is the version and every push is an update. **Violation to flag:** a pinned
  `version` in a repo that has `auto-release.yml` (users would never see updates).
  `claude plugin validate`'s missing-`version` warning is expected; no `--strict`.
- **Release/CI**: both `auto-release.yml` and `cut-release.yml` calling
  `release-claude-plugin.yml`, `VERSION_BUMP.md`, and `ci.yml` calling
  `ci-claude-plugin.yml`. **Violation to flag:** a local copy of validate/test/release
  logic instead of the reusable workflows; `claude plugin tag` or `<name>--vX` tags.
- **Mod rules**: `$` is passed only to top-level functions in `register.tsx`; I/O is
  injected into other files; autonomous behavior (`$.prompt.submit`) is opt-in, capped,
  and any name interpolated into a prompt is allow-listed.
- **Also required as for any repo**: AGPL-3.0 `LICENSE`, `TODO.md`, and docs that state
  the repo follows KVG_Standards.
- **Companion app** (an Electron app in `app/` sharing code with the plugin): see "A plugin
  with a companion app" in `claude-plugins.md`. Releases use `templates/auto-release-plugin-app.yml`
  and `templates/cut-release-plugin-app.yml` (plugin job always; app job only when `app/` or shared
  code changed, calling `release-electron.yml` with `app_dir: app` and `skip_release_notes: true`).
  **Violation to flag:** a `package.json` at the repo root of a plugin repo, or a separate release
  tag for the app. The Electron items (theming, update-check, menu, logo) are audited against `app/`.

## Cloudflare Workers (MCP connectors)

Source of truth: [`cloudflare-workers.md`](https://github.com/kvgenius/KVG_Standards/blob/main/cloudflare-workers.md).
Reference repo: [kvgenius/RecipeConnector](https://github.com/kvgenius/RecipeConnector). No binary, so most
app standards don't apply (theming, logo placement, update-check, installer, Electron items, DB location,
release notes, 1.0 readiness). Merging to `main` is the release.

- **CI/deploy**: `ci.yml` calls `deploy-cloudflare-worker.yml`, triggers on `pull_request`, `push` to `main`
  and `workflow_dispatch`, passes `CLOUDFLARE_API_TOKEN` explicitly. **Violations to flag:** a local copy
  of the test/deploy logic, `secrets: inherit`, a deploy that can run on a pull request.
- **Secrets**: the Worker's own secrets live in Cloudflare (`wrangler secret put`); only `CLOUDFLARE_API_TOKEN`
  is in GitHub. **Violation to flag:** any secret value in the repo or in committed `.dev.vars`/`.env`.
- **No release pipeline**: **Violation to flag:** `auto-release.yml`, `cut-release.yml` or `VERSION_BUMP.md`
  in a Worker repo (nothing to release; `package.json` stays `private`).
- **Hygiene**: `package-lock.json` committed, no unused dependencies, `typecheck` and `test` scripts.
- **Docs**: README has a "Coming back to this later" section (what it is, how to change it, what lives where
  and what to do if each secret breaks) and, for an MCP server, says tool changes need the connector re-added.
- **Also required as for any repo**: AGPL-3.0 `LICENSE`, `TODO.md`, docs that state the repo follows KVG_Standards.

## Static sites (directory engine)

Source of truth: [`static-sites.md`](https://github.com/kvgenius/KVG_Standards/blob/main/static-sites.md).
Two shapes: the **engine** (`directory-engine`) and **niche** repos (config + listings +
`public/`, named after their content). Most app standards don't apply (installer,
update-check, Electron menu, DB location, logo script, release notes, 1.0 readiness).

- **Engine pinning**: a niche builds the engine at `@vX.Y.Z`. **Violation to flag:**
  `@latest`, or `@main` after the engine has cut its first tag (until then `@main` is the
  documented interim exception).
- **No generator logic in niche repos.** **Violation to flag:** copied templates/CSS/build
  scripts duplicating the engine.
- **CI**: engine calls `ci-go.yml` with `run_tests: true` and has `cut-tag.yml`; niche CI
  runs `directory-engine validate -strict` on PRs. **Violation to flag:** a niche with no
  validation gate, or a local copy of Go build/vet/test logic instead of `ci-go.yml`.
- **Theming** is the engine's visitor-selectable light/dark/neon themes (`theme.default`,
  `theme.choices`, optional per-theme colors), not a VisualAssault dependency (pending owner
  sign-off, see the doc). Don't flag a niche for lacking a VisualAssault dependency; do flag a hand-edited
  stylesheet that duplicates the engine's.
- **Hygiene**: featured listings are `rel="sponsored"` (engine-enforced); don't hand-edit
  `sitemap.xml`/`robots.txt`.
- **Also required as for any repo**: AGPL-3.0 `LICENSE`, `TODO.md`, and docs that state the
  repo follows KVG_Standards. A niche's dataset may need its own license note.
- **Not yet standardized**: the niche build/publish workflow (blocked on how a private engine
  is fetched in CI). Flag a repo-local deploy workflow as interim, not as a violation.

## Avalonia / .NET desktop apps

Source of truth: [`dotnet-avalonia.md`](https://github.com/kvgenius/KVG_Standards/blob/main/dotnet-avalonia.md).
Windows + Linux only (no macOS). Reference app: [kvgenius/KVGuzzler](https://github.com/kvgenius/KVGuzzler).

- **Theming**: VisualAssault's Avalonia package vendored from a release tag into
  `src/<App>/Themes/VisualAssault/` via `scripts/update-visual-assault-avalonia.sh <tag>`.
  **Violations to flag:** files without the `// Vendored-from: ... <tag>` header, hand-edited theme
  files, a pin to `main`, a hand-rolled palette.
- **Release/CI**: `auto-release.yml` **and** `cut-release.yml` calling `release-avalonia.yml`
  (Velopack: Windows `Setup.exe`, Linux AppImage), `ci.yml` calling `ci-dotnet.yml`, `VERSION_BUMP.md`.
  The app needs a direct `Velopack` NuGet reference. **Violations to flag:** a local copy of the
  packaging logic, the Inno `windows-installer` action used for an Avalonia app, a version taken from
  anywhere but Velopack, a private repo with self-update (the updater needs to read releases without a
  token).
- **Update-check**: Velopack used directly (like `electron-updater`): `VelopackApp.Build().Run()`
  first in `Main`, an `UpdateManager.IsInstalled` guard (`CheckForUpdatesAsync` throws otherwise),
  `GithubSource`. **Violations to flag:** a hand-rolled updater, a missing `VelopackApp.Build().Run()`,
  a desktop app with a release pipeline and no update check.
- **SQLite location**: `KvgDbLocation.cs` vendored via `scripts/update-kvg-dblocation.sh <tag>`; dev and
  packaged data folders separate, `InstanceLock`, missing-configured-path check, file size shown in
  Settings, `Microsoft.Data.Sqlite` in WAL mode with `ClearAllPools()` before relocating.
  **Violations to flag:** hardcoded database path, no size display, no instance lock, dev and packaged
  sharing a folder, a patched vendored copy.
- **Menu**: no menu bar; Help/About inside the window. **Violation to flag:** a File/Edit/Window-style
  menu bar with no stated reason, or DevTools enabled in release builds.
- **Versions**: current .NET LTS and current Avalonia major, checked at creation/audit time
  (`dotnet --list-sdks`, NuGet), never copied from a sibling repo. **Violation to flag:** more than one
  major behind.
- **Also required as for any repo**: AGPL-3.0 `LICENSE` (dependencies checked, `licensing.md` has the
  .NET recipe), `TODO.md`, docs that state the repo follows KVG_Standards.

## Windows installer

Applies to the same three stacks as `release-python-gui.yml`,
`release-go-gui.yml`, and `release-flet.yml` — any Windows build from those
workflows now also ships as a proper `Setup.exe` installer (Start Menu
shortcut, optional desktop icon, uninstaller in Add/Remove Programs), built
by the shared `windows-installer` composite action
(`.github/actions/windows-installer`) wrapping Inno Setup. The portable
exe/zip stays in the release too — the installer is additive.

- This is inherited automatically by every consumer of those three reusable
  workflows on their next release (they're called by tag, and the installer
  step lives inside the workflow) — **don't flag a repo as non-compliant
  just because it hasn't made a local change**; there's nothing for the app
  repo to do. Only flag it if the repo's own release notes/README claim "no
  installer, portable only" in a way that's now stale, or if it vendors a
  hand-rolled Windows installer/packaging script instead of relying on this.
- Electron apps are already compliant via `electron-builder`
  (`release-electron.yml`), and Avalonia apps via Velopack
  (`release-avalonia.yml`) — not a gap, don't flag.
- Godot (`release-godot.yml`) and the Stream Deck plugin workflow
  (`release-streamdeck.yml`) are deliberately out of scope, same as
  theming/icon-gen for Godot — see `game-repos.md`. Not a gap to flag.
- **Violation to flag:** a Python/PyInstaller, Wails, or Flet GUI repo with
  its own bespoke Windows installer/packaging script (Inno Setup, NSIS,
  WiX, or otherwise) instead of relying on the shared workflow step — same
  drift risk as a hand-rolled theme palette or a copy-pasted
  `version_bump.sh`.
- Two optional passthrough inputs, `windows_installer_scope` (default
  `perMachine`) and `windows_installer_preserve_paths` (default none), cover
  the one real per-repo variation: an app that self-updates by rewriting its
  own install directory at runtime needs `perUser` (installs under
  `%LOCALAPPDATA%\Programs`, no admin elevation — a `perMachine`/Program
  Files install isn't writable by the unelevated running process), and
  `preserve_paths` protects an operator-data directory the release also
  ships a seed copy of from being overwritten on every reinstall/update
  (gameshell-deploy sets `windows_installer_scope: perUser` and
  `windows_installer_preserve_paths: games` for exactly this reason — see
  its `auto-release.yml`/`cut-release.yml`). Don't flag a repo for setting
  these; do flag one that needed `perUser` semantics and instead worked
  around it with a bespoke installer script (the violation above).

## Debian package (.deb)

Applies to a Python app that should also install on Debian/Ubuntu machines (servers, Raspberry Pi) and whose
runtime is standard-library-only. Source of truth: [`deb-packaging.md`](https://github.com/kvgenius/KVG_Standards/blob/main/deb-packaging.md).

- A `deb` job calling `release-deb.yml` sits in **both** `auto-release.yml` and `cut-release.yml`, with
  `needs:` on the build job, so the package is built from the same commit and tag as the desktop build and is
  attached to the same release. `package_name`, `command_name`, `entry_point`, `install_files`,
  `description` and `version_file` are the app's own; `version_file` must match the desktop build's.
- The package contains the **repo's own files** (`install_files`). It must never be a second copy of the
  app, and the app must not carry a hand-maintained `debian/` or packaging copy of its code.
- The workflow's smoke test (install, run `<command> --version`, require the tag's version, remove) is the
  drift guard. Don't disable it or loosen it to hide a mismatch.
- **Violation to flag:** a repo that ships a `.deb` (or a hand-copied script for Debian) built outside
  `release-deb.yml`, or from a separate copy of the code.
- **Violation to flag:** a `.deb` job missing from only one of `auto-release.yml`/`cut-release.yml`.
- **Not a violation:** a repo with no `.deb` at all. It is optional; only apps that run on Debian machines
  need it. Apps with pip dependencies are out of scope: bring that design here first.

## Node service as a .deb

Applies to a headless Node service (a hub/worker server, no window) that should install on Debian/Ubuntu and
optionally run on Windows. Source of truth: [`node-service-deb.md`](https://github.com/kvgenius/KVG_Standards/blob/main/node-service-deb.md)
(extends `deb-packaging.md`). First consumer, not yet wired: FileShuttle's hub/worker server.

- A `node-deb` job calling `release-node-deb.yml` sits in **both** `auto-release.yml` and `cut-release.yml`,
  `needs:` on the build job, with identical inputs, plus a `ci.yml` job with `publish: false`. The server is built by
  the app's own `build_command` into ONE CommonJS `bundle`; the version reaches the build as `APP_VERSION`.
- It is one self-contained program (Node SEA, own Node runtime, default Node 24), packaged `amd64` with systemd
  units, maintainer scripts from `scripts_dir`, settings as conffiles, data in `/var/lib/<name>/` (kept on remove,
  deleted only on purge). No Docker, no Node from apt.
- Units carry `MemoryMax=`. A service that can change files listens on localhost only and is reached over the
  tailnet with `tailscale serve`, never Funnel or a public port.
- On Windows the app decides how it runs (a Scheduled Task at logon when it needs the user's Recycle Bin) through
  its own `install` subcommand; the workflow only zips the `.exe` (`windows: true`).
- **Violation to flag:** a Node server `.deb`, Docker image or hand-built binary made outside
  `release-node-deb.yml`, a `debian/` copy of the code, a unit with no `MemoryMax=`, or a file-changing service
  bound to `0.0.0.0`/exposed with Funnel.
- **Violation to flag:** the job missing from only one of `auto-release.yml`/`cut-release.yml`.
- **Not covered yet (bring it here first):** arm64, signing, an apt repository.

## Go service as a .deb

Applies to a headless Go service that installs on Debian/Ubuntu. Source of truth:
[`go-service-deb.md`](https://github.com/kvgenius/KVG_Standards/blob/main/go-service-deb.md). First consumer: kvg-mcp-gateway.

- A `go-deb` job calling `release-go-deb.yml` in **both** `auto-release.yml` and `cut-release.yml`, identical inputs;
  `ci.yml` runs `ci-go.yml` (`run_tests: true`) and the same workflow with `publish: false`.
- One static binary, version from the tag through `-ldflags -X main.version=`, `--version` prints it. Units carry
  `MemoryMax=`, run as the package's user, listen on localhost. Secrets in `/etc/<name>/secrets.json` (0600), never
  packaged.
- An internet-facing service is allowed only as the box's one remote MCP gateway, in the shape `go-service-deb.md`
  sets (Cloudflare Tunnel + Access, the pass re-checked in the gateway, allow list, prepare/confirm for changes,
  call log).
- **Violation to flag:** a Go server `.deb` or binary made outside `release-go-deb.yml`, a unit with no
  `MemoryMax=`, a second internet-facing service on the same box, or a gateway tool that changes something without
  the prepare/confirm pair.

## Holocron deploy (GitHub Actions to the house server)

Applies to a repo whose app runs on the Holocron (the house server). Source of truth:
[`holocron-deploy.md`](https://github.com/kvgenius/KVG_Standards/blob/main/holocron-deploy.md); it **replaces** the
15-minute updater below. Check:

- Deployment goes through a caller of `deploy-holocron.yml` (`type` `deb`, `docker` or `script`) with `permissions:`
  `contents: read` and `packages: read` and **no** `secrets: inherit`. The only runner label used for it is
  `[self-hosted, holocron]`, and only inside that reusable workflow.
- The caller triggers **only** on `push` to the default branch or `workflow_run` of a trusted default-branch workflow
  that itself ran on a push (the workflow refuses tags, releases and `workflow_dispatch`), **never** `pull_request` or
  `pull_request_target`. A deb app's release must exist before the deploy: prefer a `workflow_run` caller on the release
  workflow with `tag` empty.
- The app has a health check (`service`, `health_url`), ideally with `health_version_field`. There is no `container`
  input: the runner has no docker access.
- The app's package and unit are in the Holocron repo's `runner-allowed-packages` / `runner-allowed-services`; a docker
  app is in `runner-allowed-docker-apps` and its compose file lives only in the Holocron repo
  (`/etc/holocron/compose/<app>/compose.yaml`), never in the app repo.
- Not before the repo is in the org and the org runner is registered (a job with no runner just queues).
- **Violation to flag:** SSH, a deploy key, a tunnel or an address of the box in a workflow; a self-hosted runner job
  in an app repo outside the reusable workflow; any deploy path reachable from a pull request or a fork; a secret in a
  workflow file; a caller that passes unvalidated user input as `script_path`; a compose file, docker flag or image name sent to the box from an app repo.
- **Not covered yet:** automatic rollback, data snapshots, signed apt repository, arm64.

## Holocron auto-install (opt-in, superseded)

**Superseded by Holocron deploy above**; applies only to a repo not yet migrated.

Applies **only** to a repo that ships a server `.deb` (Go, Node or scripts) meant for the Holocron, the house server,
and whose owner wants its releases to install themselves. It is optional: manual `sudo apt install ./new.deb` stays the
default, and a repo that does not opt in is never a violation. Source of truth:
[`holocron-auto-install.md`](https://github.com/kvgenius/KVG_Standards/blob/main/holocron-auto-install.md).

- A `holocron` job calling `release-holocron-manifest.yml` in **both** `auto-release.yml` and `cut-release.yml`,
  identical inputs, `needs:` the deb job, with `contents: write` only (never `secrets: inherit`).
- `health_url` is loopback only and the app reports its running version there (`health_version_field`), `units` lists
  the services that must be active, and an app whose upgrades migrate data lists its data folder in `snapshot_paths`.
- The box's config line and the token's repo list are the owner's steps on the box; the repo never holds a token, an
  address of the house, or a deploy key.
- **Violation to flag:** a push-style deploy into the house (SSH, a tunnel, a deploy key or
  an address of the box in a workflow; a self-hosted runner only through `deploy-holocron.yml`), a repo that publishes `holocron.json` by hand instead of through the workflow,
  or an app opted in whose upgrade needs a conffile replaced (the box keeps its own with `--force-confold`).
- **Not a violation:** a first install done by hand (always manual), or a repo with no opt-in.
- **Not covered yet:** signed apt repository, artifact attestations, arm64.

## Update-check

Applies to any repo in the "Desktop GUI app / plugin" category above that
ships a binary end users run directly (not a web app, not a library, not a
Stream Deck plugin — see below).

- One implementation per stack, shared and pinned — never copy-pasted:
  - PyInstaller (Python) apps: [`packages/python/kvg_updater`](https://github.com/kvgenius/KVG_Standards/tree/main/packages/python/kvg_updater), pinned in `requirements.txt` to a tag (`@vX.Y.Z`).
  - Wails/Go apps: [`packages/go/kvgupdate`](https://github.com/kvgenius/KVG_Standards/tree/main/packages/go/kvgupdate), pinned in `go.mod` to a tag.
  - **Current interim exception:** KVG_Standards has no tagged releases yet,
    so every consumer above is currently pinned to `@main` instead (see
    `update-check-versioning.md`'s documented exception) — don't flag this
    as a violation right now. Once KVG_Standards cuts a first tag, pins
    should move to it; flag a repo still on `@main` *after* that point.
  - Electron apps: `electron-updater` directly — this is already a real,
    maintained library, not something KVG_Standards needs to wrap. See
    Sweeper's `src/main/main.ts` for the reference wiring.
  - Flet apps: `kvg_updater`'s **bundle mode**
    (`check_for_bundle_update`/`download_and_extract_bundle`/
    `apply_bundle_update_and_restart`), pinned the same way as its
    single-file mode. Swaps the whole build directory instead of one
    binary, matching `release-flet.yml`'s archive shape. The extraction
    and directory-swap logic is smoke-tested but not yet run against a
    real `flet build` output — verify `_find_bundle_binary`'s layout
    assumptions before trusting it silently in a given app (see the
    package's README).
  - Avalonia/.NET apps: **Velopack** used directly (no KVG_Standards package) — wiring and
    violations in `dotnet-avalonia.md` and the "Avalonia / .NET desktop apps" section above.
  - Godot games: [`packages/godot/kvg_update`](https://github.com/kvgenius/KVG_Standards/tree/main/packages/godot/kvg_update)
    — **notify-only** (opens the release page, no self-replace; see the
    package's doc comment for why). Godot has no dependency manager that
    can pin a git ref, so unlike the packages above this one is
    **vendored (copied)** into `addons/kvg_update/`, not declared as a
    pinned dependency — refreshed via a per-repo
    `scripts/update-kvg-update.sh` that stamps the source commit into a
    header comment. See `game-repos.md` and `kvgenius/airport`'s copy for
    the reference version.
- **Violation to flag:** a hand-rolled update-check/self-replace
  implementation instead of the shared package for that stack — this is
  exactly the kind of logic (GitHub Releases API polling, platform-specific
  replace-while-running) that's easy to get subtly wrong three different
  ways across three repos.
- **Violation to flag:** a desktop GUI app/plugin with a release pipeline
  but no update-check at all — not necessarily wrong (KVGauge's Stream Deck
  plugin is a deliberate exception, see below), but worth surfacing as a
  gap rather than silently skipping it.
- **KVGauge (Stream Deck plugin) is a deliberate exception**, not a gap:
  Stream Deck plugins are normally reinstalled via a new `.streamDeckPlugin`
  file or the Elgato Marketplace, not self-updated. Don't add update-check
  here without a specific reason to override that.

## Electron application menu

Applies to Electron GUI repos only (Sweeper, TrackDraft, RolePlaymate,
Bracketeer, FileShuttle). See `electron-menu.md` for the full rule and
reference implementation; summary:

- No relying on Electron's default menu bar (File/Edit/View/Window/Help
  with every stock item). Call `Menu.setApplicationMenu` with an explicit
  template that keeps only View (dev tools gated behind
  `!app.isPackaged`, zoom, fullscreen) and Help (repo link, issues link,
  version), plus the macOS-only app-name menu on `darwin`.
- Dropping the Edit menu needs a `context-menu` webContents handler
  (cut/copy/paste/selectAll from `params.editFlags`) so those actions stay
  reachable by right-click. [kvgenius/RolePlaymate](https://github.com/kvgenius/RolePlaymate)'s
  `setupApplicationMenu`/`attachContextMenu` in `src/main/main.ts` is the
  reference; [kvgenius/Bracketeer](https://github.com/kvgenius/Bracketeer)'s
  `src/main/menu.ts` is a smaller second example.
- **Violation to flag:** an Electron repo with no `Menu.setApplicationMenu`
  call anywhere in `src/main/` (still on Electron's default menu).
- **Violation to flag:** a custom menu that still ships File/Edit/Window
  entries with no stated reason, or dev-only items
  (`reload`/`forceReload`/`toggleDevTools`) not gated behind
  `!app.isPackaged`.
- **Current known gap (2026-09-13):** only RolePlaymate (origin) and
  Bracketeer (adopted same session) currently do this. Sweeper, TrackDraft,
  and FileShuttle are still on Electron's default menu — known drift, not
  yet fixed; see `REPO_SCOPE.md`'s "Application menu" column.

## Electron version

See `electron-versioning.md` for the full write-up; summary:

- Pin `electron` to a reasonably current major version, checked against
  `npm view electron version` at creation/audit time — **not** copied from
  whatever an existing sibling repo's `package.json` happens to say. That
  copy-an-existing-repo pattern is exactly how this drifted: FileShuttle and
  Bracketeer were both created within weeks of the 2026-09-14 audit that
  found this, and both still started life on Electron 28 (~Dec 2023,
  2+ years stale) because that's what got copied forward.
- Use a caret range on the major (`"electron": "^44.0.0"`), not an exact
  pin — same reasoning as any other dependency here, just with no
  KVG_Standards tag to pin to since `electron` is a normal upstream package.
- **Violation to flag:** an Electron app pinned more than a couple of major
  versions behind current — check explicitly, don't assume a recently
  created app is automatically current.
- **Violation to flag:** an exact-pinned Electron version with no `^`.
- A major-version bump this large can carry real breaking changes
  (sandboxing/context-isolation defaults, removed APIs, Node bumps
  affecting native deps like `sql.js`/`better-sqlite3`/`node:sqlite`) —
  treat it as its own PR with an actual test pass, not just a version-number
  edit.
- **Current known gap (2026-09-14):** Sweeper, TrackDraft, and Bracketeer
  are still on Electron 28; RolePlaymate is on 35 (better, still not
  current). FileShuttle is the only one being upgraded so far, as a live
  test of whether a current Electron version affects an unreproducible
  startup-hang investigation there — see its `REPO_SCOPE.md` entry.

## SQLite database location

Applies to any app that stores its own data in a local SQLite file (not a
server-side database like MariaDB — card-judge/timeline-trivia don't need
this).

- Don't hardcode a fixed relative/absolute path for the database file. The
  user should be able to relocate it — e.g. into a cloud-synced folder —
  for backup/syncing, without losing data.
- One implementation per stack, shared and pinned:
  - Python apps: [`packages/python/kvg_dblocation`](https://github.com/kvgenius/KVG_Standards/tree/main/packages/python/kvg_dblocation), pinned in `requirements.txt` to a tag (currently `@main`, see the interim exception in `db-location-versioning.md`).
  - Avalonia/.NET apps: [`packages/dotnet/KvgDbLocation`](https://github.com/kvgenius/KVG_Standards/tree/main/packages/dotnet/KvgDbLocation),
    **vendored** from a tag (not NuGet) — see "Avalonia / .NET desktop apps" above.
  - Electron apps: follow Sweeper's `src/main/dbLocation.ts` as the
    reference pattern directly — same default/effective/set/reset shape,
    same copy-on-relocate behavior, parameterized for the new app's name.
- A Settings UI should expose: the current path, "choose an existing
  file" (adopt as-is), "choose a new location" (copies the current
  database there), "reset to default" — then restart the app, since
  an already-open database connection can't be pointed at a new path —
  and the current database file size, formatted in whichever unit
  (KB/MB/GB) fits its size rather than a fixed unit or raw byte count.
- **Violation to flag:** a SQLite-backed app with a hardcoded db path and
  no way for the user to relocate it (e.g. KVGenius's
  `chat_history.py: db_path: str = "./chat_history.db"` before this was
  fixed).
- **Violation to flag:** a database-location Settings UI with no file-size
  display next to the path — this is a new requirement (2026-09-17), so an
  existing app that hasn't picked it up yet is known drift, not urgent, but
  worth noting rather than silently skipping.

## Secrets

Source of truth: [`secrets.md`](https://github.com/kvgenius/KVG_Standards/blob/main/secrets.md).

- Secrets are never in a tracked file, template, fixture, README example or git history; tracked config
  holds only names (gameshell-deploy's `EXTRA_ENV_VARS`). `.gitignore` covers `.env`, `.env.*`
  (with `!.env.example`), `*.pem`, `*.key` and `secrets.json`.
- CI secrets are GitHub Actions secrets only, passed by name, never echoed.
- A key the user enters in an app is encrypted with the OS secret store (Electron `safeStorage`), in a
  file of its own under the per-user config location, **not** in the relocatable SQLite database, and it
  fails closed: no real encryption (on Linux, `basic_text`), no save. Reference: Sweeper's
  `src/main/simplefin/store.ts`.
- In the app: write-only in the UI, never logged or put in an error text or export, decrypted only right
  before use, deleted when the connection is removed.
- Headless tools: a `0600` file outside the repo and any synced data, written atomically, or environment
  variables.
- Non-Electron stacks have no shared helper yet. **Don't invent one in the app repo**: that is the "New
  tech stacks" case above.
- **Violation to flag:** a committed secret (rotate it, don't just delete it), a key in the app's SQLite
  database or in a plain-text settings file, a save that falls back to plain text, a key shown back in the
  UI or written to a log, a `.gitignore` without the lines above.
- **Known gaps (2026-11-19):** KVGuzzler keeps its OpenEI key in the settings database and its carbon key in
  plain-text `carbon.json`; TrackDraft and playtime-roi lack the Linux `basic_text` check; Sweeper's and
  TrackDraft's `.gitignore` omit `.env`/key files. See `secrets.md`.

## Fork PR workflow approval

Source of truth: [`fork-pr-approval.md`](https://github.com/kvgenius/KVG_Standards/blob/main/fork-pr-approval.md).

- The org and every public repo require approval for fork pull request workflows from **all external contributors** (`all_external_contributors`). Private repos can't be set (GitHub returns 422), so skip them.
- Audit: `gh api /repos/kvgenius/<repo>/actions/permissions/fork-pr-contributor-approval --jq .approval_policy` must print `all_external_contributors`. Never loosen it.

## Agent Board handoffs

Source of truth: [`agent-board.md`](https://github.com/kvgenius/KVG_Standards/blob/main/agent-board.md).

- Every repo in `agent-board-repos.txt` has a managed block in its `CLAUDE.md`, between
  `<!-- kvg-standards:agent-board:start -->` and `<!-- kvg-standards:agent-board:end -->`, identical to
  `templates/agent-board-block.md`. It's installed by the `sync-agent-board.yml` workflow (PRs left open
  for the owner), never hand-edited in the repo.
- Audit: compare the block in the repo's `CLAUDE.md` with the template. **Violation to flag:** missing or
  stale block with no open sync PR (branch `kvg-standards/agent-board`). A new app repo is added to
  `agent-board-repos.txt` as part of being created.

## Per-repo TODO.md

Every active app repo gets a `TODO.md` at its root (copy
`templates/TODO.md`) — that app's own backlog of future features and
fixes. This is **not** a KVG_Standards compliance list (that's
`REPO_SCOPE.md`'s job) — it's product/feature backlog specific to that one
app, maintained by whoever works on it.
- **Violation to flag:** an active app repo with no `TODO.md` at all.

## 1.0 readiness

Applies to desktop GUI apps/plugins and Godot games (the same repos that
get a versioned release pipeline). Not web apps, libraries, or repos with no
approved category — report those `N/A`. See `app-1-0-readiness.md` for the
full definition; this is the audit checklist.

A version number says nothing about maturity here (`auto-release.yml` bumps
on every push; a `feat!:` commit jumps the major). `1.0` means a
compatibility promise on the on-disk data/schema, settings, and update
channel — judge it against these gates, all of which must pass:

- **Mechanical (compute these):**
  - **M1** zero open `app-standards` violations, no `TBD` cells in the
    app's `REPO_SCOPE.md` row, Electron within 1 major of
    `npm view electron version`.
  - **M2** first tagged release at least 90 days old.
  - **M3** last 60 days: no breaking-marked commits (`type!:`/`BREAKING
    CHANGE`) and no non-additive change to the compat-surface paths listed
    in the app's `READINESS.md` (empty list or no file = fail).
  - **M4** a workflow that runs the app's tests runs on push/PR, is green on
    the default-branch head, and at least 90% green over the last 30 days.
  - **M5** last 10 release runs succeeded; latest release has the full
    asset set for every shipped OS.
  - **M6** `TODO.md` has no open `## Fixes` items and nothing under any
    `## Needs real-world verification` heading; no open `bug`/`data-loss`
    issues. An empty `TODO.md` is **not** evidence of no known issues.
  - **M7** no high/critical advisories in production dependencies.
- **Attested (in the app's `READINESS.md`, from `templates/READINESS.md`):**
  A1 upgrade path via the in-app updater on each OS, A2 automated
  migration test, A3 missing/corrupt data path never silently creates an
  empty DB, A4 30+ days of real use with no data loss, A5 README install/
  usage/limitations. Valid only for the version named, and stale (failing)
  if a compat-surface path changed after that version's tag.
- **If a gate's data source isn't available to you** (Actions API,
  Dependabot, issues): report it `NOT COMPUTABLE` — never guess, never
  pass it silently — and list it separately from failing gates. An app
  with any `NOT COMPUTABLE` gate can't be `READY-FOR-1.0`/`OK-1.0`.
- **Report one state per in-scope app:** `PRE-1.0 (n/12)` (version `0.x`,
  not all gates pass), `READY-FOR-1.0` (`0.x`, all pass — the signal to cut
  `1.0.0` deliberately via `cut-release.yml`), `OK-1.0` (`>= 1.0`, all
  pass), `PREMATURE-1.0` (`>= 1.0`, gates fail — informational, no
  grandfathering), or `N/A`. List failing gates by number.
- **Violation to flag:** an in-scope app at `>= 1.0` whose verdict is
  `PREMATURE-1.0`.
- **Don't flag** a `0.x` app for lacking `READINESS.md` — it just can't
  pass the attested gates, so it's `PRE-1.0`. Don't create or fill one in
  on the owner's behalf: the attestations are human sign-offs.
- M4 requires *a* test-running workflow, not a specific one — there's no
  shared Node/Python CI workflow yet (only `ci-go.yml` and `ci-dotnet.yml`).

## Repo scope tracking

[`REPO_SCOPE.md`](https://github.com/kvgenius/KVG_Standards/blob/main/REPO_SCOPE.md)
is the map of which standards apply to which active app repo. It's a scope
reference (what should apply, by category), not a live compliance
snapshot — when an audit pass finds real drift, note it there (or in that
file's per-repo detail section) so the next session doesn't have to
re-derive it from scratch. Add new repos to it as they're created; remove
retired ones.

## Audit workflow

When asked to check a repo against these standards:
1. Identify its category from the table above (cross-check against
   `REPO_SCOPE.md` — add the repo there if it's missing).
2. Check theming (if it has a UI), release/CI pipeline, update-check
   (if it ships a binary end users run directly), Windows installer (if it
   ships a Windows build via `release-python-gui.yml`/`release-go-gui.yml`/
   `release-flet.yml`), licensing, application menu (if it's Electron),
   logo & branding, release notes, `VERSION_BUMP.md`, database location
   (if it stores data in SQLite), the Avalonia/.NET section (if it's an
   Avalonia app), secrets (all repos), tests passed to the release workflow
   (if it has tests), `TODO.md`, and (if it's an in-scope
   versioned app) 1.0 readiness against the checklists above. For a Claude
   Code plugin/mod, use the plugin section above instead of the app items.
3. List every deviation found — don't silently fix anything in an audit-only
   pass.
4. When asked to bring it into compliance, land it as its own PR per repo
   so the diff is reviewable, not a blind mass-apply. Update `REPO_SCOPE.md`
   with what you found.
