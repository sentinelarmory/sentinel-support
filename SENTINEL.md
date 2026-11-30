# Sentinel Support

Sentinel Support is a rebranded build of [RustDesk](https://github.com/rustdesk/rustdesk)
(AGPL-3.0) by Sentinel AI Systems AS, made for remote help to customers who ask for it.

## Branches
- `sentinel-main`: our code (default branch).
- `master`: untouched mirror of upstream RustDesk, used for security merges (`git fetch upstream`).
- The `libs/hbb_common` submodule points to the private `sentinelarmory/sentinel-support-hbb-common`
  (branch `sentinel-main`), which holds the app name, the server address and key, and the locked settings.

## What differs from RustDesk
- App name "Sentinel Support", own logo (`res/sentinel/logo.svg`, regenerate with
  `python3 res/sentinel/make_icons.py`), Windows metadata for Sentinel AI Systems AS.
- Server and key are built in (`hbb_common/src/config.rs`: `RENDEZVOUS_SERVERS`, `RS_PUB_KEY`).
  Currently a `.invalid` placeholder until the server exists.
- Locked settings (`sentinel_overwrite_settings` in `hbb_common/src/config.rs`): one-time password
  only, the customer must click Accept for every session, no LAN discovery, no direct IP,
  auto-disconnect after 10 min idle, and no way to change the server.
- Never contacts rustdesk.com: no update check, no admin.rustdesk.com fallback, and no server taken
  from the exe name or from `custom.txt`.
- About page links to this source code, as AGPL-3.0 requires.

## Build
GitHub Actions, workflow **Sentinel Support Windows build** (`.github/workflows/sentinel-windows.yml`),
run it manually. Output: the `SentinelSupport-windows-x64-unsigned` artifact. The upstream workflows are disabled.
The private submodule is fetched with a read-only deploy key (secret `HBB_COMMON_DEPLOY_KEY`).

## Before giving it to customers
1. A real server (hbbs/hbbr) and its public key in `config.rs`.
2. Code signing.
3. The AGPL obligation: the source of this build must be available to everyone who receives it.
