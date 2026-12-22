# Finanzprognose

Eine selbst gehostete Web-App, die dir zeigt, wie viel Geld du in den kommenden Monaten haben wirst. Sie ersetzt das Excel-Sheet.

## Was die App kann

| Bereich | Funktion |
|---|---|
| **Konten** | Beliebig viele Konten (Giro, Tagesgeld, Depot …). Ein Konto lässt sich als **Rücklage** markieren: Geld für Unvorhergesehenes, das nicht verplant wird. |
| **Wiederkehrende Buchungen** | Einnahmen, Ausgaben und Umbuchungen zwischen Konten, die regelmäßig wiederkommen (monatlich, quartalsweise, jährlich …), mit Start- und optionalem Enddatum. Eigene Seite „Wiederkehrend“. |
| **Einmalige Buchungen** | Einzelne Zahlungen auf ein Konto oder von einem Konto weg (z. B. Steuererstattung, Urlaub, neue Waschmaschine) und einzelne Umbuchungen, mit einem Datum. Eigene Seite „Einmalig“ mit eigenem, kürzerem Formular. |
| **Anpassungen** | Änderungen ab einem Stichtag: neuer fester Betrag (z. B. Gehaltserhöhung) oder ein Prozentsatz, einmalig oder jedes Jahr erneut (z. B. Inflation) |
| **Ist-Stände** | Du trägst ab und zu den echten Kontostand ein. Die Prognose rechnet ab dort mit dem echten Wert weiter und zeigt dir, wie weit sie danebenlag. |
| **Prognose** | Diagramm (Überschuss pro Monat oder Kontostand) und Monatstabelle. Ein Klick auf einen Monat zeigt jede einzelne Buchung und die Ereignisse des Monats, und zu jedem Betrag steht, wie er zustande kommt. |

### Diagramm: Überschuss pro Monat

Ein Kontostand-Verlauf ist meist eine fast gerade Linie, weil die monatlichen Buchungen den Großteil ausmachen. Deshalb zeigt das Diagramm standardmäßig den **Überschuss pro Monat**: ein Balken pro Monat, Einnahmen nach oben, Ausgaben nach unten, und ein Strich für das, was am Ende übrig bleibt. Die Balken sind danach eingefärbt, wie planbar eine Buchung ist: monatlich wiederkehrend (grau), seltener wiederkehrend wie jährliche Versicherungen (orange), einmalig (lila) und – bei Rücklage-Konten – was in die Rücklage fließt (grün). Geschätzte Beträge sind heller, eingeschaltete optionale Posten gestrichelt. So fallen Monate mit Urlaub, Jahreszahlungen oder geänderten Einnahmen sofort auf.

Punkte über den Balken markieren **Ereignisse**: einmalige Buchungen, Anpassungen (z. B. Gehaltserhöhung), wiederkehrende Buchungen, die beginnen oder enden (z. B. Ende des Elterngelds). Die Monatsansicht listet sie unter „Ereignisse in diesem Monat“. Mit dem Knopf **Kontostand** wechselst du zur bisherigen Linien-Ansicht; die Wahl merkt sich dein Browser.

### Nachvollziehbarkeit: Warum ist ein Wert so, wie er ist?

In der Monatsansicht steht zu jeder Buchung, wie ihr Betrag entsteht:

```
15.07.  Lebensmittel                                −615,00 €
        ↳ Grundbetrag −600,00 €
        ↳ ab 01.01.2027: +2,5 %, jährlich – hier 1× angewendet → −615,00 € (Inflation)
        ↳ Kontostand danach: 10.873,00 €
```

Bei Ist-Ständen siehst du den prognostizierten Wert, den tatsächlichen Wert und die Abweichung. Ein Klick auf eine Buchung öffnet sie zum Bearbeiten.

### Feste und geschätzte Beträge

Nicht jede Ausgabe ist eine feste Abbuchung. Für Lebensmittel, Tanken oder Freizeit trägst du einfach einen Schätzwert als wiederkehrende Buchung ein (z. B. „ca. 450 € im Monat“) und stellst bei **Art** auf **Geschätzt**. Solche Beträge werden mit „≈“ angezeigt, und die Monatsansicht zeigt, wie viel der Einnahmen und Ausgaben geschätzt ist. Einzelne Einkäufe musst du nicht erfassen: Der nächste Ist-Stand gleicht die Schätzung mit der Wirklichkeit ab und zeigt die Abweichung. Unter „Gruppieren nach → Art“ siehst du feste und geschätzte Buchungen getrennt.

### Optionale Buchungen: noch nicht entschieden

