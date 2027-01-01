# CS2 SoccerMod · XSL B1 Testversion 1.1 · Arena

## Ziel

Diese Anleitung beschreibt einen privaten CS2-Testserver für Linux x86-64 mit dem Testpaket der Mod. Der Server startet zuerst mit der normalen CS2-Ballphysik. Nach der Prüfung der Plugins wird das Testprofil aktiviert und sein Zustand nach einem Neustart kontrolliert. Konsole und RCON bleiben privat, Tokens und Passwörter gehören nicht in Testberichte.

Das Paket enthält das neu gebaute CounterStrikeSharp-Plugin, die unveränderte native Linux-Bridge und die Laufzeitdateien aus dem [MIT-Repository](https://github.com/Deidakom/CS2_Soccer_Mod/tree/caa74d46f7c40b476344671c6a4fc16dec4aa0f4). Der Quellstand ist `caa74d46f7c40b476344671c6a4fc16dec4aa0f4` plus `xsl-b1.patch`. Das Profil läuft mit der CS2-Physik. Es braucht keinen externen CS:S-Prozess und keine CS:S-Mapdatei.

## Vorbereitungen

1. Einen separaten Dienstbenutzer für den Server verwenden. CS2 Dedicated Server über SteamCMD, App 730, installieren. Den Server für die Installation stoppen. Vor Änderungen an einem bestehenden System den Spielordner und die Konfiguration sichern.
2. Zum aktuellen CS2-Build passende Versionen von [Metamod:Source 2.0 mit KHook](https://www.sourcemm.net/downloads.php?branch=dev), [CounterStrikeSharp mit .NET-10-Runtime](https://github.com/roflmuffin/CounterStrikeSharp/releases) und [MultiAddonManager](https://github.com/Source2ZE/MultiAddonManager/releases) installieren. Die DLL wurde gegen CounterStrikeSharp.API 1.0.375 gebaut. Das Projekt nennt Metamod Build 1469 und MultiAddonManager 1.6.1 als Referenz. Die Kompatibilität zum auf dem VPS installierten CS2-Build beim Start prüfen.
3. Das ZIP außerhalb des CS2-Verzeichnisses entpacken. Im Ordner mit `verify.sh` arbeiten. Beispiel für einen Server unter `/srv/cs2`, dessen `game/csgo` dem Dienstbenutzer gehört.

```bash
bash verify.sh
sudo env CS2_SERVER_ROOT=/srv/cs2 bash install.sh
```

Der mitgelieferte Installer setzt die Dateieigentümer anhand des Spielordners. Bei abweichendem Eigentümer zusätzlich `CS2_SERVER_USER` und `CS2_SERVER_GROUP` im Aufruf setzen. Nur der Installer braucht erhöhte Rechte. Das Plugin muss unter `game/csgo/addons/counterstrikesharp/plugins/SoccerModNativeHull/` in seine JSON-Dateien schreiben können. Bei Fehlern vor dem Start anhalten und die Sicherung prüfen.

4. Unter `game/csgo/cfg/` die mitgelieferten Beispiele prüfen. Die Einstellungen aus `examples/multiaddonmanager.cfg` in `multiaddonmanager/multiaddonmanager.cfg` übernehmen, besonders `mm_extra_addons "3811382872"` und `mm_block_disconnect_messages 0`. Die Vorgaben aus `examples/gamemode_casual_server.cfg` und bei Bedarf `examples/maps/` einarbeiten. Die bereitgestellte `soccermod_server.cfg` prüfen und beim Start ausführen. Bestehende eigene Konfigurationen beibehalten.
5. Als Dienstbenutzer starten. Die folgenden Parameter zum vorhandenen CS2-Startbefehl ergänzen.

```text
+game_type 0 +game_mode 0 +map de_dust2 +host_workshop_map 3811382872 +exec soccermod_server.cfg
```

## In der Serverkonsole prüfen

```text
meta list
css_plugins list
css_sm2cssball status
css_sm2ball_xsl status
```

Erwartet werden die SoccerMod Native Physics Bridge, CounterStrikeSharp, MultiAddonManager und ein geladenes CS2 SoccerMod. Die DLL trägt die Versionsbezeichnung des Basisprojekts. Der zusätzliche Befehl `css_sm2ball_xsl status` identifiziert diese Testversion. Bei einem unbekannten Befehl den DLL-Pfad, doppelte Installationen und die Startlogs prüfen.

Für den Vergleich muss `blocked=False` sein. Bei `blocked=True` prüfen, ob der externe CS:S-Ball angefordert wurde oder Football Mode aktiv ist. Für diesen Test beide deaktivieren. Bei einer frischen Installation werden `handling=improved`, `walls=True`, `impact=True` und `roll=True` angestrebt. Das Profil lässt diese Schalter unverändert.

## Vergleich und Rückweg

Mit dem normalen Ball beginnen. Zwischen den Testläufen bei ruhendem Ball außerhalb eines laufenden Matches in der Serverkonsole ausführen.

```text
css_sm2ball_xsl apply
css_sm2ball_xsl status
```

Erwartet werden `matches=True blocked=False backup=True`, sofern die zuvor geladenen Werte abwichen. Den Server einmal neu starten und den Status erneut prüfen. Kein automatisches `apply` in der Startkonfiguration eintragen. Das Plugin speichert die Einstellungen selbst.

Für den Rückweg zur vorherigen Abstimmung dienen diese Befehle.

```text
css_sm2ball_xsl restore
css_sm2ball_xsl status
```

Beim ersten Anwenden werden nur die 21 betroffenen Werte in `soccermod_before_xsl_b1_v1.json` neben der DLL gesichert. Erneutes Anwenden behält diese Sicherung. Restore setzt auch nachträgliche manuelle Änderungen an diesen 21 Werten zurück und entfernt nach Erfolg die Sicherungsdatei. Andere Regler bleiben erhalten. Bei einer beschädigten Sicherung stoppt das Umschalten. Für einen vollständigen Rückbau nach Restore den Dienst stoppen und den vor der Installation gesicherten Stand zurückspielen.

## Spieltest mit zwei echten Spielern

Pro Variante dieselbe Map, denselben Anlauf und möglichst denselben Ping verwenden. Jeden Versuch fünfmal wiederholen und auffällige Szenen mit Zeitstempel, Ping und Sicht beider Spieler festhalten.

| Situation | Beobachtung |
|---|---|
| Gehen, Sprint, seitliches Antippen, Richtungswechsel | Abstand zum Ball nach dem ersten Kontakt, Hängenbleiben, ungewollte zweite Beschleunigung |
| Flacher Pass, Rechtsklick, Lupfer und Volley | Abflugwinkel, Höhe und Reichweite, verschluckte Treffer |
| Zwei Spieler am Ball, Block nach dem Schuss | Doppelimpulse, Trefferreihenfolge, doppelte Sounds und Touch-Statistik |
| Ball fällt zu Boden, rollt aus oder trifft die Bande | Sprunghöhe, Ausrollstrecke und Richtung des Abprallers |
| Torwart, Pfosten, Pause, Tor und neuer Anstoß | Fehlende oder doppelte Tore, Bewegung nach Reset, festhängender Ball |

Mit einem zweiten Ping-Bereich und anschließend im 6 gegen 6 wiederholen. Bei reproduzierbaren Fehlern zum Ausgangsprofil wechseln und denselben Versuch wiederholen. Für den Bericht die Plugin-Versionen, Statusausgaben, relevante Serverlogs und Abweichungen sammeln.

## Grenzen und Prüfstand

Bei frontalem Anlauf mit 250 Units/s ergibt das Profil rechnerisch 180 für den Ball und 50 für den Spieler vor weiteren Engine-Effekten. Das Projekt dokumentiert 179 und 47 als CS:S-Referenz. Die Anschubhilfe beginnt bei 40 und läuft mit zunehmendem Balltempo bis 15 Units/s aus. Das Duellfenster von 50 ms, die zwei Bewegungssamples, der Volleyfaktor 1 und die Rollabstimmung sind Testwerte. Die Bodenhilfe mit 0,17 hebt schwächere Abpraller an. Stärkere Engine-Abpraller können bestehen bleiben. Spielerhüllen, Netzcode, Torerkennung und die Vergabe gleichzeitiger Messertreffer folgen weiterhin dem Basisprojekt.

Die DLL wurde mit .NET 10 und CounterStrikeSharp.API 1.0.375 gebaut. Der komplette .NET-Testlauf und die isolierten Balltests mit der API 1.0.381 bestehen. Bei Node sind 209 von 228 Tests bestanden. Alle 19 verbleibenden Fehler traten schon im Ausgangsstand auf. Mehrere Quelltexttests wurden auf die im Projekt dokumentierten Vorgaben aktualisiert. Der Anstoßtest simuliert den Status eines anstehenden Neustarts. Ergebnisse und offene Tests stehen in `TESTS.txt`.

Der Workshop-Link lieferte HTTP 403. Die Prüfung umfasst den Mod, den Arena-Generator und vorhandene Messprotokolle. Die aktuelle Workshop-VPK, Hammer-Quelldateien, laufende Serverphysik und sichtbare Animationen konnten hier nicht geprüft werden.

### Quellstand reproduzieren

Im sauberen Checkout des oben genannten Commits den Patch aus dem entpackten Paket anwenden. Das setzt das .NET-10-SDK voraus.

```bash
git apply /pfad/zum/paket/xsl-b1.patch
dotnet build src/server-plugin/SoccerModMvp/SoccerModMvp.csproj -c Release
dotnet run --project test/managed/ActivityTests.csproj -c Release -- --xsl
```
