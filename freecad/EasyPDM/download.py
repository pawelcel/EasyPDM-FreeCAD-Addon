# -*- coding: utf-8 -*-
"""
OTWIERANIE Części/Złożeń z EasyPDM (pobiera z serwera i od razu otwiera w FreeCAD):
polecenie Download dodatku EasyPDM (dawniej makro EasyPDMDownload.FCMacro, stąd "makro" w
opisach niżej).

Logowanie i adres API są WSPÓLNE z upload.py (te same preferencje FreeCAD,
User parameter:BaseApp/EasyPDM) — zalogowanie się w jednym makrze starcza dla obu. Makro
potrzebuje własnej sesji, mimo że wybór elementu zapada w przeglądarce — to ono odpytuje,
czy przeglądarka już skończyła (GET /api/create-tickets/{ticket}), i to ono ściąga same
pliki (GET /api/attachments/{id}/file) — przeglądarka tylko WSKAZUJE co pobrać, nie
przesyła żadnych bajtów. Ta sama sesja loguje przeglądarkę automatycznie (GET
/api/auth/browser-login) — jedno logowanie w makrze, nie dwa osobne.

Co robi:
    1. Natywne okno pyta TYLKO o folder docelowy (domyślnie podpowiada ostatnio użyty,
       zapamiętany w preferencjach FreeCAD, z przyciskiem "..." do zmiany) i pokazuje
       konto/Wyloguj — dokładnie jak "Wyślij do PDM" w upload.py. WYBÓR,
       KTÓRĄ Część/Złożenie pobrać, zapada w PRZEGLĄDARCE SYSTEMOWEJ, nie tutaj: po
       zatwierdzeniu folderu makro od razu otwiera przeglądarkę, już zalogowaną (jednorazowy
       bilet logowania, nie sam token sesji makra), na pasku "oczekuje żądanie pobrania z makra CAD" (widoczny na
       każdym ekranie aplikacji webowej) z wyszukiwarką Części/Złożenia z CAŁEJ bazy (po
       numerze albo nazwie) — ten sam mechanizm co dogrywanie pliku do istniejącego
       elementu w upload.py, tu użyty do wskazania "co pobrać". Po zatwierdzeniu
       w przeglądarce, FreeCAD (okno "Czekam na przeglądarkę", odpytujące co ~2s, limit
       10 minut) samo wykrywa wybór i pobieranie zaczyna się automatycznie — nie trzeba
       wracać do FreeCAD ręcznie. Anulowanie w przeglądarce/oknie oczekiwania kończy makro
       bez pobierania niczego.
    2. Dla Złożenia: pobiera też WSZYSTKIE jego składniki rekurencyjnie (bezpośrednie dzieci,
       potem ich dzieci, i tak dalej — cały BOM), do TEGO SAMEGO folderu co plik główny.
       Bez tego złożenie zbudowane na odnośnikach App::Link do zewnętrznych, zapisanych
       plików (standard w workbenchu Assembly/Assembly4) nie miałoby czym się otworzyć —
       FreeCAD rozwiązuje te odnośniki dopiero przy otwieraniu dokumentu, więc pliki
       składników muszą już leżeć na dysku PRZED otwarciem pliku głównego.
    3. Dla każdego pliku: jeśli w folderze docelowym jest już plik o DOKŁADNIE tej samej
       nazwie (czyli tej samej rewizji) i tej samej treści co na serwerze — pomija. Plik,
       którego nikt nie ruszał od pobrania, podmienia na nowszy; plik zmieniony lokalnie
       tylko za zgodą, zachowując go obok pod inną nazwą (zob. _keep_local_work).
    4. Jeśli w folderze jest już plik tego samego elementu, ale w INNEJ (starszej) rewizji,
       a na serwerze jest nowsza — pyta, czy pobrać nowszą, zamiast cicho nadpisywać albo
       cicho zostawiać nieaktualny plik.
    5. Na końcu otwiera główny (wybrany) plik w FreeCAD (App.openDocument) — pliki składników
       zostają tylko na dysku, nie są automatycznie otwierane jako osobne dokumenty (dokładnie
       tak, jak FreeCAD sam otwiera złożenie: linkowane pliki wczytuje w tle, bez oddzielnych
       okien).

Skąd bierze pliki do pobrania:
    EasyPDM przechowuje AKTUALNY plik CAD Części/Złożenia jako załącznik (nie ma osobnego
    mechanizmu "plik elementu") — a przy KAŻDEJ wysyłce nowej rewizji poprzednia kopia
    ZOSTAJE (nowy załącznik obok starego, różne nazwy: "numer (nazwa).REWIZJA.rozszerzenie",
    ta sama konwencja co upload.py), więc historia rewizji jest w praktyce
    odtwarzalna z listy załączników. To makro rozpoznaje tę konwencję, żeby trafić w
    załącznik odpowiadający AKTUALNEJ rewizji elementu (item["revisionNumber"]) — jeśli
    element nigdy nie przeszedł przez żadne makro CAD (np. dograny ręcznie w aplikacji
    webowej, więc załączniki mają dowolne, oryginalne nazwy), bierze po prostu najnowiej
    wgrany załącznik jako najlepsze przybliżenie.

Ograniczenia (świadomie poza zakresem pierwszej wersji):
    - Wybór elementu (punkt 1) wymaga, żeby domyślna przeglądarka systemowa umiała otworzyć
      adres serwera PDM (ten sam, co adres API w preferencjach makra) — na typowej
      instalacji (klient i serwer w tej samej sieci) działa to bez dodatkowej konfiguracji.
      Okno oczekiwania w FreeCAD ma limit 10 minut — po przekroczeniu (albo Anuluj) makro
      kończy się bez pobierania niczego.
    - Nie próbuje pobierać KONKRETNEJ starszej rewizji — zawsze celuje w aktualną, a starsze
      lokalne kopie służą tylko do wykrycia "masz nieaktualną wersję" (patrz punkt 4).
    - Wszystkie pliki (główny + składniki) lądują płasko w JEDNYM folderze, bez odtwarzania
      struktury BOM jako podfolderów — to najbezpieczniejszy wybór dla odnośników App::Link
      zapisanych jako ścieżki WZGLĘDEM folderu dokumentu (typowe dla Assembly4), ale jeśli
      oryginalny model był budowany z plikami w osobnych podfolderach, odnośniki mogą mimo
      to nie rozwiązać się automatycznie — wtedy trzeba je poprawić ręcznie w FreeCAD
      (Assembly4 ma do tego narzędzie "Make link relative"/zmianę ścieżki).
    - Współdzielony komponent (użyty w kilku miejscach drzewa) pobierany jest tylko raz
      (rozpoznawany po ID elementu), tak samo jak w upload.py.
"""

