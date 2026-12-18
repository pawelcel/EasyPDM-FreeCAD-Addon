# EasyPDM für FreeCAD — Dokumentation

[English](README.md) | [Polski](README.pl.md) | **Deutsch**

Wie man das Add-on installiert und benutzt, mit Bildschirmfotos, steht im Wiki (auf Englisch):

- [Installation](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki/Installation) — Addon Manager, Serveradresse, Ordner
- [Signing in](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki/Signing-in) — Anmeldung im Browser bestätigt, FreeCAD sieht kein Passwort
- [Upload and Download](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki/Upload-and-Download) — Teile, Baugruppen, Zeichnungen, neue
  Revisionen, veraltete Komponenten, das Zeichnungsblatt
- [Document panel](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki/Document-panel) — das Element des offenen Dokuments und seine Komponenten

Womit es sich verbindet und was es speichert: [README](../README.md#what-it-connects-to). Wie Upload
und Download intern arbeiten, ihre Grenzen und was geprüft wurde:
[DEVELOPMENT.md](DEVELOPMENT.md) (auf Englisch).

## Zeichnungsblatt mit Schriftfeld

Die Blätter A3, A2 und A1 (`templates/EasyPDM_A3_Landscape.svg` und die anderen) werden bei
Upload, bei Download und mit **EasyPDM → Refresh drawing sheet** aus EasyPDM ausgefüllt:
gezeichnet / freigegeben (vom Server bei Prüfung und Freigabe in die PDF geschrieben), Benennung
mit Übersetzungen, Zeichnungsnummer, Revision, Werkstoff, Masse, Firma und Logo, Maßstab und
Blatt, eine Bearbeitungstabelle, eine Revisionstabelle und auf Baugruppenzeichnungen eine
Stückliste mit danach nummerierten Positionsnummern. Eine Zeichnung beginnt mit **TechDraw →
Insert page using template** und einem dieser Blätter; der nächste Upload füllt es aus.

### Eigene Vorlagen

Eine eigene Vorlage funktioniert auch, wenn sie ihre Felder wie die EasyPDM-Vorlage benennt
(`pdm_name`, `pdm_drawn_by`, `pdm_label_name`, …) und für Tabellen und Logo leere Gruppen mit den
ids `pdm_processes`, `pdm_revisions`, `pdm_bom` und `pdm_logo` und denselben `data-*`-Positionen
hat. Felder, die nicht `pdm_*` heißen, behalten ihren eingegebenen Text.