Ein zweiter Urlaub, eine Renovierung, ein neues Abo – manches ist geplant, aber noch nicht beschlossen. Stelle solche Buchungen im Formular bei **Planung** auf **Optional – noch nicht entschieden**. Sie zählen dann zunächst nicht in der Prognose. Stattdessen erscheint auf der Prognose-Seite der Bereich **Optionale Posten** mit einem Haken pro Buchung: Was du anhakst, zählt mit, alles andere nicht. Eine gestrichelte Linie im Diagramm und die Zeile „mit allen optionalen Posten“ in der Monatsansicht zeigen jederzeit, wie es mit allen aussähe. Welche Haken gesetzt sind, merkt sich nur dein Browser; an den Daten ändert sich dadurch nichts.

### Rücklagen: Geld, das nicht verplant wird

Ein Notgroschen oder eine Reserve für Unvorhergesehenes soll nicht in die Planung einfließen. Setze beim Konto den Haken **Rücklage – nicht zum Verplanen**. Sobald es mindestens ein solches Konto gibt, zeigt die Prognose als Hauptwert das **verfügbare Geld** (alle anderen Konten): Diagramm-Hauptlinie und fette Tabellenspalte heißen „Verfügbar“, der Gesamtstand steht daneben. In der Monatsansicht steht, wie viel in die Rücklage gelegt („In Rücklage gelegt“) oder daraus entnommen wurde („Aus Rücklage entnommen“), und die Warnung vor einem negativen Stand bezieht sich auf das verfügbare Geld. Ohne Rücklage-Konten bleibt alles wie gewohnt.

### Datensicherheit