import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import time
import zipfile
import uuid
import webbrowser
from urllib import error, request
from urllib.parse import urlencode
import FreeCAD as App
# FreeCAD's own Qt wrapper (Ext/PySide), as the Addon Index asks: it maps to PySide6 or PySide2.
from PySide import QtCore, QtWidgets

from . import net
from .common import (  # noqa: F401
    _auth_headers,
    _focus_browser_window,
    _show_on_top,
    api_get,
    api_get_binary,
    api_post_json,
    ensure_logged_in,
    get_base_url,
    inside,
    leaf_name,
    open_in_browser,
    revision_label,
    sanitize_filename,
    t,
    working_folder,
)
from .sheet import (  # noqa: F401
    refresh_sheets,
)


def build_browser_download_url(ticket):
    """Adres, pod którym otwiera się przeglądarka systemowa zamiast natywnej wyszukiwarki
    Części/Złożenia (zob. wait_for_ticket/main) — most logowania bilet->ciasteczko
    (GET /api/auth/browser-login) plus deep-link "?ticket=&mode=download"
    (pending-create-ticket.ts w aplikacji webowej) — "mode=download" mówi PendingTicketBanner,
    żeby od razu pokazać samą wyszukiwarkę (bez opcji "nowy element", nieistotnej przy
    pobieraniu) i pominąć checkbox STEP (dotyczy tylko wysyłania). Element wskazuje się przez
    POST /create-tickets/{ticket}/attach-existing — ten sam endpoint co przy dogrywaniu pliku
    w upload.py, tu użyty do czystego wskazania "co pobrać", bez tworzenia ani
    zmieniania niczego. "ticket" w query stringu /auth/browser-login (bilet logowania,
    jednorazowy, świeżo pobrany z POST /auth/browser-bridge-ticket -- NIGDY sam token sesji,
    żeby ten nie lądował w historii przeglądarki) to inny byt niż "ticket" wewnątrz
    zakodowanego "redirect" (bilet korelacji wyboru elementu, argument tej funkcji). Frontend
    i API dzielą jeden origin, więc "redirect" to zawsze ścieżka względna zaczynająca się od
    "/" — dokładnie to, co GET /auth/browser-login akceptuje."""
    redirect_path = "/?" + urlencode({"ticket": ticket, "mode": "download", "itemType": "drawing"})
    login_ticket = api_post_json("/auth/browser-bridge-ticket", {})["ticket"]
    login_params = {"ticket": login_ticket, "redirect": redirect_path}
    return f"{get_base_url()}/auth/browser-login?{urlencode(login_params)}"

# ============================================================================
# Postęp pobierania pokazywany w aplikacji webowej jako lista plików odhaczana w trakcie
# (zob. TransferProgressStore.cs / TransferProgressPanel.tsx). Bliźniacze do tych samych
# funkcji w upload.py.
#
# CELOWO nie korzysta z api_get: tamto rzuca wyjątkiem przy błędzie HTTP, a raportowanie
# postępu NIE MOŻE przerwać pobierania.
# ============================================================================

def _progress_send(method, path, payload):
    try:
        data = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        headers.update(_auth_headers())
        req = request.Request(get_base_url() + path, data=data, method=method, headers=headers)
        with net.urlopen(req, timeout=10):
            pass
    except Exception:
        pass

