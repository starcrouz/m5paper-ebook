# Liseuse M5Paper en français

Fork francisé de [zsyai/m5paper-ebook](https://github.com/zsyai/m5paper-ebook), une liseuse TXT / EPUB pour le
**M5Paper v1 et v1.1** (ESP32 + écran e-ink 4,7" 540×960).

Le projet d'origine est pensé pour le chinois. Ce fork, sur la branche `fr`, ajoute :

- **Interface entièrement en français** : menus, réglages, dialogues, mode d'emploi intégré et page web de transfert.
- **Coupure des lignes entre les mots** : le texte latin ne se coupe plus au milieu d'un mot. Le chinois, le japonais et le
  coréen gardent la coupure caractère par caractère.
- **Césure française** : un mot trop long pour la fin de ligne est coupé entre deux syllabes, avec un trait d'union
  (« chu-chotement »). Les règles suivies :
  - les groupes bl, br, ch, gn, ph, tr… restent ensemble, comme qu ou gu devant une voyelle ;
  - il reste au moins 2 lettres avant la coupure et 3 après ;
  - un mot n'est jamais coupé juste après une apostrophe (« l' », « qu' »).
- **Ponctuation française** : « : », « ? », « ! » et « » » ne commencent jamais une ligne, et les espaces insécables sont
  respectées.
- **Police intégrée complétée** : accents (é, è, ç, œ, À…), guillemets « », tirets, points de suspension et symbole €.
- **Compilation reproductible** : la plateforme est fixée à `espressif32@6.10.0`, car la version courante ne compile plus.

Le reste vient du projet d'origine : EPUB 2/3 et TXT, sommaire, tri de la bibliothèque, polices TTF/OTF sur la carte SD,
quatre orientations, zones tactiles configurables, page auto, veille profonde ou légère, fond d'écran de veille, transfert
Wi-Fi.

> [!NOTE]
> Le texte n'est pas justifié : il est aligné à gauche. La césure s'appuie sur des règles de syllabation, pas sur un
> dictionnaire. Elle est donc juste dans l'immense majorité des cas, mais pas infaillible.

## Installation

### Compiler et flasher

1. Installe PlatformIO :
   ```bash
   pip install -U platformio
   ```
2. Clone ce fork sur la branche `fr` :
   ```bash
   git clone -b fr https://github.com/starcrouz/m5paper-ebook.git
   cd m5paper-ebook
   ```
3. Branche le M5Paper en USB-C, puis compile et flashe :
   ```bash
   pio run -t upload
   ```

Les livres, la progression et les réglages qui sont sur la carte SD sont conservés.

> [!TIP]
> Si l'envoi échoue en cours de route, baisse la vitesse avec `upload_speed = 115200` dans `platformio.ini`. Certains
> câbles ou ports USB ne tiennent pas les vitesses élevées.

Avant de flasher un nouveau firmware, tu peux garder une copie de celui d'origine (M5Paper avec 16 Mo de flash) :
```bash
pio pkg exec -p tool-esptoolpy -- esptool.py --baud 115200 read_flash 0 0x1000000 sauvegarde-m5paper.bin
```

## Carte SD

Utilise une microSD de **32 Go maximum, formatée en FAT32**. Voici son organisation :

```text
Carte SD/
├── books/     livres .epub et .txt
├── fonts/     polices .ttf / .otf (ou .bin)
├── images/    fonds d'écran de veille (540×960, .png / .jpg)
└── configs/   créé par la liseuse : réglages, progression, index de pages, cache des polices
```

Le transfert Wi-Fi crée lui-même ces dossiers. Si tu copies les fichiers avec un lecteur de carte, crée-les à la main.

> [!TIP]
> Sur Mac, le Finder ajoute des fichiers cachés `._nom` à côté de chaque fichier copié. Pour les supprimer, lance
> `dot_clean -m /Volumes/NOM_DE_LA_CARTE` avant d'éjecter la carte.

### Polices

La police intégrée suffit, mais une police de lecture rend nettement mieux. Les polices **Literata** et **EB Garamond**
(Google Fonts) conviennent bien.

Attention : le moteur de rendu (FreeType 2.4) ne gère pas les **polices variables**, les fichiers dont le nom contient
`[wght]` ou `VariableFont`. Prends les versions **statiques** (`Literata-Regular.ttf`…). Tu peux aussi les générer avec
fontTools :

```bash
pip install fonttools
fonttools varLib.instancer "Literata[opsz,wght].ttf" wght=400 opsz=12 -o Literata.ttf
```

Une fois la police copiée dans `/fonts`, choisis-la dans **Réglages → Réglages de lecture → Police**.

### Transfert sans fil

1. Dans la bibliothèque, touche **Transfert**.
2. Connecte ton téléphone ou ton ordinateur au Wi-Fi **M5PaperAP** (mot de passe `12345678`).
3. Ouvre `http://192.168.4.1` dans un navigateur et envoie tes livres, polices ou images.
4. Touche **Terminer** sur la liseuse, puis reconnecte-toi à ton Wi-Fi habituel.

## Utilisation

| Action | Geste par défaut |
| --- | --- |
| Page suivante | Toucher le tiers droit, glisser vers la gauche, ou tourner la molette |
| Page précédente | Toucher le tiers gauche, ou glisser vers la droite |
| Menu (sommaire, réglages, aller à une page) | Toucher le centre, ou glisser vers le bas |
| Effacer les traces d'affichage | Appui court sur la molette |
| Allumer / sortir de veille profonde | Appui de 3 s sur la molette |
| Supprimer un livre ou sa progression | Appui long sur le livre dans la bibliothèque |

Tous les gestes se règlent dans **Réglages → Réglages de lecture → Commandes**. Le mode d'emploi complet est disponible
sur l'appareil, dans **Réglages → Mode d'emploi**.

Le M5Paper n'a pas d'éclairage : l'écran se lit à la lumière ambiante, comme du papier.

## Dépannage

- **« Police absente : police intégrée »** : la police choisie dans les réglages n'est plus dans `/fonts`. Remets-la sur
  la carte, ou choisis **Intégrée**.
- **La liseuse ne s'allume qu'avec le câble USB** : la batterie est vide ou en fin de vie. Laisse-la charger quelques
  heures, puis débranche le câble pendant qu'elle est allumée. Si elle s'éteint aussitôt, la batterie (1150 mAh, sur
  connecteur interne) est à remplacer.
- **Carte SD en lecture seule, ou fichiers et dossiers qui disparaissent** : une microSD usée se bloque souvent en
  lecture seule, et le formatage n'y change rien. Remplace-la.
- **Appareil figé** : appuie sur le bouton **Reset** au dos, puis 3 s sur la molette.

## Outils de francisation

Les scripts qui ont servi à franciser le firmware sont dans `tools/`, pour suivre les mises à jour du projet d'origine :

| Script | Rôle |
| --- | --- |
| `translate_fr.py` | Remplace les textes chinois de l'interface. `--check` affiche la largeur en pixels de chaque texte. |
| `translate_html_fr.py` | Traduit la page web de transfert (`assets/transfer_client.html`). |
| `add_latin_glyphs.py` | Ajoute les caractères latins à la police intégrée `assets/ui_font_30.bin`, depuis Noto Sans SC. |

La coupure des lignes et la césure sont dans `src/book/page_layout.cpp`.

## Crédits

- Projet d'origine : [zsyai/m5paper-ebook](https://github.com/zsyai/m5paper-ebook), dont la documentation est dans
  [README.original.md](README.original.md). Il s'inspire lui-même de
  [M5ReadPaper](https://github.com/shinemoon/M5ReadPaper).
- Licence : Apache 2.0, comme le projet d'origine (voir [LICENSE](LICENSE)).
