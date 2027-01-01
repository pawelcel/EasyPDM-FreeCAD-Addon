# Changelog

All notable changes to EasyPDM for FreeCAD are documented in this file. Until 0.9 the add-on and
the macros were released with EasyPDM itself; see the
[EasyPDM changelog](https://github.com/pawelcel/EasyPDM/blob/main/CHANGELOG.md) for that history.

## [27.1.3]

**In short:** the part a drawing shows is picked beforehand when the drawing is attached to an item, and a drawing sent again is confirmed with a message.

Update through the Addon Manager and restart FreeCAD. It works with EasyPDM 27.1.2; from EasyPDM 27.1.3 attaching comes first in the question about a drawing.

### Changed

- **The part a drawing shows is picked beforehand.** When a drawing is attached to an item, the item of the first model it shows is already chosen in the browser, and another one can be picked instead.
- **A drawing sent again is confirmed.** A message names the item and the revision; the browser, which shows the result of a first upload, does not open then.

## [27.1.2]

**In short:** send your own version of an item as a candidate, for the project's lead to pick from, keep one file name through all revisions, and upload drawings as items with a number of their own.

Update through the Addon Manager and restart FreeCAD. All three functions need EasyPDM 27.1.2; with an older server the add-on works as before.

### Added
- **Candidate.** With the new Candidate switch on, Upload does not replace the item's file: your version, with its STEP, picture, drawing PDF, mass and components, goes beside it as your candidate, and the project's lead picks in EasyPDM which one becomes valid. It works also while somebody else has the item locked or the item is released. Needs EasyPDM 27.1.2.
- **One file name for the life of an item.** When EasyPDM is set to leave the revision out of the CAD file name (Settings → Numbering, from EasyPDM 27.1.2), the design of items created from then on is called `C0005.FCStd` in every revision, so assemblies need no repointing after a new one. STEP and PDF files keep the revision in their name. With an older EasyPDM nothing changes.
- **Drawings with a number of their own.** A document that only draws other files (a TechDraw page, and no model of its own) asks one thing on its first upload: is it a new drawing item in EasyPDM, or does it belong to an existing item? The drawing and its PDF go there, and a drawing item is linked to the parts and assemblies shown on the page. Later uploads ask nothing and go to the same place; once a linked part has a new revision and you upload the drawing again with it, its "To be checked" mark goes away. When two or more loose files are linked, FreeCAD first asks once whether the document is their drawing or their assembly. Download brings a drawing together with the parts it shows. Needs EasyPDM 27.1.2.

## [26.12.31]

**In short:** Download no longer takes an ordinary attachment, such as a PDF certificate, for the item's FreeCAD file.

Update through the Addon Manager, or unpack the zip over the old add-on, and restart FreeCAD. The EasyPDM server stays as it is.

### Fixed
- **Download takes the item's CAD file.** An ordinary attachment of the same revision, such as a certificate in PDF, or the file of another CAD program, could be fetched instead of the FreeCAD model. It is now taken only when the item has no CAD file. Of two CAD files of one revision, the newer one is fetched.

## [26.12.28]

**In short:** files with hexadecimal item numbers are recognised. Without such numbers there is no need to update.

Update through the Addon Manager, or unpack the zip over the old add-on, and restart FreeCAD. Hexadecimal numbers need EasyPDM 26.12.29; with older servers the add-on works as before.

### Added
- **Hexadecimal item numbers.** Upload and Download recognise files named after a hexadecimal number, e.g. `E001F(Bracket).A.FCStd`, which EasyPDM 26.12.29 can give (Settings → Numbering).

## [26.12.22]

**In short:** Download no longer overwrites or alters designs you have changed, and a broken upload no longer costs the item its STEP. Updating is recommended for everyone.

Update through the Addon Manager, or unpack the zip over the old add-on, and restart FreeCAD. The EasyPDM server stays as it is. The first download after the update may ask about files you did not change, because older versions did not note what they had downloaded.

### Fixed
- **Download keeps your changes.** A file in the download folder was judged by its size alone: changed and of another size, it was overwritten without a word; changed and of the same size, it passed for current. Download now compares the content. A file you have not touched is replaced by a newer one; for one that differs you are asked once per download, and even when you agree your file is kept beside it as `… (mine date time).FCStd`.
- **An assembly you keep stays as it is.** After answering No to replacing a changed assembly, Download still pointed its links at the parts in the download folder, so it could open with other geometry. Files that did not come from the download are no longer touched.
- **Backups are not revisions.** With only a FreeCAD backup (`.FCBak`) of the item in the folder, Download asked about an older revision and could take the backup for the design.
- **An interrupted STEP upload keeps the previous STEP.** The old STEP, picture and 3D view were deleted before the new STEP was sent, so a lost connection left the item without them. They are now deleted only once the new STEP is on the server.

## [26.12.18.1]

**In short:** a Report a problem button for the open document.

Update through the Addon Manager, or unpack the zip over the old add-on, and restart FreeCAD. Update the EasyPDM server to 26.12.18 first.

### Added
- **Report a problem.** A new button, in the toolbar, the EasyPDM menu and the document panel, opens the active document's item in the browser with EasyPDM's report form on it: say what is wrong, add a photo or a file. Needs EasyPDM 26.12.18; an older server shows just the item.

## [26.12.18]

**In short:** FreeCAD stays responsive while EasyPDM talks to the server, and Preferences no longer asks a keychain to unlock — changes from the Addon Index review.

Update through the Addon Manager, or unpack the zip over the old add-on, and restart FreeCAD. Works with any EasyPDM server the add-on worked with before.

### Changed
- **FreeCAD keeps drawing while the server answers.** Every request to EasyPDM now runs on a thread of its own, so a slow server or a large download no longer leaves FreeCAD frozen or "not responding": the window keeps painting and shows a busy cursor. Clicks and keys wait until the answer is back, so a second command cannot start in the middle of the first.
- **No built-in server address.** The add-on no longer assumes a server at `http://localhost:5000`; the first sign-in asks for the address, with an `https://` example. An address typed without `http://` or `https://` still gets `http://`, as the EasyPDM installer serves plain HTTP on the local network. A server already set is kept.
- **The maintainer's contact address** in the add-on's manifest is a real one instead of GitHub's no-reply address.

### Fixed
- **Preferences without a keychain prompt.** Opening Edit → Preferences, and opening an EasyPDM menu, read the login from the system's secret storage just to say who is signed in, so a keychain manager (KWallet, GNOME Keyring, macOS Keychain) asked to be unlocked every time. Both now use what the session already knows, as the account button does; the secret storage is read only when a command really needs the login.

## [26.12.17]

**In short:** downloads can no longer be written outside the download folder; FreeCAD 1.1 is now the oldest supported version.

Update through the Addon Manager, or unpack the zip over the old add-on, and restart FreeCAD. Update the EasyPDM server to 26.12.17 too.

### Security
- **Downloads stay in the download folder.** Download joined the file name the server sent to the download folder as it came; a name with a path in it (`..\..\Desktop\x.FCStd`, or an absolute one), stored by an older EasyPDM server, would have been written outside that folder. Only the name's last part is used now, and the result must lie inside the folder. Checked in FreeCAD 26.3 with such names: every file landed in the download folder.

### Changed
- **FreeCAD 1.1 or newer.** The add-on declares FreeCAD 1.1 as its oldest version, the oldest it has been tested on; the Addon Manager no longer offers it to FreeCAD 1.0.

## [26.12.10]

**In short:** a Folder button chooses once where downloaded and uploaded files go, instead of being asked every time.

Update through the Addon Manager, or unpack the zip over the old add-on, and restart FreeCAD. From this release the Addon Manager takes the add-on from the `release` branch, which holds published releases only: if you added the repository under Custom repositories with branch `main`, change it to `release`, or you also get work in progress.

![The Folder button on the EasyPDM toolbar](https://raw.githubusercontent.com/wiki/pawelcel/EasyPDM-FreeCAD-Addon/images/folder-button.png)

### Added
- **A Folder button.** Next to Download, the Folder button picks the folder for downloaded and uploaded files with the system's folder dialog; Upload and Download use it without asking, and ask once only while none is set. It is the same setting as Download folder in Edit → Preferences → EasyPDM.

## [26.12.7]

**In short:** sub-assemblies work again with FreeCAD 26.3 — named after their record and counted once in EasyPDM's BOM.

Update through the Addon Manager, or unpack the zip over the old add-on, and restart FreeCAD. Then upload assemblies with sub-assemblies again to correct their labels and quantities.

### Fixed
- **Sub-assemblies with FreeCAD 26.3.** A sub-assembly inserted with the Assembly workbench kept the label "Assembly" after Upload, and its quantity in EasyPDM's BOM counted one for each of its parts: FreeCAD 26.3 no longer treats a sub-assembly link as a plain link, and mirrors the sub-assembly's parts inside it. Sub-assemblies are named after their record and counted once again; upload the assembly again to correct both.

## [26.12.1]

The first version numbered by date (year.month.day), like EasyPDM itself from 26.12.1; it follows 0.9.9.

**In short:** Upload also sends a light 3D model, which EasyPDM 26.12.1 turns in the browser, and the add-on wears the EasyPDM logo.

Update through the Addon Manager, or unpack the zip over the old add-on, and restart FreeCAD.

![The model turned in 3D in EasyPDM's preview box](https://raw.githubusercontent.com/wiki/pawelcel/EasyPDM/images/using-model-3d.png)

### Changed
- **The EasyPDM logo as the add-on's icon.** The EasyPDM page in FreeCAD's preferences, the workbench and the Addon Manager showed a plain blue "E" left from the macros; they now show the program's logo, the same as the web app's.

### Added
- **A model to turn in 3D in EasyPDM.** Next to the STEP and the picture, Upload now sends a light GLB of the same shape, which EasyPDM shows as a model to turn in the item panel. It is tessellated face by face (round faces stay round, edges stay sharp) at a coarseness that follows the model's size. Needs EasyPDM 26.12.1 or later and, on a server with a list of allowed file types, `.glb` in it; otherwise the upload goes through without the 3D view and the report view says why.

## [0.9.9]

![An assembly drawing: balloons numbered from the parts list](https://raw.githubusercontent.com/wiki/pawelcel/EasyPDM-FreeCAD-Addon/images/drawing-parts-list.png)

### Added
- **Parts list on assembly drawings.** On the first sheet of an assembly's drawing, Upload, Download and Refresh drawing sheet build a parts list above the processes table: number, drawing number, manufacturer / standard, order numbers and quantity of each direct component, with the name's translations under the drawing number in a multilingual project. The numbers are the components' positions in the assembly's structure in EasyPDM. The list is 156 mm wide, against the frame's right edge; a row grows when its text needs more lines, and when the list would reach the revisions table or the top of the frame it continues in a column to its left. Headers come in the project's main language. Needs EasyPDM 0.9.4 or later; an older server sends no parts list and the sheet stays as it was.
- **Balloons numbered from the parts list.** Each balloon on the drawing gets the number of the component its arrow points at, whatever was typed into it, so the drawing, the list and the structure in EasyPDM say the same. The component is found by following the arrow's tip into the model along the viewing direction, taking the one nearest the viewer, or the nearest one when the tip sits on an outline. A balloon pointing at something that is not on the list keeps its text.
- **Numbers in the parts list, the processes table and the revisions table stand in line.** Centred by TechDraw, single digits came out visibly staggered (a 4 further right than a 1); the add-on now centres them itself from the font's own measurements.

### Fixed
- **Refresh drawing sheet no longer says no page uses the EasyPDM sheet when the sheet is simply up to date.** It now says the sheet is already up to date, and keeps the old message for a drawing that really has no EasyPDM sheet.

## [0.9.8]

### Changed
- **An assembly's Assembly object takes the item's name too.** Upload gave a part's body the record name (e.g. `37(Leg)`), so it showed under that name when inserted into an assembly, but left an assembly's own Assembly object as "Assembly", so every sub-assembly looked the same in the parent's tree. The Assembly object of FreeCAD's Assembly workbench now gets the record name in the same way, without the revision; an assembly with no single top-level Assembly object is left as it is.

## [0.9.7]

### Changed
- **Shrunk title block text goes down to 1.8 mm in every field.** 0.9.6 stopped each field at 40% of its own size, which left the drawing number at 2 mm while the same name still fitted the wider NAME cell above it, so a name of 65–80 characters fitted as a name but ran out of the drawing number. Every field now stops at 1.8 mm, the smallest lettering in ISO 3098.

## [0.9.6]

### Changed
- **A long name gets smaller lettering instead of running out of the title block.** Each field of the EasyPDM sheet knows how much room its cell has; when Upload, Download or Refresh drawing sheet fills it in, the text is measured in the sheet's own font and, if it would not fit, set in a smaller size that does — the name, drawing number, company, material, people, dates, mass, scale, sheet and revision alike. It never goes below 40% of the field's size, so it stays readable; a text longer than that still runs over. Short values keep their usual size. Custom templates are left as they are unless their fields carry the same `data-fit-width` attribute.

## [0.9.5]

### Fixed
- **The assembly comes back to the front after its last component.** Since 0.9.4 each component's window opens while its form is filled in, but once the last one was done FreeCAD kept showing that part instead of the assembly whose form comes next. The window that was in front before (the assembly) is now brought back explicitly after every component, and after every picture taken for the upload.

## [0.9.4]

### Changed
- **Each component of an assembly opens in FreeCAD while its form is filled in.** Uploading an assembly asks in the browser for every new component in turn, but a component FreeCAD had loaded only through the assembly's links had no window, so it could not be looked at or measured until after its form was sent. Now its 3D view opens and comes to the front just before its form appears, and closes again once that component is done, with the assembly back in front; a part that already had a window of its own keeps it.

### Fixed
- **No leftover windows after uploading an assembly.** The 3D windows opened just to take the components' pictures were meant to be closed again, but never were, so an assembly of fifty parts left fifty windows behind. They now close.

## [0.9.3]

### Fixed
- **No more doubled, blurred lettering in the drawing PDF.** The company, the name, the drawing number, the revision and the headers of the processes and revision tables were set in bold, but the sheet's font (osifont) has no bold face, so FreeCAD faked one when exporting the PDF, and viewers showed each of those words twice, slightly offset. The EasyPDM sheets now use the regular face throughout; the name, number and revision still stand out by their size. A drawing picks up the new sheet the next time Upload, Download or Refresh drawing sheet refreshes it; the PDF of an item already released keeps its look until its next revision. The SolidWorks sheet format is unchanged: its font has a real bold face.

## [0.9.2]

### Fixed
- **The SCALE field of the EasyPDM drawing sheet follows the page's scale.** FreeCAD fills a template's fields only once, when it is inserted, so changing Page > Scale left "1:1" in the title block until the next Upload, Download or Refresh drawing sheet. The field now changes with the page at once, also in a drawing that is not in EasyPDM yet; pages with other templates are left alone.

## [0.9.1]

**In short:** EasyPDM for FreeCAD now keeps to the rules of FreeCAD's Addon Index. Nothing happens at FreeCAD start-up beyond registering the workbench (no secret-storage read, so no KWallet prompt when FreeCAD opens), the menu in every workbench touches FreeCAD's menu bar only while it is turned on, and the code passes the Index's security scan. Works with EasyPDM 0.9 servers, as 0.9.0 did; update through the Addon Manager.

### Changed
- **Nothing happens at FreeCAD start-up beyond registering the workbench.** The add-on used to read the login token from the system's secret storage as FreeCAD started (to label the Log in / Log out button), which ran `secret-tool` or `security` and could make KWallet ask for its password before anyone clicked anything; the button now starts from what is known without it, and the token is read on the first click.
- **The menu in every workbench hooks into FreeCAD's menu bar only while it is turned on.** With the option off (the default) the add-on no longer watches the menu bar or workbench changes at all; turning it on hooks in at once, turning it off takes the menu and the hooks away again.
- **Qt comes through FreeCAD's own PySide wrapper**, as FreeCAD's Addon Index asks, instead of importing PySide6 or PySide2 directly.
- **Every request goes through one helper that opens only http and https addresses**, so a mistyped or crafted server address cannot make the add-on read a `file://` path.
- **The manifest has tags and a description that says what the add-on does**, and the README's logo and links use full addresses, so they work in FreeCAD's Addon Manager too.
- **CI runs the Bandit security scan with the settings of FreeCAD's Addon Report**; the code is clean of findings, with each deliberate exception audited in a comment.

## [0.9.0]

**In short:** the first release of EasyPDM for FreeCAD as a workbench of its own, in place of the macros. Upload, Download, Log in and Log out from the EasyPDM menu and toolbar; a document panel beside the model tree with the item's record, revision, status and lock, and for an assembly the tree of its components marked current or outdated; an Upload that refuses work built on outdated files; the login kept in the system's secret storage; English, Polish and German.

![The EasyPDM workbench in FreeCAD: its menu, its toolbar and the document panel](https://raw.githubusercontent.com/wiki/pawelcel/EasyPDM-FreeCAD-Addon/images/workbench.png)

![The document panel for an assembly: one component has a newer file in EasyPDM](https://raw.githubusercontent.com/wiki/pawelcel/EasyPDM-FreeCAD-Addon/images/panel-assembly.png)

![Upload refusing to send work built on an outdated component](https://raw.githubusercontent.com/wiki/pawelcel/EasyPDM-FreeCAD-Addon/images/upload-blocked.png)

Step by step, with screenshots of where everything is: [the wiki](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki).

**Install:** Edit → Preferences → Addon Manager → Custom repositories, add `https://github.com/pawelcel/EasyPDM-FreeCAD-Addon` with branch `main`, then install EasyPDM in the Addon Manager and restart FreeCAD; or unpack the zip below into FreeCAD's `Mod` folder. Works with any EasyPDM server; signing in through the browser, "Open in browser" on the item itself and the outdated-component check need [EasyPDM 0.9](https://github.com/pawelcel/EasyPDM/releases).

### Added
- **Document panel.** EasyPDM → Document panel opens a dock beside the model tree showing the active document's item — record name, name, revision, status and who holds the lock — with buttons for Refresh, Open in browser (the item itself, on EasyPDM servers from 0.9), Lock, Release, Upload and Refresh drawing sheet. It follows the active document and asks the server only while it is open.
- **Locking** the active document's item, the same lock as in the browser; a refusal from the server (for example on a released item) is shown in words.
- **Refresh drawing sheet** fills the EasyPDM sheet with the item's current data without uploading the document.
- **Edit → Preferences → EasyPDM**: server address, download folder, the menu in every workbench, where the login is kept, and Log out.
- **The EasyPDM menu shows who is signed in, and to which server,** at its top.
- **An icon for each command** on the toolbar and in the menus.
- **Which components are outdated.** For an assembly, the document panel shows the tree of its components, each marked as the newest file in EasyPDM, changed here, not in EasyPDM yet, or with a newer file in EasyPDM (a new revision, or the same revision uploaded again), with who uploaded it and when, and who holds its lock. Upload writes a version stamp into each document it sends, so a file is recognised also after FreeCAD saves it again unchanged; files without one are recognised by their content. Needs an EasyPDM 0.9 server.
- **Upload refuses work built on outdated files.** When the document or one of its components is older than its file in EasyPDM, Upload stops before sending anything and lists them, so the newer files can be downloaded first instead of being overwritten or left out of the assembly.
- **One button for the lock, one for the account.** Lock for editing and Release lock are a single button in the toolbar, the menus and the panel, showing what a click does now and greyed out for a released or cancelled item or while someone else holds the lock; Log in and Log out are one button the same way.

### Security
- **The login token is kept in the system's secret storage.** DPAPI on Windows, the keychain on macOS and the Secret Service (KWallet, GNOME Keyring…) through `secret-tool` on Linux, per server, instead of FreeCAD's plain-text preferences. Without one it stays in the preferences, and the Report view says so once. A token left there by an earlier version is moved on first use, so nobody has to log in again.

### Changed
- **This repository is now the home of EasyPDM for FreeCAD.** The add-on and the macros it runs moved here from `EasyPDM.FreeCad/` in the EasyPDM repository, with their history, and this repository stopped being a generated copy: issues and changes belong here, and the add-on is released from here. It is laid out as FreeCAD's Addon Manager installs it (package.xml at the top, the code in `freecad/EasyPDM/`), so nothing has to be built.
- **The macros are no longer offered on their own; their code is now the add-on's modules.** `upload.py` and `download.py` hold what is particular to each, `common.py` what both used (settings, HTTP, login, translations), until now two copies of the same code; the drawing sheet is `sheet.py`, which `tools/build_templates.py` writes instead of copying a block into both macros. Install the add-on instead of the macro files.
- **Translations are Qt `.ts`/`.qm` files** in `freecad/EasyPDM/translations/`, as in FreeCAD itself, instead of tables in the code, so a translator needs no Python and a new language needs no code change (`tools/update_translations.py --add fr`). Everything follows FreeCAD's language; the sign-in dialog and the command tooltips are now translated too.
- **Upload and Download no longer open a folder-and-account window on every run.** Both use the download folder from Edit → Preferences → EasyPDM and ask for it once, with the system's folder picker, only while it is not set. Signing in and out and the server address belong to the menu and Preferences; when not signed in, Upload and Download start the same sign-in in the browser as EasyPDM → Log in, instead of the old user name and password window.