def progress_start(kind, entries):
    if not entries:
        return
    _progress_send("PUT", "/progress", {
        "kind": kind,
        "entries": [{"key": k, "label": l} for k, l in entries],
    })

def progress_mark(key, status):
    if key:
        _progress_send("PATCH", "/progress", {"key": key, "status": status})

# Użytkownik kliknął „Anuluj" w panelu postępu — zob. transfer_cancelled. Słownik, nie
# zwykła zmienna, żeby funkcje mogły go zmieniać bez `global`; przypisanie na poziomie modułu
# wykonuje się przy każdym uruchomieniu makra, więc stan nie przechodzi na kolejny bieg.
_CANCEL = {"requested": False}

def transfer_cancelled():
    """Czy użytkownik kliknął „Anuluj" w panelu postępu w przeglądarce.

    Serwer niczego sam nie przerywa — tylko zapisuje prośbę (POST /api/progress/cancel) — więc
    to makro pyta o nią przy każdym odpytaniu o formularz i przed każdym kolejnym plikiem. Plik,
    który akurat leci, zostaje dokończony: przerwanie w połowie zostawiłoby go uszkodzonego.

    Pierwsze „tak" jest zapamiętywane, żeby nie pytać serwera za każdym razem. Każdy błąd
    (brak połączenia, starszy serwer bez tego endpointu) znaczy „nie anulowano" — to wygoda,
    która nie ma prawa zatrzymać przesyłania."""
    if not _CANCEL["requested"]:
        try:
            probe = api_get("/progress/cancelled")
            if probe and probe.get("cancelled") == 1:
                _CANCEL["requested"] = True
                App.Console.PrintMessage(
                    "EasyPDM: anulowano w przegladarce -- zatrzymuje sie przed kolejnym plikiem\n"
                )
        except Exception:
            pass
    return _CANCEL["requested"]

def progress_finish():
    _progress_send("POST", "/progress/finish", {})

def _revision_attachment_pattern(item_number, name, number_label=None):
    """Regex dopasowujący własną konwencję nazewnictwa makr PDM: "numer (nazwa).REWIZJA."
    — grupa 1 to litera rewizji. Ta sama nazwa co nada upload.py (zob. tam
    _rename_and_upload) — dzięki temu pobieranie i wysyłanie zawsze się zgadzają."""
    # [A-Za-z]*0* przed numerem: nazwa moze miec literowy prefiks rodzaju i zera wiodace
    # (Ustawienia -> Nazewnictwo), a zalaczniki wgrane przed wlaczeniem tych ustawien maja
    # sam numer -- oba warianty musza pasowac, inaczej pobieranie przestaloby widziec
    # wlasne starsze pliki.
    # number_label: the number as the server shows it; a hexadecimal one ("E001F") does not
    # contain the decimal number at all.
    number = rf"[A-Za-z]*0*{item_number}"
    if number_label:
        number = rf"(?:{number}|{re.escape(number_label)})"
    return re.compile(
        rf"^{number}\s*(?:\({re.escape(sanitize_filename(name))}\))?\.([A-Za-z]+)\.",
        re.IGNORECASE,
    )

def _find_drawing(item, attachments):
    """The FreeCAD drawing sent for the item's current revision, or None. The list is oldest first."""
    for a in reversed(attachments):
        if a.get("role") == "drawing" and a["fileName"].lower().endswith(".fcstd") \
                and a.get("revisionNumber") in (None, item.get("revisionNumber")):
            return a
    return None

