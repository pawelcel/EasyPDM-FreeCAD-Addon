# EasyPDM dla FreeCAD — dokumentacja

[English](README.md) | **Polski** | [Deutsch](README.de.md)

Jak zainstalować i używać dodatku, ze zrzutami ekranu, jest w wiki (po angielsku):

- [Installation](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki/Installation) — menedżer dodatków, adres serwera, folder
- [Signing in](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki/Signing-in) — logowanie zatwierdzane w przeglądarce, FreeCAD nie widzi hasła
- [Upload and Download](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki/Upload-and-Download) — części, złożenia, rysunki, nowe rewizje,
  nieaktualne komponenty, arkusz rysunkowy
- [Document panel](https://github.com/pawelcel/EasyPDM-FreeCAD-Addon/wiki/Document-panel) — pozycja otwartego dokumentu i jego komponenty

Z czym się łączy i co zapisuje: [README](../README.md#what-it-connects-to). Jak Upload i Download
działają w środku, ich ograniczenia i co sprawdzono: [DEVELOPMENT.md](DEVELOPMENT.md) (po angielsku).

## Arkusz rysunkowy z tabelką

Arkusze A3, A2 i A1 (`templates/EasyPDM_A3_Landscape.svg` i pozostałe) wypełniają się z EasyPDM
przy Upload, przy Download i po **EasyPDM → Refresh drawing sheet**: narysował / zatwierdził
(serwer wpisuje je do PDF przy sprawdzeniu i wydaniu), nazwa z tłumaczeniami, numer rysunku,
rewizja, materiał, masa, firma i logo, skala i arkusz, tabela obróbek, tabela rewizji, a na
rysunkach złożeń lista części z odnośnikami numerowanymi według niej. Rysunek zaczyna się przez
**TechDraw → Insert page using template** i wybór jednego z nich; następny upload go wypełni.

### Własne szablony

Własny szablon też działa, jeśli nazywa pola jak szablon EasyPDM (`pdm_name`, `pdm_drawn_by`,
`pdm_label_name`, …), a na tabele i logo ma puste grupy o id `pdm_processes`, `pdm_revisions`,
`pdm_bom` i `pdm_logo` z tymi samymi pozycjami `data-*`. Pola, które nie są `pdm_*`, zachowują to,
co w nie wpisano.
