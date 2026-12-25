# recNANO : notice et logiciel libre

La **RoadEyes recNANO** est une dashcam Full HD dont le site et le logiciel ont disparu. La caméra, elle, marche toujours.
Ce dépôt contient sa notice et un petit logiciel Windows / Linux pour lire ses vidéos et la régler.

- [Démarrage rapide](#démarrage-rapide)
- [Boutons, prises et voyant](#boutons-prises-et-voyant)
- [Lire les vidéos](#lire-les-vidéos)
- [Le logiciel](#le-logiciel)
- [Régler la caméra](#régler-la-caméra)
- [Problèmes courants](#problèmes-courants)
- [Caractéristiques](#caractéristiques)
- [Format des fichiers](docs/FORMAT.md)

> **État du projet :** la lecture des vidéos est testée sous Linux. L'écriture des réglages est testée sur une copie de carte, **pas encore confirmée sur la caméra**. Windows n'a pas encore été testé.

## Démarrage rapide

1. Insère une **carte SD de 32 Go maximum, classe 10**, jusqu'au clic. Formate-la en **FAT32**.
2. Branche le câble sur la prise USB de la caméra, puis sur l'adaptateur allume-cigare ou un chargeur USB **5 V / 1 A**.
3. La caméra s'allume et **enregistre toute seule**. Coupe l'alimentation pour l'éteindre.

Quand la carte est pleine, les vidéos les plus anciennes sont remplacées.

Dans une voiture, colle le support sur le pare-brise près du rétroviseur, sans gêner la vue, contact coupé. Règle l'angle, puis démarre.

## Boutons, prises et voyant

| Élément | Où | À quoi ça sert |
|---|---|---|
| **Bouton d'enregistrement d'urgence** | En façade, sous l'écran | Protège la vidéo en cours pour qu'elle ne soit pas effacée |
| **Voyant** | Sous l'écran | Rouge : la caméra enregistre |
| **Prise USB** | Au dos | Alimentation. Aucune connexion au PC détectée lors de nos essais |
| **Fente SD** | Sur le côté | Carte mémoire : appuyer jusqu'au clic |
| **Télécommande** | Fournie | Infrarouge (pas de Wi-Fi). Peut aussi déclencher l'enregistrement d'urgence |

- **Voyant qui clignote :** le guide n'en parle pas. Sur la recNEO, un modèle proche, un clignotement régulier est l'enregistrement normal et un clignotement rapide l'enregistrement d'urgence.
- **Chocs :** le capteur protège automatiquement les 30 secondes avant et après un choc.
- **Touches de la télécommande :** le guide officiel ne les décrit pas. Si tu as la télécommande, ouvre une *issue* avec une photo et ce que fait chaque touche.
- **À l'allumage**, l'écran affiche une version, par exemple `2.1.0.1`.

## Lire les vidéos

Éteins la caméra, mets la carte dans le PC et ouvre les fichiers `.ts` du dossier `dcim` avec [VLC](https://www.videolan.org/vlc/). Aucun autre logiciel n'est nécessaire.

- `2020-12-26-12-23-27.ts` : vidéo du 26 décembre 2020 à 12 h 23.
- `..._G.ts` ou `..._P.ts` : très probablement une vidéo protégée. Le sens exact de chaque lettre reste à confirmer.
- `2012-02-01-...` : l'horloge de la caméra n'est pas réglée.

## Le logiciel

Il affiche les vidéos avec la courbe du capteur de mouvement, les exporte en MP4 et le capteur en CSV, et règle la caméra. Il fonctionne dans le navigateur, reste sur ton PC et ne modifie jamais les vidéos.

**Il faut** [Python 3.10 ou plus récent](https://www.python.org/downloads/), et [ffmpeg](https://ffmpeg.org/download.html) pour lire les vidéos dans le logiciel. Les réglages marchent sans ffmpeg.

Télécharge le projet (**Code → Download ZIP**), décompresse-le, insère la carte, puis :

- **Windows :** double-clique sur `recnano.bat`. Le plus simple pour ffmpeg est de copier `ffmpeg.exe` dans le même dossier.
- **Linux :** `./recnano.sh`

Au lancement, le logiciel cherche une carte SD de la caméra. Pour lire des vidéos déjà copiées sur le PC, clique sur **Ouvrir un dossier**. Il regarde aussi dans les sous-dossiers, sur trois niveaux.

On peut aussi donner le dossier au lancement : `./recnano.sh /chemin/du/dossier`

## Régler la caméra

La caméra se règle **par la carte SD**, pas par le câble.

1. Fais d'abord filmer la caméra une minute avec la carte, pour qu'elle crée ses dossiers.
2. Mets la carte dans le PC, lance le logiciel et clique sur **Rechercher la carte**.
3. Ouvre **Réglages**, choisis, puis clique sur **Écrire sur la carte**.
4. Éjecte la carte proprement, remets-la et allume la caméra.

| Réglage | Remarque |
|---|---|
| Date et heure | Heure du PC, plus le délai choisi pour remettre la carte (60 s par défaut) |
| Son | Avec ou sans micro |
| Sensibilité aux chocs | De 0 à 5. Le sens exact des niveaux reste à vérifier |
| Luminosité de l'écran | De 32 à 128 par prudence. La plage réelle est inconnue |

Avant chaque écriture, les réglages présents sont copiés dans `recnano-sauvegardes`, dans ton dossier personnel. Pour revenir en arrière, recopie ces fichiers dans le dossier `setting` de la carte.

## Problèmes courants

- **La date est fausse :** règle-la avec le logiciel. Si l'heure est décalée d'un nombre d'heures rond, c'est sans doute le fuseau horaire : signale-le dans une *issue*.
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

- [Guide de démarrage officiel](https://www.manualslib.com/manual/3991828/Roadeyescams-Recnano.html) (ManualsLib)
- [Fiche produit officielle](https://web.archive.org/web/20230128002941/https://www.road-eyes.com/assets/PRODUCT-SHEET-RECNANO-EN.pdf) (Wayback Machine)
- [Logiciel Windows officiel](https://web.archive.org/web/20230128002625/https://www.road-eyes.com/assets/recNANO-player.zip) (Wayback Machine ; analysé, jamais exécuté par nos soins)

Projet indépendant, sans lien avec RoadEyes. Code sous [licence MIT](LICENSE).

**Tu veux aider ?** N'envoie pas tes vidéos en public : elles montrent des lieux, des visages et des plaques.
