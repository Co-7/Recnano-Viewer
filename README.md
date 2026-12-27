# recNANO : notice et logiciel libre

La **RoadEyes recNANO** est une dashcam Full HD dont le site et le logiciel ont disparu. La caméra, elle, marche toujours.
Ce logiciel lit ses vidéos et la règle, sous Linux et Windows. La notice de la caméra est plus bas.

> **Projet indépendant, sans aucun lien avec RoadEyes.** Le site et le logiciel officiels n'existent plus. Le but est de refaire marcher ces caméras au lieu de les jeter.

## Lancer le logiciel

**Linux**

```bash
git clone https://github.com/Co-7/Recnano-Viewer.git
cd Recnano-Viewer
./recnano.sh
```

**Windows**

1. Installe [Python](https://www.python.org/downloads/) en cochant « Add python.exe to PATH ».
2. Sur cette page, clique sur **Code → Download ZIP**, puis décompresse le fichier.
3. Double-clique sur `recnano.bat`.

La page s'ouvre toute seule dans ton navigateur. Mets la carte SD dans le PC et clique sur **Rechercher la carte**, ou sur **Ouvrir un dossier** si tes vidéos sont déjà copiées. Pour quitter, ferme le terminal.

**La vidéo ne s'affiche pas ?** Il manque sans doute `ffmpeg` :

- Fedora : `sudo dnf install ffmpeg-free`
- Ubuntu, Debian : `sudo apt install ffmpeg`
- Windows : télécharge [ffmpeg](https://ffmpeg.org/download.html) et copie `ffmpeg.exe` à côté de `recnano.bat`

> **Projet en test.** La lecture des vidéos marche sous Linux. La caméra filme normalement avec une carte réglée par ce logiciel, mais **elle a ignoré la date et l'heure** lors de notre essai. Windows n'a pas encore été essayé.

## La notice

- [Démarrer la caméra](#démarrer-la-caméra)
- [Boutons, prises et voyant](#boutons-prises-et-voyant)
- [La télécommande](#la-télécommande)
- [Lire les vidéos sans le logiciel](#lire-les-vidéos-sans-le-logiciel)
- [Le logiciel en détail](#le-logiciel-en-détail)
- [Régler la caméra](#régler-la-caméra)
- [Problèmes courants](#problèmes-courants)
- [Caractéristiques](#caractéristiques)
- [Format des fichiers](docs/FORMAT.md)
- [Guide officiel de RoadEyes (PDF, français et anglais)](docs/guide-officiel-recnano.pdf)

## Démarrer la caméra

1. Insère une **carte SD de 32 Go maximum, classe 10**, jusqu'au clic. Formate-la en **FAT32**, et pousse son petit verrou à l'opposé de « LOCK ».
2. Branche le câble sur la prise USB de la caméra, puis sur l'adaptateur allume-cigare ou un chargeur USB **5 V / 1 A**.
3. D'après le guide officiel, la caméra s'allume et **enregistre toute seule**. Coupe l'alimentation pour l'éteindre, et attends que l'écran s'éteigne avant de retirer la carte.

Quand la carte est pleine, les vidéos les plus anciennes sont remplacées.

Dans une voiture, colle le support sur le pare-brise près du rétroviseur, sans gêner la vue, contact coupé. Règle l'angle, puis démarre.

## Boutons, prises et voyant

| Élément | Où | À quoi ça sert |
|---|---|---|
| **Bouton d'enregistrement d'urgence** | En façade, sous l'écran | **Double appui** : protège la vidéo en cours pour qu'elle ne soit pas effacée. Le voyant clignote alors vite |
| **Voyant** | Sous l'écran | Rouge : la caméra enregistre |
| **Prise USB** | Au dos | Alimentation. Aucune connexion au PC détectée lors de nos essais |
| **Fente SD** | Sur le côté | Carte mémoire : appuyer jusqu'au clic |
| **Télécommande** | Fournie | Infrarouge (pas de Wi-Fi). Voir [La télécommande](#la-télécommande) |

- **Voyant qui clignote :** le guide n'en parle pas. Sur la recNEO, un modèle proche, un clignotement régulier est l'enregistrement normal et un clignotement rapide l'enregistrement d'urgence.
- **Ce qui est protégé :** la caméra coupe ses vidéos toutes les 3 minutes. Le double appui protège tout le morceau en cours, donc ce qui s'est passé avant et après, et son nom finit par `_P`.
- **Chocs :** d'après le guide, le capteur protège automatiquement les 30 secondes avant et après un choc. Lors de notre essai (sensibilité 2), un choc léger n'a rien déclenché.
- **À l'allumage**, l'écran affiche une version, par exemple `2.1.0.1`.

## La télécommande

<img src="docs/telecommande.jpg" alt="Télécommande de la recNANO : 18 touches rondes, 6 jaunes en haut et 12 grises en dessous" height="420">

Le guide officiel ne décrit pas les touches. La colonne « Essayé » indique celles testées sur une vraie caméra ; les autres sont **déduites des symboles**.

| Touche | Rôle | Essayé |
|---|---|---|
| **Mode** | Semble allumer ou éteindre l'écran de la caméra | Oui |
| **Playback** | Affiche la liste des enregistrements, pour les lire sur l'écran | Oui |
| **Stop** (en bas) | Arrête la lecture et revient à la liste | Oui |
| **▶** et **pause** (en bas) | Aucun effet constaté | Oui |
| **Menu** | Ouvre les réglages | Oui |
| **Flèches ▲ ▼ ◀ ▶** (au milieu) | Se déplacer dans le menu | Non |
| **Flèche retour** (au centre) | Valider ou revenir | Non |
| **Triangle rouge** | Enregistrement d'urgence, comme le bouton de la caméra | Non |
| **Haut-parleur +** et **−** | Volume | Non |
| **Haut-parleur barré** | Couper le son | Non |
| **Micro barré** | Couper ou remettre le micro | Non |
| **◀◀** et **▶▶** | Reculer et avancer dans une vidéo | Non |

### Le menu à l'écran

| Ligne | Ce qu'elle affiche |
|---|---|
| **N/P** | Norme vidéo : NTSC ou PAL. En Europe, laisse PAL |
| **Calendrier** | Date et heure. Sur la caméra testée, impossible de choisir 2021 ou une année suivante. **Astuce : règle l'année 10 ans en arrière** (2016 pour 2026), avec le bon mois, le bon jour et la bonne heure, puis ajoute 10 ans en lisant les vidéos |
| **Feuille verte** | Mode éco : délai en secondes avant l'extinction de l'écran, de 0 à 999. `000` : jamais |
| **i** | Version, par exemple `2.101` |

Si elle ne répond pas, change la pile et vise l'avant de la caméra, puis l'arrière : on ne sait pas encore où est le récepteur.

## Lire les vidéos sans le logiciel

Éteins la caméra, mets la carte dans le PC et ouvre les fichiers `.ts` du dossier `dcim` avec [VLC](https://www.videolan.org/vlc/). Aucun autre logiciel n'est nécessaire.

- `2020-12-26-12-23-27.ts` : vidéo du 26 décembre 2020 à 12 h 23.
- `..._P.ts` : vidéo protégée avec le bouton.
- `..._G.ts` : très probablement une vidéo protégée par un choc.
- `2012-02-01-...` : l'horloge de la caméra n'est pas réglée.

## Le logiciel en détail

Il affiche les vidéos avec la courbe du capteur de mouvement, les exporte en MP4 et le capteur en CSV, et règle la caméra. Il reste sur ton PC et ne modifie jamais les vidéos.

- Il demande Python 3.10 ou plus récent. `ffmpeg` sert seulement à lire et exporter les vidéos.
- **Ouvrir un dossier** regarde aussi dans les sous-dossiers, sur trois niveaux.
- On peut donner le dossier au lancement : `./recnano.sh /chemin/du/dossier`
- Si le port 8765 est pris : `./recnano.sh --port 8800`

## Régler la caméra

La caméra se règle **par la carte SD**, pas par le câble.

1. Si la carte est neuve, formate-la en FAT32. Le plus sûr est de la laisser d'abord filmer une minute dans la caméra, qui crée ses propres dossiers. Le logiciel sait aussi les créer sur une carte vide, mais ce n'est pas encore confirmé sur la caméra.
2. Mets la carte dans le PC, lance le logiciel et clique sur **Rechercher la carte**.
3. Ouvre **Réglages**, choisis, puis clique sur **Écrire sur la carte**.
4. Éjecte la carte proprement, remets-la et allume la caméra.

| Réglage | Remarque |
|---|---|
| Date et heure | **Ignoré par la caméra lors de notre essai.** Écrit l'heure du PC, plus le délai choisi pour remettre la carte |
| Son | Avec ou sans micro |
| Sensibilité aux chocs | De 0 à 5. Le sens exact des niveaux reste à vérifier |
| Luminosité de l'écran | De 32 à 128 par prudence. La plage réelle est inconnue |

Avant chaque écriture, les réglages présents sont copiés dans `recnano-sauvegardes`, dans ton dossier personnel. Pour revenir en arrière, recopie ces fichiers dans le dossier `setting` de la carte.

## Problèmes courants

- **La date est fausse :** sur la caméra testée, l'horloge repart au 1er février 2012 à chaque allumage, et le réglage par la carte est ignoré. Le menu de la télécommande permet de régler la date, mais pas au-delà de 2020 : mets l'année 10 ans en arrière (2016 pour 2026). On ne sait pas encore si ce réglage tient après une coupure. Si tu as trouvé mieux, explique comment dans une *issue*.
- **Impossible d'effacer ou de formater la carte :** elle est sans doute usée. Essaie un autre lecteur, puis remplace-la.
- **Vidéos mélangées ou illisibles :** c'est souvent la carte. Le logiciel signale les fichiers abîmés.
- **Le PC ne voit pas la caméra par USB :** c'est normal d'après nos essais. Passe par la carte SD.
- **La batterie est gonflée :** débranche la caméra, ne l'utilise plus et dépose-la dans un point de collecte.

La caméra n'est pas étanche.

> **Ne va pas sur l'ancien site road-eyes.com.** En décembre 2026, il redirigeait vers un site sans rapport avec la marque.

## Caractéristiques

| | |
|---|---|
| Vidéo | H.264, 1920×1080 ou 1280×720 (valeurs du fabricant) |
| Objectif | 3 mm, 120° en diagonale |
| Écran | 2,5 pouces |
| Capteur de mouvement | 3 axes |
| Carte | SD, 32 Go maximum, classe 10 |
| Alimentation | 5 V, 650 mA (prévoir 1 A) |
| Température | -10 à +60 °C |
| Dimensions | 8,45 × 5,05 × 3,9 cm, 105 g |

## Sources

- [Guide de démarrage officiel](docs/guide-officiel-recnano.pdf) (PDF, 2015), aussi sur [ManualsLib](https://www.manualslib.com/manual/3991828/Roadeyescams-Recnano.html)
- [Fiche produit officielle](https://web.archive.org/web/20230128002941/https://www.road-eyes.com/assets/PRODUCT-SHEET-RECNANO-EN.pdf) (Wayback Machine)
- [Logiciel Windows officiel](https://web.archive.org/web/20230128002625/https://www.road-eyes.com/assets/recNANO-player.zip) (Wayback Machine ; analysé, jamais exécuté par nos soins)

## Droits et marques

Ce projet n'est ni affilié à RoadEyes, ni approuvé par la marque. « RoadEyes » et « recNANO » appartiennent à leurs propriétaires et servent ici à désigner la caméra.

Le code est sous [licence MIT](LICENSE). Elle **ne couvre pas** le guide officiel, © 2015 RoadEyes SAS, tous droits réservés : il est gardé ici comme documentation, car le site d'origine a disparu. Si tu en détiens les droits et veux qu'il soit retiré, ouvre une *issue*.

**Tu veux aider ?** N'envoie pas tes vidéos en public : elles montrent des lieux, des visages et des plaques.
