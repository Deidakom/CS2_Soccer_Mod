# Update · XSL B1 Arena 1.1

Ziel ist ein privater Test auf [soccer_soccermod_arena](https://steamcommunity.com/sharedfiles/filedetails/?id=3811382872). Dieses Paket enthält die bisherigen XSL-Einstellungen und die Arena-Korrekturen. Die Workshop-Dateien bleiben unverändert.

## Installation über Testversion 1

1. Im entpackten Paket `bash verify.sh` ausführen. Für einen neuen Server die vollständige Anleitung in `README-DE.md` verwenden.
2. Testserver stoppen. Pluginordner und Konfiguration außerhalb der aktiven Pluginverzeichnisse sichern. Nur die folgende Datei aus dem Paket unter demselben relativen Pfad ersetzen. Dateirechte und Besitzer beibehalten.

   `game/csgo/addons/counterstrikesharp/plugins/SoccerModNativeHull/SoccerModNativeHull.dll`

3. Alle JSON-Dateien, die native Bridge und den Workshop-Cache beibehalten. Server starten und die Arena laden. In der Serverkonsole prüfen.

```text
meta list
css_plugins list
css_sm2ball_xsl status
css_sm2goal_measure
css_sm2net
css_sm2pitch
```

Der Status muss `Arena fix 1.1`, `map=soccer_soccermod_arena` und `arena=True` anzeigen. Die Profilkennung bleibt `XSL B1 v1`, damit das bisherige Backup verwendbar bleibt. Bei `matches=True` ist ein erneutes Anwenden überflüssig. Die Korrekturen greifen auch ohne aktives XSL-Profil für die normale CS2-Ballphysik. Der separate CS:S-Hilfsprozess übernimmt seine eigene Torerkennung.

## Vor dem ersten Match

- Beide Tore bei freiem Torraum messen. Im Serverlog die Zeilen `goal_measure`, `goal_measure_post` und `goal_measure_depth` sichern. Die obere und untere Kante der Querlatte sind verschiedene Messwerte. Für die Zählung prüft die Mod die Unterkante.
- Ausgangsannahme nach Arena-Generator und früheren Messungen des Basisstadions gemäß `docs/releases/v1.1.0.md` und `tools/arena/apply-arena-vmap.mjs` im Quellprojekt. Die Toröffnung reicht etwa bis X = ±127. Die Pfostenmitte liegt bei |Y| = 1388, die angenommene hintere Rahmenkante bei 1391. Die Erkennungsebene liegt mit 15 Units Ballradius und Standardtiefe bei 1406. Diese Maße im Live-Test mit der geladenen Map abgleichen. Auch die sichtbare Bodenmarkierung mit dem Rahmen vergleichen, da der Generator die Tore um sieben Units verschiebt und die Linien unverändert lässt.
- Die Mod interpretiert auf der Arena die gespeicherten alten Standardwerte 200 für Halbbreite und 1400 für die Grundlinie als unkalibriert. Das gilt auch bei manueller Eingabe dieser exakten Werte. Andere Kalibrierungen bleiben erhalten. Die Konsole zeigt die effektiven Werte. Keine pauschale Kalibrierung auf Verdacht. Die Torwartzone orientiert sich ebenfalls an der effektiven Linie.
- Im Warmup ohne Spieler vor dem Tor und bei freigegebenen Toren einzeln mit `css_sm2net shoot 800 0 40 150`, dann mit `css_sm2net shoot 800 160 40 150` und `css_sm2net shoot 800 -160 40 150` testen. Nur der zentrale Schuss soll zählen. Für jeden Versuch den Reset abwarten. Die Gegenrichtung zusätzlich manuell testen.
- Mit zwei Spielern Anstoß, Halbzeit, Respawn, Torwartwechsel, Hocken unter einem hohen Ball und seitliche Bewegung am Netz testen. Bei aktivem dynamischem Netz gleichzeitig einen Trainingsball abprallen lassen. Ein Ball im Netz darf die Boden- oder Bandenhilfe eines anderen Balls nicht sperren.
- Beim Wechsel der Beinanzeige und der Teamfarbe darf das identische Modell nicht erneut gesetzt werden. Auf eingefrorene Animationen, Gleitbewegungen und fehlende Trikots achten. Bei fehlenden Modellen zuerst die Workshop-Einbindung prüfen. Die Mod nutzt weiterhin die vorliegenden Modellanimationen.
- Auf dem Feld die Mittellinie, vier Ecken, Banden und beide Torräume mit und ohne Rasendesign ablaufen. Die Rasendesigns werden ohne eigene Kollision erzeugt. Abweichungen mit Position, Video und Konsolenausgabe dokumentieren.

## Rückbau

`css_sm2ball_xsl restore` setzt ausschließlich die 21 Profilwerte zurück. Für den Rückbau der Codeänderungen den Server stoppen und die vorherige DLL aus der Sicherung wiederherstellen. Der Patch im Paket ist kumulativ ab dem Originalstand, nicht zusätzlich auf den Patch von Version 1 anwenden.