def _find_current_attachment(item, attachments):
    """Wybiera załącznik odpowiadający AKTUALNEJ rewizji elementu.

    Preferowana ścieżka: dokładne dopasowanie po item_attachments.revision_number --
    serwer oznacza nim każdy załącznik "cad"/"drawing" numerem rewizji elementu z chwili
    wgrania (migracja 049), więc to jest autorytatywne, bez zgadywania z nazwy pliku.
    Fallback (dla załączników wgranych PRZED istnieniem tej kolumny): dopasowanie po
    konwencji nazw makr PDM. Jeśli i to nie znajdzie nic (np. element dograny ręcznie w
    aplikacji webowej), bierze po prostu najnowiej wgrany załącznik (lista jest posortowana
    rosnąco po dacie) jako najlepsze przybliżenie.

    Rozważane są TYLKO załączniki z rolą "cad" (albo bez roli w ogóle -- starsze/ręcznie
    dograne pliki sprzed wprowadzenia ról, traktowane jako CAD dla wstecznej zgodności).
    Załączniki "step"/"pdf" to osobne eksporty do podglądu, nigdy pliki do otwarcia w CAD
    -- bez tego filtra powyższy fallback "najnowiej wgrany" mógł (i realnie potrafił, po
    dodaniu eksportu PDF, który wgrywa się na końcu) wybrać PDF zamiast właściwego pliku
    CAD, co kończyło się błędem przy próbie otwarcia go jako dokumentu FreeCAD."""
    # The item's CAD file comes first, and of those the FreeCAD one: an item can also hold the file
    # of another CAD program. A file without a role (a certificate, a data sheet) is taken only when
    # there is no CAD file at all. The caller refuses what is not an .FCStd.
    def of(role, own):
        return [a for a in attachments if a.get("role") == role
                and (not own or a["fileName"].lower().endswith(".fcstd"))]
    attachments = of("cad", True) or of(None, True) or of("cad", False) or of(None, False)
    if not attachments:
        return None

    wanted_revision = item.get("revisionNumber")
    if wanted_revision:
        # The list is oldest first; the newest of a revision is the current file, as the server sees it.
        for a in reversed(attachments):
            if a.get("revisionNumber") == wanted_revision:
                return a

    number = item.get("itemNumber")
    name = item.get("fileName", "")
    if number is not None:
        pattern = _revision_attachment_pattern(number, name, item.get("itemNumberLabel"))
        matches = []
        for a in attachments:
            m = pattern.match(a["fileName"])
            if m:
                matches.append((m.group(1), a))
        if matches:
            # Serwer wysyła gotowe "revisionLabel" obok "revisionNumber" (zob.
            # RevisionLabeling.cs) -- wolimy je od lokalnego przeliczenia, revision_label()
            # zostaje tylko jako fallback dla starszego serwera bez tego pola.
            wanted = (item.get("revisionLabel") or revision_label(item["revisionNumber"])).upper() if item.get("revisionNumber") else None
            for label, a in matches:
                if wanted and label.upper() == wanted:
                    return a
            return matches[-1][1]
    return attachments[-1]

def _local_revision_files(target_dir, item_number, name, number_label=None):
    """Lokalne pliki w target_dir pasujące do konwencji nazw TEGO elementu (dowolna
    rewizja) — do wykrycia "mam już starszą rewizję" (patrz _download_item)."""
    if item_number is None:
        return []
    pattern = _revision_attachment_pattern(item_number, name, number_label)
    result = []
    try:
        for fname in os.listdir(target_dir):
            m = pattern.match(fname)
            # Only designs: FreeCAD's own backup of one (.FCBak) is not a revision anybody has.
            if m and fname.lower().endswith(".fcstd"):
                result.append((m.group(1), os.path.join(target_dir, fname)))
    except OSError:
        pass
    return result

# ---- what the last download left in the folder
#
# The size of a file says nothing about whose version it is: a change that keeps the size passed for
# "current", and one that did not was overwritten without a word. So each downloaded file is
# remembered with its hash and the attachment it came from.

_XLINK_FILE = re.compile(rb'(<XLink\b[^>]*?\bfile=")([^"]+)(")')

# The answer to "replace the files changed here?", asked once in a run (this module is reloaded
# before each).
_REPLACE = {"answer": None}


def _known_path():
    return os.path.join(App.getUserAppDataDir(), "EasyPDM-downloads.json")