1. **Nichts wird gelöscht.** Datensätze lassen sich nur archivieren und jederzeit wiederherstellen. Die Datenbank selbst verbietet `DELETE` per Trigger.
2. **Lückenloses Änderungsprotokoll.** Jede Änderung wird mit Vorher- und Nachher-Zustand gespeichert, in derselben Transaktion wie die Änderung. Das Protokoll ist per Trigger unveränderlich. Jede einzelne Änderung lässt sich unter „Verlauf“ rückgängig machen. Auch das Rückgängigmachen wird protokolliert.
3. **Kein stilles Überschreiben.** Wurde ein Datensatz inzwischen woanders geändert (z. B. in einem zweiten Browser-Tab), lehnt die App das Speichern ab, statt die andere Änderung zu überschreiben.
4. **Beträge in ganzen Cent.** Dadurch entstehen keine Rundungsfehler durch Gleitkommazahlen.
5. **SQLite mit WAL und `synchronous=FULL`.** Jede gespeicherte Änderung steht sofort auf der Platte.
6. **Tägliche Sicherung aufs NAS** durch [app-host](https://github.com/Robert2611/app-host) (siehe unten).
7. **Passwortschutz** per HTTP Basic Auth.

## Betrieb mit app-host

Die App läuft unter [app-host](https://github.com/Robert2611/app-host), das mehrere Docker-Apps auf einer Debian-VM verwaltet. app-host übernimmt alles, was nicht zur Finanzprognose selbst gehört:

- **Installation und Updates:** In der Oberfläche von app-host wird die App aufgenommen (Image `ghcr.io/robert2611/finanzprognose`, Port 8080) und auf neue Versionen gebracht, auf Wunsch automatisch. Vor jedem Update sichert app-host die Datenbank.
- **Sicherung aufs NAS:** täglich um 03:00, wenn sich etwas geändert hat, nach `/mnt/app-backup/finanzprognose/`. Jede Sicherung ist eine neue Datei (Datenbank auf Integrität geprüft, dazu dieselben Daten als lesbares JSON) mit Eintrag in `backups.log`. Alte Stände werden nie gelöscht, und ohne eingebundenes NAS wird nichts gesichert. In app-host lassen sich Zeitpunkt und Regel ändern, Sicherungen per Knopf auslösen und prüfen.
- **Wiederherstellen:** siehe `docs/restore.md` im Repository von app-host. Für einzelne Fehler reicht meist **Verlauf → Rückgängig**.

Ist die letzte Sicherung fehlgeschlagen, das NAS nicht eingebunden oder app-host nicht erreichbar, zeigt die Finanzprognose oben eine rote Warnung mit einem Link zu app-host. Eine neuere Version wird blau angezeigt.

Beim Aufnehmen fragt app-host **Benutzername und Passwort** der Finanzprognose ab (HTTP Basic Auth). Die Datenbank liegt unter `/var/lib/app-host/apps/finanzprognose/data/finanzen.sqlite`, der Container läuft als Benutzer `app-host`.

Der Umzug einer älteren Installation unter `/opt/finanzprognose` (mit eigenem `install.sh` und eigener Sicherung) ist in [`docs/migrate-finanzprognose.md`](docs/migrate-finanzprognose.md) beschrieben.

---

## Zusätzlicher Schutz (empfohlen)

- **Snapshots auf dem NAS** für die Backup-Freigabe aktivieren, z. B. Synology Snapshot Replication oder ZFS-Snapshots. app-host hat Schreibzugriff auf den Backup-Ordner. Schreibgeschützte Snapshots schützen die Sicherungen auch dann, wenn der Server kompromittiert wird.
- **Proxmox-Backup (vzdump)** der VM einplanen.
- Die App **nicht ins Internet freigeben.** Für den Zugriff von unterwegs besser ein VPN wie WireGuard oder Tailscale nutzen.

## Bedienung in Kürze

1. **Konto anlegen** mit aktuellem Kontostand und Datum. Dieser Stand ist der Startpunkt der Prognose.
2. **Buchungen eintragen:** unter „Wiederkehrend“ Gehalt, Miete, Versicherungen, Abos, Sparraten (als Umbuchung); unter „Einmalig“ geplante Einzelausgaben und -einnahmen. In der Prognose legst du beides mit „+ Wiederkehrend“ bzw. „+ Einmalig“ an.
3. **Änderungen ab einem Datum** legst du über „Anpassungen“ an, nicht durch Ändern des Grundbetrags. Eine Änderung am Grundbetrag wirkt rückwirkend auf alle Termine.
4. Trage ab und zu (z. B. monatlich) einen **Ist-Stand** ein. So bleibt die Prognose an der Realität ausgerichtet, und du siehst, wie genau sie war.

Regeln der Berechnung:

- Ein Ist-Stand ist der Kontostand **am Abend** des Tages. Buchungen am selben Tag gelten als darin enthalten.
- Fällt ein Termin auf den 31. und der Monat ist kürzer, wird der Monatsletzte genommen.
- Anpassungen werden in zeitlicher Reihenfolge angewendet. Ein neuer fester Betrag ersetzt alle früheren Anpassungen.

## Entwicklung und Tests

Empfohlen ist ein **Dev-Container** (VS Code mit der Erweiterung „Dev Containers“ und Docker):

1. Ordner in VS Code öffnen und **„Reopen in Container“** wählen. Der Container bringt Python 3.13, installiert die Abhängigkeiten (`requirements-dev.txt`) und legt `data/status` an.
2. **F5** startet die App („Finanzprognose (dev)“, ohne Passwort). VS Code leitet Port 8000 weiter: `http://localhost:8000`. Haltepunkte funktionieren. Die Variante „with login“ startet die App mit Passwort `dev`.
3. Die Tests laufen im Testing-Panel von VS Code oder mit `pytest -q`.

**Claude Code im Dev-Container:** Die CLI (`claude`) und die VS-Code-Erweiterung sind im Container vorinstalliert. Beim ersten Mal im Terminal `claude` starten und im Browser anmelden (öffnet sich kein Browser, die angezeigte Login-URL manuell öffnen und den Code ins Terminal einfügen). Die Anmeldung und Einstellungen liegen im Docker-Volume `finanzprognose-claude-config` und bleiben bei „Rebuild Container“ erhalten. Zum Zurücksetzen das Volume löschen (`docker volume rm finanzprognose-claude-config`).

Die Entwicklungsdaten liegen in `./data` und sind nicht im Git. Ohne app-host fehlt die Statusdatei in `data/status`, deshalb zeigt die App lokal „app-host ist nicht erreichbar“.

Ohne Dev-Container: Python 3.13, `pip install -r requirements-dev.txt`, dann
`DB_PATH=./data/finanzen.sqlite APP_HOST_STATUS_DIR=./data/status BASIC_AUTH_PASSWORD= uvicorn app.main:app`.

Die API-Dokumentation findest du unter `/api/docs`.

### Release erstellen

1. Änderungen per Pull Request in `main` mergen (`main` ist geschützt, direkte Pushes sind nicht möglich).
2. Auf GitHub unter *Releases → Draft a new release* einen neuen Tag im Format `vX.Y.Z` anlegen (z. B. `v1.4.0`), Release-Notizen schreiben und veröffentlichen.
3. Der Workflow `.github/workflows/release.yml` führt die Tests aus, baut das Image und lädt es als `ghcr.io/robert2611/finanzprognose:vX.Y.Z` und `:latest` hoch.
4. app-host findet die neue Version beim nächsten Nachsehen (alle 6 Stunden, oder „Nach Updates suchen“) und installiert sie, wenn das automatische Update an ist.

Ein Release mit dem Haken **„Set as a pre-release“** (z. B. `v1.4.0-rc1`) bekommt kein `latest`. app-host bietet nur Versionen der Form `vX.Y.Z` an, also keine Vorabversionen.

Das Image enthält unter `/app-host/` die beiden Dateien, die app-host liest: `app.yaml` (Beschreibung: Port, Datenbank, Health-Check, Sicherungsregel, Einstellungen) und `compose.yml`. Sie liegen im Repository unter `app-host/`; ein Test prüft `app.yaml` gegen das Schema von app-host. Das Paket `app-host-client` (in `requirements.txt`) kommt aus einem Release von app-host; die Version dort mit app-host auf der VM mitziehen.
