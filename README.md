<p align="center">
  <img src="media/banner.png" alt="Sentinel Support: remote help for people who asked for it. Your server, their click." width="100%">
</p>

<p align="center">
  <a href="https://github.com/sentinelarmory/sentinel-support/releases/latest/download/SentinelSupport.exe">
    <img src="media/download.png" alt="Download now: SentinelSupport.exe for Windows 10 and 11" width="70%">
  </a>
</p>

<p align="center"><b>Asked for help?</b> Download, double-click, read the <b>ID</b> to your technician, then click <b>Accept</b>.<br>
<sub>Windows may say it protected your PC: click <b>More info</b>, then <b>Run anyway</b> (the app is not code-signed yet).
&nbsp;·&nbsp; <a href="https://github.com/sentinelarmory/sentinel-support/releases/latest">All downloads and checksums</a></sub></p>

<p align="center">
  <img alt="Windows" src="https://img.shields.io/badge/Windows-10%20%7C%2011-0B1A2E?style=for-the-badge&logo=windows&logoColor=white">
  <img alt="Rust + Flutter" src="https://img.shields.io/badge/Rust%20%2B%20Flutter-client-0B1A2E?style=for-the-badge&logo=rust&logoColor=white">
  <img alt="Customer must accept" src="https://img.shields.io/badge/every%20session-customer%20clicks%20accept-7fffb0?style=for-the-badge">
  <img alt="Open ports at home: 0" src="https://img.shields.io/badge/open%20ports%20at%20home-0-00d4ff?style=for-the-badge">
  <img alt="License: AGPL-3.0" src="https://img.shields.io/badge/License-AGPL--3.0-ff5588?style=for-the-badge">
</p>

<p align="center"><b>Help a customer with their PC, only when they ask for it.<br>
Your own server, no subscription, and nothing happens until they click Accept.</b></p>

Sentinel Support is a remote-help tool for small IT shops and the people they help. The customer
starts one program and reads you a number over the phone. You connect, they click **Accept**, and you
can see and use their screen. When you are done, they close it. That is all it does.

It is a rebrand and hardening of [RustDesk](https://github.com/rustdesk/rustdesk), built because
TeamViewer and AnyDesk cost too much for one-person support work and keep changing the rules.

| | |
|---|---|
| 🧭 **How it works** | [A session, step by step](#how-a-session-works) |
| 🔒 **What it will not do** | [The promises](#what-it-will-not-do) |
| 🖥️ **Run your own server** | [Server](#server) and [sentinel-support-server](https://github.com/sentinelarmory/sentinel-support-server) |
| 🗺️ **Status** | [Honest status](#honest-status) |

> **Not affiliated with RustDesk, Purslane Tech, TeamViewer or AnyDesk.** All trademarks belong to their
> owners. Sentinel Support is an independent fork under the same AGPL-3.0 licence as RustDesk.

## How a session works

<p align="center"><img src="media/flow.png" alt="1 customer starts it, 2 reads you the ID, 3 you connect through your own server, 4 they click Accept" width="100%"></p>

1. The customer runs `SentinelSupport.exe`. No account, and no installation needed.
2. They read you the **ID** on their screen.
3. You type the ID and connect. The connection goes through **your own server**, over HTTPS port 443.
4. They see who is connecting (your name and picture) and click **Accept**. They can end the session at
   any time, and an idle session ends by itself after 10 minutes.

## What it will not do

<p align="center"><img src="media/promise.png" alt="No silent access, no third parties, no open ports, no lock-in" width="100%"></p>

| | |
|---|---|
| **No silent access** | Every session must be accepted by the customer. One-time codes only, no permanent passwords, no unattended access. |
| **No third parties** | No update checks, no RustDesk servers, no public STUN servers, no cloud accounts, no address book sync. The server address and key are built in and cannot be changed by anyone. |
| **No open ports** | The server listens on `127.0.0.1` only. The internet reaches it through an outbound Cloudflare Tunnel on HTTPS 443, so nothing is opened on the router, at home or at the customer's. |
| **No lock-in** | AGPL-3.0. Every line of the client (this repo) and the server ([sentinel-support-server](https://github.com/sentinelarmory/sentinel-support-server)) is public. |

Sessions are end-to-end encrypted between the two PCs. The server and the tunnel only see encrypted traffic,
IDs and IP addresses.

## What is different from RustDesk

| | RustDesk | Sentinel Support |
|---|---|---|
| Server | public or your own, changeable in settings | your own, built in, locked |
| Transport | UDP/TCP 21115-21119 | WebSocket over HTTPS 443 only |
| Access | passwords, unattended access possible | customer clicks Accept, every time |
| Accounts and address book | optional (Pro server) | removed |
| Outside contacts | update check, rustdesk.com, public STUN | none |
| Look | RustDesk | Sentinel: deep navy, cyan and mint, dark by default |
| Technician profile | Windows login name | your own name and picture (Settings > General > Profile) |

Internal names (`librustdesk.dll`, crate names) are kept on purpose, so upstream security fixes merge cleanly.

## Server

The open-source RustDesk server (`hbbs`) only accepts device registration over UDP; registration over
WebSocket is a RustDesk Server Pro feature. [sentinel-support-server](https://github.com/sentinelarmory/sentinel-support-server)
adds it (one file changed), so the whole system runs through a single HTTPS tunnel.
The Docker setup is in [`server/docker-compose.yml`](server/docker-compose.yml).

## Honest status

- ✅ Windows client builds in CI, installs and uninstalls cleanly, connects through the tunnel, tested
  between two Windows PCs (one a Hyper-V VM).
- ✅ Own server with WebSocket registration, relay through the tunnel, no open ports.
- 🚧 Unattended access for regular customers (strong password plus a code from the technician's phone,
  only switchable on at the customer's PC). Planned, not built.
- 🚧 Code signing. Until then Windows SmartScreen warns on first start.
- 🚧 Shortcut names and an own version number (the app still shows RustDesk's version).
- Windows only. Other platforms are untouched upstream code and not built or tested.

## Building

Windows x64 is built by GitHub Actions: workflow **Sentinel Support Windows build** (manual trigger),
output `SentinelSupport.exe` (portable, can install itself). Developer notes: [SENTINEL.md](SENTINEL.md).
The images on this page and in the app are generated by scripts in [`res/sentinel/`](res/sentinel).

## Licence and credit

Sentinel Support is based on [RustDesk](https://github.com/rustdesk/rustdesk), © Purslane Tech Pte. Ltd.,
and on the work of everyone in its history. It is licensed under **AGPL-3.0** (see [LICENCE](LICENCE)),
like RustDesk. Changes made for Sentinel Support are © 2026 Sentinel, under the same licence.
