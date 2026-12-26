# Format des fichiers de la recNANO

Relevé sur une vraie carte et dans le code du logiciel officiel (`CarBox2.exe`), pour permettre l'interopérabilité.

## Vidéos : `dcim/AAAA-MM-JJ-HH-MM-SS[_G|_P].ts`

`_P` : vidéo protégée par un double appui sur le bouton (vérifié). `_G` : très probablement protégée par un choc. Les vidéos sont coupées toutes les 3 minutes.

MPEG-TS, paquets de 188 octets.

| PID | Contenu |
|---|---|
| `0x1011` | Vidéo H.264 (1280×720 à 25 i/s sur la carte étudiée) |
| `0x1100` | Son AAC, 8 kHz |
| `0x1600` | Accéléromètre, en texte dans un PES privé (`0xBD`) |
| `0x1448` | Second flux vidéo, apparemment MPEG-4 (non exploité) |

L'accéléromètre donne environ une mesure par seconde : `X:-0.060547Y:-0.527344Z:-0.003906`.
Au repos, la norme vaut environ 0,5. On en déduit que **1 unité = 2 g**.

## Réglages : dossier `setting/`

Entiers 32 bits petit-boutistes. Le dernier est le **XOR de tous les précédents**.

| Fichier | Contenu | Source |
|---|---|---|
| `cartime.cts` et `.cts2` | `CARBOXTIME`, année-1900, mois-1, jour, heure, minute, seconde (1 octet chacun), XOR | Code |
| `recaudio.acf` et `.acf2` | `0x115533AA`, 0 ou 1, XOR | Code et carte |
| `gsensorlv.cfg` | `0x448812BA`, niveau (16 bits), second niveau (16 bits), XOR | Code et carte |
| `lcdbright.acf` | `0x22CB6758`, luminosité (96 sur la carte), XOR | Carte |
| `savenergy.cfg` | `0x22BBCC44`, 0 sur la carte, XOR | Carte |
| `video.vcf` et `.vcf2` | `0x115533AB`, 4 × qualité, 4 × images/s, 4 × valeur inconnue, XOR (56 octets) | Code et carte |
| `Volume.vum` | Texte, `02` sur la carte | Carte |
| `camera1.cfg` et `.cfg2` | Registres du capteur d'image. **Ne pas modifier** | Carte |

Le logiciel officiel retire le fuseau horaire choisi avant d'écrire `cartime.cts`. Ce projet écrit l'heure locale, en supposant que la caméra n'applique pas de fuseau.

**Essai sur la caméra (version 2.1.0.1) :** avec `cartime.cts` et `.cts2` présents, l'horloge est restée au 01/02/2012 sur deux allumages, et les deux fichiers n'ont pas été touchés. Le contenu suit pourtant le code du logiciel officiel. Celui-ci écrit toujours d'autres fichiers en même temps, dont `carboxsetting.cbs` : l'un d'eux est peut-être nécessaire.

Un exemple réel se trouve dans [`exemple-setting`](exemple-setting).
