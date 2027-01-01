# CS:S server: own plugins and map tools

Written for the CS:S test server that CS2 SoccerMod is compared with. Needs SourceMod; the password, admins and database settings of a server do not belong here.

| Plugin | What it does | Needs the bridge |
|---|---|---|
| `soccer_elo.sp` | ELO ranking with the CS2 rules, own SQLite file | yes |
| `soccer_ext.sp` | features of the CS2 server that SoMoE-19 lacks | yes |
| `soccer_replay.sp` | shot path and practice target | yes |
| `soccer_stadium.sp` | announcements and crowd sounds | yes |
| `soccer_hitlog.sp` | records every knife hit for replay (slot numbers only, no names or SteamIDs) | no |
| `ball_ab.sp`, `ball_bits.sp`, `hit_replay.sp` | measurements on an empty test server, never on one with players | no |

"Bridge" means the natives in `include/somoe19_bridge.inc`. They are provided by a modified SoMoE-19 soccer mod. That mod is somebody else's work without a stated licence, so it is not included; without it these four plugins do not load.

`maptools/uebertragen.py <xsl_b1.bsp> <target.bsp> <new.bsp>` carries the ball and its collision from XSL Stadium B1 into another compiled map whose pitch, goals and boards are in the same place. The maps are not included.

The file format of `hit_replay.sp` belongs to the CS:S ball helper, which is not part of this repository yet.
