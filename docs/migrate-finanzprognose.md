# Umzug zu app-host

Anleitung zum Abarbeiten von Hand, für eine VM, auf der die Finanzprognose noch in der alten Form läuft (`/opt/finanzprognose`, eigenes `install.sh`, eigene Sicherung nach `/mnt/nas-finanzen`, eigener Update-Timer) und auf der [app-host](https://github.com/Robert2611/app-host) schon installiert ist. Danach verwaltet app-host die Finanzprognose: Updates, Sicherung aufs NAS, Health-Check.

Die Daten bleiben erhalten: Die Datenbank wird nur kopiert, das Original bleibt bis zum Schluss unter `/opt/finanzprognose` liegen. Die alten Sicherungen auf dem NAS bleiben lesbar.

Alle Befehle laufen in einer Shell auf der VM.

## 0. Voraussetzungen

- app-host läuft (Oberfläche auf Port 8090), das NAS ist unter `/mnt/app-backup` eingebunden, und in der Übersicht steht keine Warnung.
- Die erste Version der Finanzprognose für app-host ist veröffentlicht (`v0.3.0` oder neuer). Die Versionen davor bringen keine `app.yaml` mit und lassen sich in app-host nicht aufnehmen.
- **Zugang zum Image:** Ist das Paket `finanzprognose` auf ghcr.io privat, braucht app-host einen ghcr-Token mit `read:packages`. Wurde bei der Installation von app-host `none` angegeben, entweder den Token nachtragen (`sudo bash install.sh --reconfigure`, mit dem `install.sh` von app-host) oder das Paket öffentlich machen (GitHub → Packages → finanzprognose → Package settings → Change visibility). Der Quellcode ist ohnehin öffentlich.
- Benutzername und Passwort der Finanzprognose bereitlegen. Sie stehen in der alten `.env`:

  ```bash
  sudo grep -E '^APP_(USER|PASSWORD)=' /opt/finanzprognose/.env
  ```

## 1. Letzte Sicherung mit der alten Version

1. In der alten Finanzprognose unter **Sicherung → Jetzt sichern** klicken. „Keine Änderungen“ ist auch in Ordnung: Dann gibt es schon eine Sicherung des aktuellen Stands.
2. Den automatischen Update-Dienst abschalten, damit er die alte Installation nicht wieder startet:

   ```bash
   sudo systemctl disable --now finanzprognose-update.timer finanzprognose-update.path
   ```

3. Die alte App anhalten und ihre Container entfernen. Das ist nötig, weil die neue Installation denselben Compose-Projektnamen `finanzprognose` und denselben Port 8080 nutzt. Die Daten unter `data/` bleiben dabei unverändert:

   ```bash
   cd /opt/finanzprognose
   sudo docker compose down
   ```

4. Die Datenbank in eine einzelne Datei bringen und prüfen. Die Datenbank läuft im WAL-Modus; der Checkpoint schreibt alles aus `finanzen.sqlite-wal` in die Hauptdatei, danach gibt es keine `-wal`- und `-shm`-Datei mehr:

   ```bash
   sudo python3 -c "import sqlite3; c = sqlite3.connect('/opt/finanzprognose/data/finanzen.sqlite'); print(c.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone(), c.execute('PRAGMA integrity_check').fetchone()[0]); c.close()"
   sudo ls -la /opt/finanzprognose/data/
   sudo sha256sum /opt/finanzprognose/data/finanzen.sqlite
   ```

   Die erste Zeile muss mit `ok` enden (`(0, 0, 0) ok`). In `data/` liegt `finanzen.sqlite` ohne `-wal` und `-shm`. Die Prüfsumme aufschreiben.

## 2. Datenbank in den Datenordner von app-host legen

app-host lässt einen vorhandenen Datenordner beim Aufnehmen unverändert (wie in `docs/restore.md` von app-host, Schritt 4.4):

```bash
sudo install -d -o app-host -g app-host -m 0750 /var/lib/app-host/apps/finanzprognose
sudo install -d -o app-host -g app-host -m 0700 /var/lib/app-host/apps/finanzprognose/data
sudo install -o app-host -g app-host -m 0600 /opt/finanzprognose/data/finanzen.sqlite /var/lib/app-host/apps/finanzprognose/data/finanzen.sqlite
sudo -u app-host sha256sum /var/lib/app-host/apps/finanzprognose/data/finanzen.sqlite
```

Die Prüfsumme muss gleich der aus Schritt 1 sein. Den Namen `finanzen.sqlite` gibt `database` in der `app.yaml` des Images vor.

Nur `finanzen.sqlite` umziehen. `backup_status.json`, `pre-update/` und `failed-update_*` gehören zur alten Sicherung und zum alten Updater und bleiben in `/opt/finanzprognose/data/`.

## 3. App in app-host aufnehmen

In der Oberfläche von app-host unter **App aufnehmen**:

- Image: `ghcr.io/robert2611/finanzprognose`
- Version: die neueste (`v0.3.0` oder neuer)
- Port: `8080`, damit Lesezeichen weiter stimmen
- Benutzername und Passwort: die Werte aus Schritt 0

app-host startet die App und wartet auf ihren Health-Check. Die App übernimmt die Datenbank und baut sie bei Bedarf um (Migration), wie bei jedem Update.

Das automatische Update zunächst aus lassen und erst nach Schritt 4 einschalten.

## 4. Prüfen

1. `http://IP-DER-VM:8080` im Browser öffnen und anmelden: Alle Konten, Buchungen und der Verlauf sind da. Die Menüpunkte „Sicherung“ und „Version“ gibt es nicht mehr, das macht jetzt app-host.
2. Spätestens nach einer Minute steht oben in der Finanzprognose keine rote Warnung. Steht dort „app-host ist nicht erreichbar“, hat app-host noch keine Statusdatei geschrieben: kurz warten und neu laden.
3. In app-host auf der Seite der Finanzprognose **Jetzt sichern** klicken. Danach liegen auf dem NAS eine Sicherung und ihr Export:

   ```bash
   ls -la /mnt/app-backup/finanzprognose/
   tail -n 1 /mnt/app-backup/finanzprognose/backups.log
   ```

4. In der Übersicht von app-host hat die Finanzprognose keinen Fehler.
5. Das automatische Update einschalten, wenn gewünscht. Die tägliche Sicherung um 03:00 ist schon eingestellt.

**Wenn etwas nicht klappt:** Die alte Installation ist unverändert. Die neue App anhalten und die alte wieder starten:

```bash
cd /var/lib/app-host/apps/finanzprognose
sudo -u app-host docker compose --project-name finanzprognose --file compose.yml --env-file .env down
cd /opt/finanzprognose
sudo docker compose up -d
sudo systemctl enable --now finanzprognose-update.timer finanzprognose-update.path
```

Was in der neuen Installation eingetragen wurde, fehlt dann in der alten.

## 5. Aufräumen, erst nach einigen Tagen

Wenn die Finanzprognose ein paar Tage unter app-host gelaufen ist und die täglichen Sicherungen in `/mnt/app-backup/finanzprognose/` ankommen:

1. Die Units des alten Update-Dienstes entfernen:

   ```bash
   sudo rm /etc/systemd/system/finanzprognose-update.timer /etc/systemd/system/finanzprognose-update.path /etc/systemd/system/finanzprognose-update.service
   sudo systemctl daemon-reload
   ```

2. Die alte NAS-Freigabe aushängen und ihre Zeile aus `/etc/fstab` entfernen. Die alten Sicherungen bleiben auf dem NAS liegen und sind dort weiter lesbar.

   ```bash
   sudo systemctl stop 'mnt-nas\x2dfinanzen.automount' 'mnt-nas\x2dfinanzen.mount'
   sudo cp -p /etc/fstab /etc/fstab.bak-finanzprognose-umzug
   sudo nano /etc/fstab          # die Zeile mit /mnt/nas-finanzen löschen
   sudo systemctl daemon-reload
   sudo rm /root/.smb-finanzprognose
   ```

   Die Zeile mit `/mnt/app-backup` (Kommentar `# app-host NAS`) gehört zu app-host und bleibt.

3. Die alten Dateien entfernen. Der Stand von vor dem Umzug liegt als letzte alte Sicherung (Schritt 1) auf dem NAS und als erste Sicherung von app-host in `/mnt/app-backup/finanzprognose/`:

   ```bash
   sudo rm -r /opt/finanzprognose
   ```

4. Alte Images entfernen. Die laufende Version nicht löschen; sie steht in app-host:

   ```bash
   sudo docker images ghcr.io/robert2611/finanzprognose
   sudo docker image rm ghcr.io/robert2611/finanzprognose:v0.2.0      # und weitere alte Versionen
   ```

5. Die Anmeldung von root bei ghcr.io aus der alten Installation wird nicht mehr gebraucht: `sudo docker logout ghcr.io`. app-host hat eine eigene.
