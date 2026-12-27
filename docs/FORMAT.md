# Format des fichiers de la recNANO

Relevé sur une vraie carte et dans le code du logiciel officiel (`CarBox2.exe`), pour permettre l'interopérabilité.

## Vidéos : `dcim/AAAA-MM-JJ-HH-MM-SS[_G|_P].ts`

`_P` : vidéo protégée par un double appui sur le bouton (vérifié). `_G` : protégée par un choc (les deux fichiers `_G` d'une carte d'essai contiennent ses deux plus fortes secousses, environ 4,2 et 5,6 g entre deux mesures, avec la sensibilité 2). Les vidéos sont coupées toutes les 3 minutes.

MPEG-TS, paquets de 188 octets.

| PID | Contenu |
|---|---|
| `0x1011` | Vidéo H.264 (1280×720, à 25 ou 15 i/s selon la carte) |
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
| `savenergy.cfg` | `0x22BBCC44`, mode éco (secondes avant l'extinction de l'écran, 0 = jamais), XOR. Réécrit par le menu de la caméra | Carte |
| `video.vcf` et `.vcf2` | `0x115533AB`, 4 × qualité, 4 × images/s, 4 × valeur inconnue, XOR (56 octets) | Code et carte |
| `Volume.vum` | Texte, `01` ou `02` sur les cartes : sans doute le volume. Réécrit par la caméra | Carte |
| `camera1.cfg` et `.cfg2` | Registres du capteur d'image. **Ne pas modifier** | Carte |

Le logiciel officiel retire le fuseau horaire choisi avant d'écrire `cartime.cts`. Ce projet écrit l'heure locale, en supposant que la caméra n'applique pas de fuseau.

**Essais sur la caméra (version 2.1.0.1) :** avec `cartime.cts` et `.cts2` présents, l'horloge est restée au 01/02/2012, et les deux fichiers n'ont jamais été touchés. Le contenu suit pourtant le code du logiciel officiel. Celui-ci écrit toujours d'autres fichiers en même temps, dont `carboxsetting.cbs` : l'un d'eux est peut-être nécessaire. Autre piste : l'année écrite était 2026, et le menu de la caméra refuse les années après 2020. Le logiciel écrit donc maintenant l'année moins 10, ce qui reste à vérifier.

**Horloge :** le menu refuse les années après 2020, mais l'horloge passe bien toute seule du 31/12/2020 au 01/01/2021 et continue.

**Fichiers écrits par la caméra :** quand on la règle à la télécommande, elle réécrit `savenergy.cfg`, `Volume.vum` et `recaudio.acf`, sans toucher à `recaudio.acf2`.

Un exemple réel se trouve dans [`exemple-setting`](exemple-setting).
