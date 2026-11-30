<p align="center">
  <img src="res/sentinel/banner.svg" alt="Sentinel Support" width="100%">
</p>

**Sentinel Support** is the remote-help tool from **Sentinel AI Systems AS**. The customer starts
the app, and the technician connects to that PC and helps. That is all it does.

## How a session works
1. The customer downloads and runs `SentinelSupport.exe` (no installation needed).
2. The customer reads their **ID** to the technician.
3. The technician connects. The customer sees a window and must click **Accept**.
4. The customer can end the session at any time with one click.

## Security
- **The customer is always asked.** One-time passwords only, and every session must be accepted.
  No permanent passwords, no unattended access.
- **Our own server only.** The server address and key are built into the app and cannot be changed.
- **End-to-end encrypted** connections.
- **No contact with third parties.** No update checks or other calls to outside services.
- Idle sessions disconnect automatically after 10 minutes.

## Status
Under development. The server and code signing are not finished yet, so the app cannot connect
to anything yet.

## Building
Windows x64 via GitHub Actions: workflow **Sentinel Support Windows build** (started manually).
Technical notes for developers are in [SENTINEL.md](SENTINEL.md).

## License
Sentinel Support is based on [RustDesk](https://github.com/rustdesk/rustdesk),
© Purslane Tech Pte. Ltd., and is licensed under **AGPL-3.0** (see [LICENCE](LICENCE)).
The source code of Sentinel Support is available under the same license.