def _known_files():
    try:
        with open(_known_path(), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _file_hash(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _untouched(path):
    """The attachment id `path` was downloaded from, if the file is still as the download left it;
    else None. A file nothing is known about counts as touched."""
    known = _known_files().get(os.path.abspath(path))
    try:
        if isinstance(known, dict) and known.get("hash") == _file_hash(path):
            return known.get("attachment")
    except OSError:
        pass
    return None


def _downloaded(path):
    """Whether the file at `path` is one the download put there, and nobody has changed it since. Only
    such a file may be changed here (_flatten_xlinks)."""
    return _untouched(path) is not None and bool(_known_files()[os.path.abspath(path)].get("downloaded"))


def _remember(path, attachment_id, downloaded):
    """`downloaded`: the file came from the server; False for one found here with the same content.
    Failing to remember only means a question at the next download, so it never fails this one."""
    try:
        known = _known_files()
        known[os.path.abspath(path)] = {"hash": _file_hash(path), "attachment": str(attachment_id),
                                        "downloaded": downloaded}
        tmp = _known_path() + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(known, f, indent=1)
        os.replace(tmp, _known_path())
    except OSError as e:
        App.Console.PrintWarning("EasyPDM: could not remember the downloaded file: %s\n" % e)


def _same_design(path, content):
    """Whether the file at `path` is the server's `content`, apart from the folders in its links,
    which the download itself takes out (see _flatten_xlinks)."""
    def parts(source):
        with zipfile.ZipFile(source) as zf:
            return {
                i.filename: _XLINK_FILE.sub(
                    lambda m: m.group(1) + m.group(2).replace(b"\\", b"/").rsplit(b"/", 1)[-1] + m.group(3),
                    zf.read(i.filename))
                for i in zf.infolist()
            }
    try:
        with open(path, "rb") as f:
            local = f.read()
        return local == content or parts(io.BytesIO(local)) == parts(io.BytesIO(content))
    except (OSError, zipfile.BadZipFile):
        return False


def _keep_local_work(path, log):
    """Asks whether a file changed here may make way for the server's, and moves it aside when it
    may. False: leave it where it is."""
    if _REPLACE["answer"] is None:
        _REPLACE["answer"] = QtWidgets.QMessageBox.question(
            None,
            t("local_changes_title"),
            t("local_changes_body", file=os.path.basename(path)),
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No,
        ) == QtWidgets.QMessageBox.Yes
    if not _REPLACE["answer"]:
        log(t("log_local_kept", file=os.path.basename(path)))
        return False
    stem, ext = os.path.splitext(path)
    stamp = "%s %s" % (t("mine"), time.strftime("%Y-%m-%d %H.%M.%S"))
    mine = "%s (%s)%s" % (stem, stamp, ext)
    # Two in one second: os.rename would replace the first one on Linux.
    n = 2
    while os.path.exists(mine):
        mine = "%s (%s, %d)%s" % (stem, stamp, n, ext)
        n += 1
    try:
        os.rename(path, mine)
    except OSError as e:
        log(t("log_local_in_use", file=os.path.basename(path), error=e))
        return False
    log(t("log_local_moved", file=os.path.basename(mine)))
    return True


def _download_item(item, target_dir, log, downloaded=None):
    """Cienka nakładka na właściwe pobieranie, pilnująca wyłącznie listy postępu.

    Kluczem pozycji jest ID elementu — to samo, które zwrócił serwer w /descendants.
    Nakładka zamiast wstawek w środku, bo _download_item_inner ma pięć punktów wyjścia i
    może rzucić wyjątkiem; tutaj każda z tych ścieżek odhacza pozycję dokładnie raz, a
    nieudane pobranie zostaje na liście oznaczone jako błąd zamiast wisieć jako "w toku"."""
    progress_mark(item["id"], "active")
    try:
        result = _download_item_inner(item, target_dir, log)
        if result and downloaded is not None:
            downloaded.append(result)
    except Exception:
        progress_mark(item["id"], "failed")
        raise
    progress_mark(item["id"], "done" if result else "failed")
    return result

def _download_item_inner(item, target_dir, log, drawing=False):
    """Pobiera aktualny plik CAD Części/Złożenia `item` do target_dir (patrz reguły 3 i 4
    w docstringu modułu). Zwraca ścieżkę do pliku, który finalnie jest/zostaje w folderze
    (świeżo pobrany, już tam był, albo — gdy użytkownik odmówił pobrania nowszej rewizji —
    ta stara, którą i tak ma), albo None, jeśli nic nie udało się ustalić.

    `drawing`: the drawing sent for a part or an assembly as a file of its own, instead of the model."""
    number = item.get("itemNumber")
    name = item.get("fileName", "")
    label = f"{item.get('itemNumberLabel') or number}({name})"

    try:
        attachments = api_get(f"/items/{item['id']}/attachments") or []
    except Exception as e:
        log(t("log_no_attachments_list", label=label, error=e))
        return None

    drawing_item = item.get("itemType") == "drawing"
    current = _find_drawing(item, attachments) if drawing or drawing_item else _find_current_attachment(item, attachments)
    if current is None and drawing:
        return None
    if current is None:
        log(t("log_no_cad_files", label=label))
        return None

    # Dodatkowe zabezpieczenie NIEZALEŻNE od filtrowania po roli w _find_current_attachment
    # -- gdyby jednak trafił się załącznik z rolą "cad" (albo bez roli) o nieoczekiwanym
    # rozszerzeniu (np. ręcznie podmieniony w aplikacji webowej), makro odmawia otwarcia
    # go jako dokumentu FreeCAD zamiast wywalać się z niejasnym błędem natywnym.
    current_ext = os.path.splitext(current["fileName"])[1].lower()
    if current_ext != ".fcstd":
        log(t("log_wrong_format", label=label, ext=current_ext, fileName=current["fileName"]))
        return None

    # The name comes from the server: only its last part is used, and the result must stay in
    # the download folder (a name with a path would otherwise be written elsewhere).
    safe_name = leaf_name(current["fileName"])
    target_path = os.path.join(target_dir, safe_name) if safe_name else None
    if target_path is None or not inside(target_dir, target_path):
        log(t("log_unsafe_name", label=label, fileName=current["fileName"]))
        return None

    local = os.path.exists(target_path)
    came_from = _untouched(target_path) if local else None
    if came_from is not None and came_from == str(current["id"]):
        log(t("log_already_present", label=label))
        return target_path

    older = [
        (rev, path)
        for rev, path in _local_revision_files(target_dir, number, name, item.get("itemNumberLabel"))
        if path != target_path and not drawing
    ]
    if older and not local:
        rev_list = ", ".join(sorted({rev for rev, _ in older}))
        wanted = (item.get("revisionLabel") or revision_label(item["revisionNumber"])) if item.get("revisionNumber") else "?"
        answer = QtWidgets.QMessageBox.question(
            None,
            t("newer_revision_title"),
            t("newer_revision_body", label=label, rev_list=rev_list, wanted=wanted),
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
        )
        if answer != QtWidgets.QMessageBox.Yes:
            log(t("log_keeping_local_revision", label=label, rev_list=rev_list))
            return older[0][1] if len(older) == 1 else None

    log(t("log_downloading", file=current["fileName"]))
    try:
        content = api_get_binary(f"/attachments/{current['id']}/file")
    except Exception as e:
        log(t("log_download_error", label=label, file=current["fileName"], error=e))
        return None

    os.makedirs(target_dir, exist_ok=True)
    if local and came_from is None:
        if _same_design(target_path, content):
            _remember(target_path, current["id"], downloaded=False)
            log(t("log_already_present", label=label))
            return target_path
        if not _keep_local_work(target_path, log):
            return target_path
    # Whole or not at all: an interrupted write must not leave half a design under its name.
    fresh = target_path + ".download"
    try:
        with open(fresh, "wb") as f:
            f.write(content)
        os.replace(fresh, target_path)
    except OSError as e:
        if os.path.exists(fresh):
            os.remove(fresh)
        log(t("log_download_error", label=label, file=current["fileName"], error=e))
        return None
    _remember(target_path, current["id"], downloaded=True)
    log(t("log_saved", file=current["fileName"]))
    return target_path

def _flatten_xlinks(file_paths, log):
    """Przepina odnośniki App::Link na pliki leżące OBOK, w tym samym folderze.

    Pobieranie kładzie wszystko płasko w jednym folderze, ale złożenie pamięta ścieżkę
    sprzed wysyłki — jeśli komponenty były wtedy w podfolderze, w pliku zostaje
    `<XLink file="test/8(1ddd).A.FCStd" .../>`. FreeCAD rozwiązuje to WZGLĘDEM folderu
    złożenia, czyli szuka w `.../test/test/...` i zgłasza "Link not restored" oraz
    "Link broken!". Zgłoszone z praktyki: pobrane złożenie otwierało się bez komponentów.

    .FCStd to archiwum ZIP, a ścieżki odnośników to atrybut `file` elementów `<XLink>`
    w Document.xml. Obcinamy z nich katalog — i TYLKO wtedy, gdy plik o tej nazwie
    faktycznie leży w tym samym folderze. Dzięki temu odnośnik, którego nie pobraliśmy
    (coś spoza tego drzewa), zostaje nietknięty zamiast zostać wskazany w próżnię.

    Only files this download put there (_downloaded). One kept because it was changed here links to
    the components its owner chose; pointed at the ones beside it, it opened with other geometry.

    Zapis idzie przez plik tymczasowy i dopiero potem podmianę, żeby przerwanie w trakcie
    nie zostawiło uszkodzonego dokumentu. Każdy błąd jest połykany: to naprawa wygody, a nie
    część pobierania — nieudana nie może wywrócić tego, co już się udało ściągnąć."""
    repaired_total = 0

    for path in file_paths:
        if not path or not path.lower().endswith(".fcstd") or not os.path.exists(path):
            continue
        if not _downloaded(path):
            continue
        folder = os.path.dirname(path)
        try:
            with zipfile.ZipFile(path, "r") as zf:
                entries = [(i, zf.read(i.filename)) for i in zf.infolist()]
        except Exception as e:
            log(t("log_relink_failed", file=os.path.basename(path), error=e))
            continue

        changed = 0

        def fix(m):
            nonlocal changed
            stored = m.group(2).decode("utf-8", "replace")
            base = os.path.basename(stored.replace("\\", "/"))
            # Już płaski albo nie mamy takiego pliku obok -- nie ruszamy.
            if stored == base or not os.path.exists(os.path.join(folder, base)):
                return m.group(0)
            changed += 1
            return m.group(1) + base.encode("utf-8") + m.group(3)

        new_entries = []
        for info, data in entries:
            if info.filename.lower().endswith(".xml"):
                data = _XLINK_FILE.sub(fix, data)
            new_entries.append((info, data))

        if changed == 0:
            continue

        try:
            tmp = path + ".easypdm-relink"
            with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
                for info, data in new_entries:
                    zf.writestr(info.filename, data)
            came_from = _untouched(path)
            os.replace(tmp, path)
            if came_from is not None:
                _remember(path, came_from, downloaded=True)
            repaired_total += changed
            log(t("log_relinked", file=os.path.basename(path), count=changed))
        except Exception as e:
            try:
                os.remove(tmp)
            except Exception:
                pass
            log(t("log_relink_failed", file=os.path.basename(path), error=e))

    return repaired_total

def _download_children_recursive(item, target_dir, log, seen, downloaded=None):
    """Rekurencyjnie pobiera CAŁE drzewo składników Złożenia (bezpośrednie dzieci, potem
    ich dzieci, itd.) do target_dir — patrz punkt 2 w docstringu modułu. `seen` (zbiór ID
    elementów) chroni przed podwójnym pobraniem tego samego, współdzielonego komponentu."""
    try:
        rows = api_get(f"/items/{item['id']}/children") or []
    except Exception as e:
        label = f"{item.get('itemNumberLabel') or item.get('itemNumber')}({item.get('fileName')})"
        log(t("log_no_children_list", label=label, error=e))
        return
    # UWAGA: odpowiedź to lista {"item": {...}, "quantity": ..., "position": ...} — sam
    # element jest ZAGNIEŻDŻONY pod kluczem "item" (ta sama konwencja co childEntries
    # w item-detail-panel.tsx), NIE płaski obiekt jak w GET /api/items.
    for row in rows:
        # Anulowanie z przeglądarki: stop PRZED kolejnym plikiem. Powrót z rekurencji trafia
        # w pętli rodzica znowu tutaj i dostaje zapamiętaną odpowiedź — tak schodzi całość.
        if transfer_cancelled():
            return
        child = row["item"]
        if child["id"] in seen:
            continue
        seen.add(child["id"])
        _download_item(child, target_dir, log, downloaded)
        if child["itemType"] == "assembly":
            _download_children_recursive(child, target_dir, log, seen, downloaded)

def wait_for_ticket(ticket, timeout_seconds=600, raise_browser=False):
    """Czeka, aż element zostanie wskazany w przeglądarce — BEZ własnego okna. Odpowiednik
    (celowo zduplikowany, zob. LoginDialog wyżej) funkcji o tej samej nazwie w
    upload.py, gdzie stoi też pełne wyjaśnienie.

    W skrócie: okno „Czekam na przeglądarkę" powstawało zaraz po tym, jak przeglądarka
    dostała fokus, i Qt odbierało jej go z powrotem, przez co lista elementów lądowała ZA
    FreeCAD-em. Makra SolidWorks i Inventor nie mają tu żadnego okna — czekają, pisząc na
    pasku stanu, i tak jest teraz również tutaj.

    Zwraca dane biletu albo None, gdy upłynął czas oczekiwania."""
    import time

    status_bar = None
    try:
        import FreeCADGui as Gui

        status_bar = Gui.getMainWindow().statusBar()
        status_bar.showMessage(t("wait_ticket_status_download"))
    except Exception:
        status_bar = None

    try:
        deadline = time.time() + timeout_seconds
        polls = 0
        while time.time() < deadline:
            try:
                data = api_get(f"/create-tickets/{ticket}")
                if data and data.get("itemId"):
                    return data
            except Exception:
                # Chwilowy błąd sieci nie przerywa czekania — kolejny obieg spróbuje ponownie.
                pass

            # Przeglądarka otwarta przed chwilą przez open_in_browser: gdy już działała, nowa
            # karta mogła wylądować w tle (zob. _raise_via_kwin). Wyciągamy ją przy pierwszych
            # trzech odpytaniach — strona potrzebuje chwili, żeby załadować się i ustawić tytuł,
            # po którym okno jest rozpoznawane. Tylko trzy, żeby nie wyrywać fokusu komuś, kto
            # świadomie wrócił do FreeCAD-a.
            if raise_browser and polls < 3 and sys.platform.startswith("linux"):
                _focus_browser_window()
            polls += 1

            # Interfejs odświeżany dziesięć razy częściej niż odpytywanie serwera, żeby
            # FreeCAD nie stał zamrożony przez cały czas czekania.
            for _ in range(20):
                try:
                    QtWidgets.QApplication.processEvents()
                except Exception:
                    pass
                time.sleep(0.1)

        App.Console.PrintMessage(f"EasyPDM: {t('wait_timeout')}\n")
        return None
    finally:
        if status_bar is not None:
            try:
                status_bar.clearMessage()
            except Exception:
                pass

def _run_download(top_item, target_dir, log):
    """Faktyczne pobieranie + otwarcie, wydzielone z main() wyłącznie po to, żeby dało się
    je owinąć w jeden szeroki try/except (zob. main()) — błąd, którego nie przewidzieliśmy
    (np. nieoczekiwany kształt odpowiedzi API), ma się skończyć CZYTELNYM komunikatem
    z pełnym tracebackiem, a nie cichym zniknięciem makra bez żadnego okna na końcu
    (dokładnie to przydarzyło się w praktyce, zanim doszło to zabezpieczenie — zob. też
    poprawiony _download_children_recursive, gdzie leżała PIERWOTNA przyczyna)."""
    log(t("log_downloading_top", number=top_item.get("itemNumberLabel") or top_item["itemNumber"], name=top_item["fileName"], dir=target_dir))

    seen = {top_item["id"]}

    # Lista do panelu postępu. W odróżnieniu od wysyłki makro NIE zna jej z góry —
    # _download_children_recursive schodzi poziom po poziomie i w tym momencie nie wie, ile
    # plików będzie. Dlatego pytamy serwer o całe poddrzewo jednym zapytaniem; deduplikacja
    # po jego stronie odpowiada tej po "seen" tutaj, więc liczby się zgadzają.
    shown = []
    if top_item["itemType"] == "drawing":
        try:
            shown = [api_get(f"/items/{row['id']}") for row in api_get(f"/items/{top_item['id']}/drawing-links") or []]
        except Exception as e:
            log(t("log_no_children_list", label=top_item["fileName"], error=e))
    try:
        rows = api_get(f"/items/{top_item['id']}/descendants") or []
        for item in shown:
            rows += [r for r in api_get(f"/items/{item['id']}/descendants") or [] if r["id"] not in {x["id"] for x in rows}]
        progress_start("download",
                       [(r["id"], r.get("recordName") or r.get("fileName", "")) for r in rows])
    except Exception:
        pass

    downloaded = []
    top_path = _download_item(top_item, target_dir, log, downloaded)
    if top_item["itemType"] == "assembly":
        _download_children_recursive(top_item, target_dir, log, seen, downloaded)
    # A drawing comes with the models it shows: without them it opens with empty views.
    for item in shown:
        if transfer_cancelled():
            break
        if item["id"] in seen:
            continue
        seen.add(item["id"])
        _download_item(item, target_dir, log, downloaded)
        if item["itemType"] == "assembly":
            _download_children_recursive(item, target_dir, log, seen, downloaded)
    if top_item["itemType"] != "drawing" and not transfer_cancelled():
        path = _download_item_inner(top_item, target_dir, log, drawing=True)
        if path:
            downloaded.append(path)

    progress_finish()

    # Odnośniki muszą wskazywać na pliki leżące OBOK — wszystko pobraliśmy do jednego
    # folderu, więc ścieżka z podfolderem sprzed wysyłki rozwiązałaby się w próżnię.
    # Robione PRZED otwarciem dokumentu: po otwarciu FreeCAD ma już zepsute odnośniki
    # wczytane i samo przepisanie pliku na dysku niczego by nie naprawiło.
    _flatten_xlinks(downloaded, log)

    # Anulowane z przeglądarki: pobrane pliki zostają na dysku, ale dokumentu NIE otwieramy —
    # bez reszty komponentów złożenie otworzyłoby się z brakującymi odnośnikami.
    if _CANCEL["requested"]:
        log(t("log_cancelled_not_opened"))
        return

    if top_path and os.path.exists(top_path):
        try:
            opened = App.openDocument(top_path)
            log(t("log_opened", path=top_path))
        except Exception as e:
            opened = None
            log(t("log_open_failed", path=top_path, error=e))
        # The drawing sheet shows what EasyPDM knows now -- e.g. who approved the item after
        # it was released, which the file sent before release cannot carry. Only pages that
        # already use the EasyPDM sheet; nothing is added or asked here, and the file on disk
        # is left as downloaded (the document is just marked modified when the sheet changed).
        if opened is not None:
            try:
                if refresh_sheets(opened, top_item["id"]):
                    log(t("log_sheet_refreshed"))
            except Exception as e:
                App.Console.PrintMessage("EasyPDM: could not refresh the drawing sheet: %s\n" % e)
    else:
        log(t("log_no_main_file"))

def main():
    if not ensure_logged_in():
        return

    # Folder z preferencji (Edit > Preferences > EasyPDM > Download folder), pytany tylko raz,
    # póki nie jest ustawiony. KTÓRY element pobrać wybiera się w przeglądarce (zob.
    # build_browser_download_url), nie tutaj.
    target_dir = working_folder()
    if target_dir is None:
        return

    ticket = str(uuid.uuid4())
    try:
        url = build_browser_download_url(ticket)
        open_in_browser(url)
    except Exception as e:
        QtWidgets.QMessageBox.critical(None, t("pdm_title"), t("open_browser_failed", error=e))
        return

    ticket_data = wait_for_ticket(ticket, raise_browser=True)
    if ticket_data is None:
        # Upłynął czas oczekiwania — nic do pobrania.
        return

    try:
        top_item = api_get(f"/items/{ticket_data['itemId']}")
    except Exception as e:
        _show_on_top(QtWidgets.QMessageBox.Critical, t("pdm_title"), t("fetch_selected_item_failed", error=e))
        return
    if top_item is None:
        _show_on_top(QtWidgets.QMessageBox.Critical, t("pdm_title"), t("item_no_longer_exists"))
        return

    log_lines = []

    def log(msg):
        log_lines.append(msg)
        App.Console.PrintMessage(msg + "\n")

    try:
        _run_download(top_item, target_dir, log)
    except Exception:
        import traceback

        tb = traceback.format_exc()
        App.Console.PrintError(tb + "\n")
        _show_on_top(
            QtWidgets.QMessageBox.Critical,
            t("easypdm_error_title"),
            t("download_interrupted")
            + tb
            + t("log_so_far")
            + "\n".join(log_lines[-15:]),
        )
        return

    # Po „Anuluj" w przeglądarce bez okna na koniec — raport z biegu jest już w powiadomieniach,
    # tam, gdzie kliknięto. Zapis przebiegu został w Report View.
    if _CANCEL["requested"]:
        return
    _show_on_top(QtWidgets.QMessageBox.Information, t("easypdm_title"), "\n".join(log_lines[-25:]))
