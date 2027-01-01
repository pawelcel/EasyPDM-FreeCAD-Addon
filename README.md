<a href="#installing"><img src="https://raw.githubusercontent.com/pawelcel/EasyPDM-FreeCAD-Addon/main/docs/images/banner.png" alt="EasyPDM for FreeCAD — numbers, revisions, locks and BOMs for your parts and assemblies. Free, open source." width="100%"></a>

# EasyPDM for FreeCAD

[<img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="136">](https://buymeacoffee.com/easypdm)

[![Release](https://img.shields.io/github/v/release/pawelcel/EasyPDM-FreeCAD-Addon?label=release)](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/releases/latest) [![License: MIT](https://img.shields.io/github/license/pawelcel/EasyPDM-FreeCAD-Addon)](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/blob/main/LICENSE) [![Tests](https://img.shields.io/github/actions/workflow/status/pawelcel/EasyPDM-FreeCAD-Addon/check.yml?branch=main&label=tests)](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/actions/workflows/check.yml) [![Wiki](https://img.shields.io/badge/docs-wiki-blue)](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki)

An **EasyPDM workbench** for FreeCAD: upload parts, assemblies and drawings to an
[EasyPDM](https://github.com/pawelcel/EasyPDM) server and download them back, lock what you are
changing, and get drawing title blocks filled in from the PDM. EasyPDM is a free, self-hosted PDM
for small engineering firms. FreeCAD 1.1 or newer; an EasyPDM server from 0.9.

![The EasyPDM workbench in FreeCAD: its menu, its toolbar and the document panel](https://raw.githubusercontent.com/wiki/pawelcel/EasyPDM-FreeCAD-Addon/images/workbench.png)

**Everything step by step, with screenshots: [the wiki](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki).**

## Installing

1. **Edit → Preferences → Addon Manager → Custom repositories**: add
   `https://github.com/pawelcel/EasyPDM-FreeCAD-Addon` with branch `release`.
2. **Tools → Addon manager**: install **EasyPDM** and restart FreeCAD.

Updates arrive the same way. Or unpack the zip from a
[release](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/releases) into FreeCAD's `Mod` folder.
Details: [Installation](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki/Installation).

## What you get

| | |
|---|---|
| **Upload** | Parts, assemblies (native Assembly workbench, components as BOM positions) and TechDraw drawings; the item is created or picked in the browser, with STEP, PDF, preview, mass and material — [Upload and Download](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki/Upload-and-Download) |
| **Download** | An item with its whole component tree, opened in FreeCAD |
| **Candidate** | While it is on, Upload leaves the item as it is and puts your version beside it; the project's lead picks the one that becomes valid (needs the EasyPDM release after 27.1.1) |
| **Folder** | Chooses once where downloaded and uploaded files go |
| **Lock** | Locks the item you are changing, or releases your lock |
| **Report a problem** | Opens the active document's item in the browser with EasyPDM's report form on it |
| **Log in / Log out** | Approved in the browser; FreeCAD never sees your password — [Signing in](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki/Signing-in) |
| **Document panel** | The open document's item, and which components are outdated; Upload refuses work built on outdated files — [Document panel](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki/Document-panel) |
| **Drawing sheet** | A3, A2 and A1 with a title block, processes, revisions and a parts list filled in from EasyPDM — [documentation](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/blob/main/docs/README.md#drawing-sheet-with-the-title-block) |

In English, Polish and German, following FreeCAD's language. Requests to the server run in the
background, so FreeCAD keeps responding. Not supported: other assembly workbenches (A2plus,
Assembly3, Assembly4) and downloading an older revision.

## What it connects to

Only the EasyPDM server whose address you enter when logging in, over HTTP(S). Nothing is sent
anywhere else, and nothing is contacted until you use a command.

The login is a revocable EasyPDM token (never your password), kept per server in the system's
secret storage: DPAPI on Windows, the keychain on macOS, the Secret Service (KWallet, GNOME
Keyring…) through `secret-tool` on Linux. Without one — on Linux when `secret-tool` (package
`libsecret`) is missing — it stays in FreeCAD's preferences and the Report view says so. A token
an earlier version left in FreeCAD's preferences is moved into the secret storage on first use.
The server address and your name are kept in FreeCAD's preferences
(`User parameter:BaseApp/EasyPDM`).

## More

- [Documentation](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/blob/main/docs/README.md) ([polski](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/blob/main/docs/README.pl.md), [Deutsch](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/blob/main/docs/README.de.md)) and
  [CAD Integrations](https://github.com/pawelcel/EasyPDM/wiki/CAD-Integrations) on the EasyPDM wiki
- Problems: [issues](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/issues); security problems
  privately, see [`SECURITY.md`](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/blob/main/SECURITY.md)
- Developing: [`docs/DEVELOPMENT.md`](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/blob/main/docs/DEVELOPMENT.md); changes: [`CHANGELOG.md`](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/blob/main/CHANGELOG.md).
  MIT licence.
