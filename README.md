# Site Echelonne Sénégal

Site vitrine d'un cabinet de formation de Keur Massar : catalogue de formations, cohortes, inscriptions
et contact en ligne, administration pour l'équipe. Django 5.2, Python 3.13, rendu côté serveur
(gabarits Django, un seul fichier CSS, un peu de JavaScript sans framework).

Ce document s'adresse au développeur qui reprend le projet. Il décrit **tout le backend** : comment
il est découpé, ce que fait chaque fichier, comment les données circulent, et où intervenir pour
chaque type de modification.

---

## Sommaire

1. [Démarrage rapide](#1-démarrage-rapide)
2. [Vue d'ensemble de l'architecture](#2-vue-densemble-de-larchitecture)
3. [Arborescence commentée](#3-arborescence-commentée)
4. [Configuration et environnements](#4-configuration-et-environnements)
5. [Modèle de données](#5-modèle-de-données)
6. [Règles métier](#6-règles-métier)
7. [URL, vues et gabarits](#7-url-vues-et-gabarits)
8. [Formulaires, inscriptions et notifications](#8-formulaires-inscriptions-et-notifications)
9. [Administration](#9-administration)
10. [Commandes de gestion](#10-commandes-de-gestion)
11. [Front-end : gabarits, CSS, JavaScript, médias](#11-front-end--gabarits-css-javascript-médias)
12. [Tests](#12-tests)
13. [Recettes : modifier le site](#13-recettes--modifier-le-site)
14. [Mise en production](#14-mise-en-production)
15. [Pièges connus et limites](#15-pièges-connus-et-limites)

---

## 1. Démarrage rapide

Commandes pour Windows (PowerShell), depuis la racine du projet.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py seed_cohorte4      # contenu de la maquette (voir §10 avant de relancer)
.\.venv\Scripts\python manage.py createsuperuser    # compte d'administration
.\.venv\Scripts\python manage.py runserver 8000
```

| Quoi | Où |
| --- | --- |
| Site | http://localhost:8000/ |
| Administration | http://localhost:8000/gestion/ (et non `/admin/`) |
| Tests | `.\.venv\Scripts\python manage.py test` |
| Shell Django | `.\.venv\Scripts\python manage.py shell` |

Sous Linux / macOS, remplacer `.\.venv\Scripts\python` par `.venv/bin/python`.

En développement, les e-mails ne partent pas : ils s'affichent dans la console du `runserver`.

---

## 2. Vue d'ensemble de l'architecture

```
            navigateur
                │
                ▼
   config/urls.py ──────────────► /gestion/  → admin Django (apps/*/admin.py)
        │
        ├── ""              → apps.core          accueil, à propos, témoignages
        ├── "formations/"   → apps.formations    catalogue, fiche formation
        └── ""              → apps.inscriptions  inscription, merci, contact
                │
                ▼
     vue (views.py) ──► modèles (models.py) ──► SQLite / PostgreSQL
                │
                ▼
     gabarit (templates/…) + contexte global {{ site }} (apps/core/context_processors.py)
                │
                ▼
     HTML + static/css/main.css + static/js/main.js
```

Trois applications Django, chacune avec une responsabilité claire :

| App | Responsabilité | Modèles |
| --- | --- | --- |
| `apps.core` | Pages institutionnelles et contenu éditorial du site | `InformationsSite`, `Service`, `Temoignage`, `Fondateur` |
| `apps.formations` | L'offre : pôles, formations, cohortes | `Secteur`, `Formation`, `Cohorte` |
| `apps.inscriptions` | Ce que les visiteurs envoient | `DemandeInscription`, `MessageContact` |

Dépendances entre apps : `core` et `inscriptions` lisent `formations` ; `formations` ne dépend de
personne. Pour ajouter une fonctionnalité, choisir l'app selon cette logique (ou en créer une
nouvelle, voir §13).

Choix techniques notables :

- **Vues fonctions**, pas de vues génériques : chaque vue tient en quelques lignes et se lit sans
  connaître l'héritage des classes Django.
- **Pas de framework front** : HTML rendu par Django, un CSS unique piloté par des variables, un
  JavaScript d'environ 80 lignes.
- **Contenu dans la base, pas dans le code** : tarifs, textes, coordonnées, fondateurs, témoignages
  se modifient dans l'admin. Seuls les textes de mise en page (titres de sections) sont dans les gabarits.
- **Fichiers statiques servis par WhiteNoise**, y compris en production : pas besoin de configurer
  le serveur web pour `/static/`.

---

## 3. Arborescence commentée

```
SITE ECH/
├── manage.py                     Point d'entrée ; utilise config.settings.dev par défaut
├── requirements.txt              Dépendances Python
├── .env.example                  Modèle des variables d'environnement (copier en .env)
├── .gitignore
├── db.sqlite3                    Base de développement (non versionnée)
│
├── config/                       Projet Django
│   ├── settings/
│   │   ├── base.py               Réglages communs, lus depuis .env
│   │   ├── dev.py                DEBUG, e-mails en console, statiques sans hachage
│   │   └── prod.py               HTTPS, cookies sécurisés, HSTS, SMTP ; refuse une SECRET_KEY de dev
│   ├── urls.py                   Routage racine, sitemap, robots.txt, favicon
│   ├── wsgi.py / asgi.py         Points d'entrée serveur ; utilisent config.settings.prod
│
├── apps/
│   ├── core/
│   │   ├── models.py             InformationsSite (singleton), Service, Temoignage, Fondateur
│   │   ├── views.py              accueil, a_propos, temoignages, robots_txt
│   │   ├── urls.py
│   │   ├── admin.py              Admin + titres de l'interface d'administration
│   │   ├── context_processors.py Injecte {{ site }} dans tous les gabarits
│   │   ├── sitemaps.py           sitemap.xml (pages fixes + fiches formations)
│   │   └── management/commands/
│   │       ├── changer_logo.py
│   │       └── photos_fondateurs.py
│   ├── formations/
│   │   ├── models.py             Secteur, Formation (+ QuerySet), Cohorte
│   │   ├── views.py              catalogue, detail
│   │   ├── urls.py
│   │   ├── admin.py
│   │   ├── tests.py              Tous les tests du projet
│   │   └── management/commands/
│   │       ├── seed_cohorte4.py  Contenu de la maquette PDF
│   │       └── ouvrir_cohorte.py
│   └── inscriptions/
│       ├── models.py             DemandeInscription, MessageContact
│       ├── forms.py              Formulaires + anti-spam « honeypot »
│       ├── views.py              inscription, merci, contact
│       ├── notifications.py      Envoi d'e-mail à l'équipe
│       ├── urls.py
│       └── admin.py              Suivi des demandes + export CSV
│
├── templates/
│   ├── base.html                 Squelette commun : <head>, menu, bandeau d'appel, pied de page
│   ├── 404.html
│   ├── core/                     accueil, a_propos, temoignages
│   ├── formations/               catalogue, detail
│   ├── inscriptions/             inscription, merci, contact
│   └── partials/                 Morceaux réutilisés : carte formation, champ de formulaire, fondateurs
│
├── static/                       Fichiers versionnés, servis tels quels
│   ├── css/main.css              Tout le style
│   ├── js/main.js                Menu mobile, apparitions, lecteur vidéo, filtres
│   ├── img/                      Photos optimisées, logo et icônes générés
│   └── video/                    Vidéo de séance compressée
│
├── MEDIA/                        Voir §15 : contient les originaux ET les fichiers envoyés via l'admin
├── logo/                         Original du logo (source de la commande changer_logo)
├── photos_fondateurs/            Originaux des portraits (source de la commande photos_fondateurs)
└── staticfiles/                  Généré par collectstatic (non versionné)
```

Les dossiers `CV/` et le PDF de la maquette à la racine ne font pas partie du site.

---

## 4. Configuration et environnements

### Quel fichier de réglages est utilisé ?

| Lancement | Module | Défini dans |
| --- | --- | --- |
| `manage.py …` (runserver, migrate, tests…) | `config.settings.dev` | `manage.py` |
| Serveur WSGI / ASGI (gunicorn…) | `config.settings.prod` | `config/wsgi.py`, `config/asgi.py` |

Forcer un module : variable d'environnement `DJANGO_SETTINGS_MODULE`.
Exemple pour lancer une commande avec les réglages de production :
`$env:DJANGO_SETTINGS_MODULE="config.settings.prod"` (PowerShell) avant la commande.

`dev.py` et `prod.py` commencent par `from .base import *` puis surchargent. Mettre un réglage commun
dans `base.py`, un réglage propre à un environnement dans le fichier correspondant.

### Variables d'environnement (`.env`)

Lues par `python-dotenv` au chargement de `base.py`. Modèle complet : `.env.example`.

| Variable | Rôle | Défaut |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Clé secrète. `prod.py` refuse de démarrer si elle commence par `dev-` | `dev-insecure-change-me` |
| `DJANGO_DEBUG` | Mode debug (forcé à `True` en dev, `False` en prod) | `False` |
| `DJANGO_ALLOWED_HOSTS` | Domaines acceptés, séparés par des virgules | `localhost,127.0.0.1` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Origines HTTPS autorisées pour les formulaires (`https://domaine.sn`) | vide |
| `DB_ENGINE` | `postgres` pour PostgreSQL, vide pour SQLite | vide |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Connexion PostgreSQL | voir `.env.example` |
| `NOTIFICATION_EMAILS` | Destinataires des notifications, séparés par des virgules (vide = aucun envoi) | `echelonnesenegal@gmail.com` |
| `DEFAULT_FROM_EMAIL` | Expéditeur des e-mails | `Echelonne Sénégal <no-reply@echelonne.sn>` |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` | Serveur SMTP (production) | port 587, TLS |

### Réglages importants de `base.py`

- `LANGUAGE_CODE = "fr"`, `TIME_ZONE = "Africa/Dakar"`, `USE_THOUSAND_SEPARATOR = True`
  (les montants s'affichent « 30 000 »).
- `TEMPLATES["DIRS"] = [BASE_DIR / "templates"]` : les gabarits sont centralisés, pas dans les apps.
- Context processor `apps.core.context_processors.site` ajouté à la liste.
- `STORAGES["staticfiles"]` : `CompressedManifestStaticFilesStorage` (WhiteNoise) en prod, stockage
  simple en dev. En prod, les fichiers statiques reçoivent un hachage dans leur nom : un fichier
  référencé dans un gabarit mais absent de `static/` fait échouer la page (erreur 500), pas seulement l'image.
- `MEDIA_ROOT = BASE_DIR / "media"`, `MEDIA_URL = "media/"` : fichiers envoyés via l'admin.
  Servis par Django uniquement si `DEBUG` (voir `config/urls.py`).

### Dépendances (`requirements.txt`)

| Paquet | Pourquoi |
| --- | --- |
| `Django` 5.2 | Framework |
| `python-dotenv` | Lecture du `.env` |
| `whitenoise` | Service des fichiers statiques |
| `Pillow` | `ImageField` et commandes de traitement d'image |
| `gunicorn` | Serveur de production (Linux uniquement) |
| `psycopg[binary]` | Commenté : à activer pour PostgreSQL |

Non listé mais installé dans `.venv` : `imageio-ffmpeg`, utilisé une seule fois pour compresser la
vidéo (voir §11). Inutile au fonctionnement du site.

---

## 5. Modèle de données

```mermaid
erDiagram
    Secteur ||--o{ Formation : "contient"
    Cohorte }o--o{ Formation : "propose"
    Formation ||--o{ DemandeInscription : "demandée dans"
    Cohorte |o--o{ DemandeInscription : "rattachée à"
    InformationsSite { string nom "singleton pk=1" }
    Service { string titre }
    Temoignage { string auteur }
    Fondateur { string nom }
    MessageContact { string sujet }
```

`InformationsSite`, `Service`, `Temoignage`, `Fondateur` et `MessageContact` sont indépendants.

### `apps.formations`

**`Secteur`** — un pôle de formation (3 aujourd'hui).

| Champ | Type | Notes |
| --- | --- | --- |
| `nom` | texte 120 | |
| `slug` | slug unique | Rempli depuis `nom` à la création si vide ; sert au filtre `?secteur=` |
| `accroche` | texte 255 | Sous-titre affiché sous le nom du pôle |
| `ordre` | entier | Tri d'affichage |

**`Formation`**

| Champ | Type | Notes |
| --- | --- | --- |
| `secteur` | FK `Secteur`, `PROTECT` | Impossible de supprimer un pôle qui a des formations |
| `titre`, `slug` | texte, slug unique | Le slug forme l'URL `/formations/<slug>/` ; généré à la création seulement |
| `ordre` | entier | Numéro affiché (« 01 », « 02 »…) et tri |
| `objectif` | texte long | |
| `public_cible` | texte long | **Un profil par ligne** ; découpé par la propriété `publics` |
| `image` | image, facultative | Prévue mais pas encore affichée dans les gabarits |
| `duree_semaines`, `seances_par_semaine`, `volume_horaire` | entiers | `volume_horaire` en heures |
| `prix_etudiant`, `prix_professionnel` | entiers (FCFA) | |
| `tarif_mensuel` | booléen | Vrai : prix par mois. Faux : prix unique pour tout le programme |
| `est_nouveau` | booléen | Badge « Nouveau » |
| `est_active` | booléen | Faux : masquée partout sur le site, fiche en 404 |

Gestionnaire : `Formation.objects.actives()` = formations actives avec leur secteur préchargé.
**Toujours passer par lui côté public**, pour ne jamais afficher une formation désactivée.

Propriétés et méthodes : `duree_mois`, `publics`, `cout_total(prix)`, `frais_inscription(prix, taux)`,
`frais_etudiant`, `frais_professionnel`, `get_absolute_url()`. Calculs détaillés au §6.

**`Cohorte`** — une session de formation (rentrée).

| Champ | Type | Notes |
| --- | --- | --- |
| `nom` | texte | « Cohorte 5 » |
| `date_debut` | date, **facultative** | Vide = « date annoncée prochainement » sur le site |
| `en_ligne`, `presentiel` | booléens | Modalités proposées ; pilotent les cartes de l'accueil |
| `lieu` | texte | « Keur Massar » |
| `taux_frais_inscription` | décimal (%) | 25 par défaut |
| `inscriptions_ouvertes` | booléen | Détermine la cohorte « courante » |
| `places_limitees` | booléen | Mention « Places limitées » sur l'accueil |
| `formations` | M2M `Formation` | Informatif aujourd'hui : le formulaire propose toutes les formations actives |

Méthodes : `a_demarre` (date passée ou non), `Cohorte.courante()` (voir §6).

### `apps.core`

**`InformationsSite`** — **singleton** : `save()` force `pk=1`, `InformationsSite.load()` le crée si
besoin. L'admin interdit d'en ajouter un second ou de le supprimer. Champs : nom, slogan, deux
téléphones, numéro WhatsApp (format international sans `+`), e-mail, adresse, URL des réseaux
sociaux. Propriétés : `whatsapp_url` (`https://wa.me/…`), `tel_principal_url` (`tel:+221…`).

**`Service`** — « Autres services » (assistance comptable, business plan…) : `titre`, `description`,
`ordre`, `est_actif`.

**`Temoignage`** — `auteur`, `fonction`, `texte`, `photo`, `est_publie` (faux par défaut : un
témoignage saisi n'apparaît qu'une fois coché), `ordre`.

**`Fondateur`** — `nom`, `role` (« Fondateur », « Co-fondateur »), `titres` (**un par ligne**,
découpés par `liste_titres`), `presentation`, `photo`, `linkedin`, `ordre`, `est_visible`.
Propriété `initiales`, affichée à la place de la photo tant qu'il n'y en a pas.

### `apps.inscriptions`

**`DemandeInscription`**

| Champ | Notes |
| --- | --- |
| `prenom`, `nom`, `telephone`, `email` (facultatif) | |
| `formation` | FK `PROTECT` : une formation qui a des demandes ne peut pas être supprimée (la désactiver) |
| `cohorte` | FK `SET_NULL`, renseignée automatiquement par la vue |
| `profil` | `etudiant` ou `pro` (`DemandeInscription.Profil`) |
| `modalite` | `en_ligne` ou `presentiel` (`DemandeInscription.Modalite`) |
| `message` | facultatif |
| `statut` | `nouvelle` → `contactee` → `confirmee` / `annulee` (`DemandeInscription.Statut`) |
| `cree_le` | date de réception |

Propriétés : `tarif` (prix selon le profil) et `frais` (frais d'inscription au taux de la cohorte).

**`MessageContact`** — `nom`, `email`, `telephone`, `sujet`, `message`, `traite`, `cree_le`.

### Migrations

| App | Migrations |
| --- | --- |
| core | `0001_initial`, `0002_fondateur`, `0003_alter_fondateur_photo` |
| formations | `0001_initial`, `0002_cohorte_date_facultative` |
| inscriptions | `0001_initial` |

Après toute modification d'un `models.py` :

```powershell
.\.venv\Scripts\python manage.py makemigrations
.\.venv\Scripts\python manage.py migrate
```

Versionner les fichiers de migration générés.

---

## 6. Règles métier

### Durée et coût

```
duree_mois  = max(1, arrondi(duree_semaines / 4))
cout_total  = prix × duree_mois      si tarif_mensuel
            = prix                   sinon
frais       = cout_total × taux / 100     (arrondi à l'entier inférieur)
```

Exemple, Power BI : 8 semaines → 2 mois ; tarif étudiant 60 000 FCFA/mois → coût 120 000 FCFA →
frais (25 %) 30 000 FCFA. Ces valeurs correspondent à la maquette PDF et sont vérifiées par les tests.

### Quel taux de frais est utilisé ?

| Endroit | Taux | Base |
| --- | --- | --- |
| Fiche formation (« Frais d'inscription ») | **25 % fixe** (`frais_etudiant`) | tarif étudiant |
| Page « Merci », admin, export CSV | taux de la cohorte (`DemandeInscription.frais`) | tarif du profil choisi |

Conséquence : si le taux d'une cohorte passe à 30 %, la fiche formation affichera toujours 25 %.
Voir §15.

### Cohorte courante

`Cohorte.courante()` renvoie la cohorte **aux inscriptions ouvertes la plus récemment créée**
(tri par `id` décroissant) ; s'il n'y en a aucune, la dernière créée. Elle alimente le bandeau
du hero, les modalités, la fiche formation, et est rattachée à chaque nouvelle demande.

Pour qu'il n'y ait jamais d'ambiguïté, garder **une seule cohorte ouverte** : la commande
`ouvrir_cohorte` ferme automatiquement les autres.

Affichage selon la date :

| `date_debut` | Bandeau de l'accueil | Bouton du hero |
| --- | --- | --- |
| vide | « Pré-inscriptions ouvertes » | « Se pré-inscrire à la Cohorte N » |
| future | « Démarre le … » | « S'inscrire à la Cohorte N » |
| passée | « Démarrée le … » | « S'inscrire à la Cohorte N » |

---

## 7. URL, vues et gabarits

| URL | Nom | Vue | Gabarit | Contexte principal |
| --- | --- | --- | --- | --- |
| `/` | `core:accueil` | `core.views.accueil` | `core/accueil.html` | `secteurs` (+ `prix_min`), `cohorte`, `nb_formations`, `services`, `temoignages` (3 max), `fondateurs` |
| `/a-propos/` | `core:a_propos` | `core.views.a_propos` | `core/a_propos.html` | `services`, `fondateurs` |
| `/temoignages/` | `core:temoignages` | `core.views.temoignages` | `core/temoignages.html` | `temoignages` |
| `/formations/` | `formations:catalogue` | `formations.views.catalogue` | `formations/catalogue.html` | `secteurs`, `cohorte`, `secteur_actif` (`?secteur=<slug>`) |
| `/formations/<slug>/` | `formations:detail` | `formations.views.detail` | `formations/detail.html` | `formation`, `autres` (3 du même pôle), `cohorte` |
| `/inscription/` | `inscriptions:inscription` | `inscriptions.views.inscription` | `inscriptions/inscription.html` | `form`, `cohorte` ; `?formation=<slug>` présélectionne |
| `/inscription/merci/` | `inscriptions:merci` | `inscriptions.views.merci` | `inscriptions/merci.html` | `demande` (lue en session) |
| `/contact/` | `inscriptions:contact` | `inscriptions.views.contact` | `inscriptions/contact.html` | `form` |
| `/gestion/` | — | admin Django | — | |
| `/sitemap.xml` | `sitemap` | `django.contrib.sitemaps` | — | `core/sitemaps.py` |
| `/robots.txt` | — | `core.views.robots_txt` | — | interdit `/admin/`, pointe le sitemap |
| `/favicon.ico` | — | redirection | — | vers `static/img/favicon.png` |

Toutes les pages ont en plus `{{ site }}` (coordonnées) grâce au context processor.

Dans les gabarits, toujours construire les liens avec `{% url 'app:nom' %}` ou
`objet.get_absolute_url`, jamais en dur : changer une URL dans un `urls.py` suffit alors.

Requêtes : les vues de liste utilisent `prefetch_related` / `select_related` pour éviter une requête
par formation. Les garder en ajoutant des données affichées dans une boucle.

---

## 8. Formulaires, inscriptions et notifications

### Parcours d'une inscription

```
GET  /inscription/?formation=power-bi
     → DemandeInscriptionForm, formation présélectionnée
POST /inscription/
     → validation (champs requis, e-mail, honeypot)
     → demande.cohorte = Cohorte.courante()  → enregistrement
     → notifier_equipe(...)                   → e-mail à NOTIFICATION_EMAILS
     → session["derniere_demande"] = pk
     → redirection 302 vers /inscription/merci/ (évite le double envoi au rafraîchissement)
GET  /inscription/merci/
     → affiche prénom, formation, frais à prévoir
```

Le contact suit le même schéma, avec un message flash au lieu d'une page « merci ».

### `forms.py`

- `HoneypotMixin` : champ caché `site_web`. Un robot qui le remplit déclenche une erreur de
  validation ; rien n'est enregistré. C'est la seule protection anti-spam (pas de CAPTCHA).
- `DemandeInscriptionForm` : `ModelForm` ; boutons radio pour profil et modalité ; liste des
  formations limitée aux actives.
- `MessageContactForm` : exige au moins un téléphone **ou** un e-mail.

Les champs sont rendus par `templates/partials/field.html`, qui gère libellé, mention
« facultatif », boutons radio et messages d'erreur. Pour ajouter un champ : l'ajouter au modèle,
à `Meta.fields` du formulaire, puis une ligne `{% include "partials/field.html" with field=form.xxx %}`.

### `notifications.py`

`notifier_equipe(sujet, lignes)` envoie un e-mail texte. Toute erreur d'envoi est **journalisée
puis ignorée** : une panne SMTP n'empêche jamais l'enregistrement de la demande ni la redirection.
Vérifier les journaux du serveur en cas de notifications manquantes.

---

## 9. Administration

URL : `/gestion/`. Titres de l'interface définis en tête de `apps/core/admin.py`.

| Section | Modèle | Particularités |
| --- | --- | --- |
| Site | Informations du site | Une seule fiche, ni ajout ni suppression |
| Site | Services, Témoignages, Fondateurs | Ordre et visibilité modifiables directement dans la liste |
| Catalogue | Secteurs | Formations du pôle éditables en ligne dans la fiche |
| Catalogue | Formations | Prix, badge, activation modifiables dans la liste ; champs groupés (contenu, durée, tarifs) |
| Catalogue | Cohortes | Formations choisies dans une double liste ; ouverture modifiable dans la liste |
| Inscriptions | Demandes d'inscription | Statut modifiable dans la liste, filtres, recherche, navigation par date, **action « Exporter en CSV »** (séparateur `;`, encodage lisible par Excel) |
| Inscriptions | Messages de contact | Case « traité » dans la liste |

---

## 10. Commandes de gestion

| Commande | App | Effet |
| --- | --- | --- |
| `seed_cohorte4` | formations | Crée ou **met à jour** les 3 pôles, 13 formations, 4 services, la Cohorte 4 (contenu de la maquette PDF) et crée les fondateurs s'ils n'existent pas |
| `ouvrir_cohorte "Cohorte 6" [--date AAAA-MM-JJ]` | formations | Crée ou met à jour la cohorte, reprend lieu/modalités/taux de la précédente, lui rattache les formations actives, **ferme toutes les autres** |
| `photos_fondateurs` | core | Importe les images de `photos_fondateurs/` (nom du fichier = nom du fondateur), recadre en carré 800 px, enregistre dans les médias, supprime l'ancienne photo |
| `changer_logo "chemin" [--rayon 11] [--sans-recadrage]` | core | Retire les marges, arrondit les coins, génère `logo.png` (512), `favicon.png` (64), `apple-touch-icon.png` (180) dans `static/img/`, archive l'original dans `logo/` |

Toutes s'exécutent avec `.\.venv\Scripts\python manage.py <commande>`.

> **Attention avec `seed_cohorte4`** : elle utilise `update_or_create` sur le titre des formations.
> La relancer **écrase les tarifs, durées et textes modifiés dans l'admin** pour ces 13 formations.
> Elle sert à initialiser une base vide, pas à la maintenir. Elle recrée aussi une « Cohorte 4 »
> si elle a été supprimée.

Ajouter une commande : créer `apps/<app>/management/commands/<nom>.py` contenant une classe
`Command(BaseCommand)` avec une méthode `handle`. Les dossiers `management/` et `commands/`
doivent contenir un `__init__.py`.

---

## 11. Front-end : gabarits, CSS, JavaScript, médias

### Gabarits

`base.html` définit ces blocs :

| Bloc | Rôle | Défaut |
| --- | --- | --- |
| `title` | Titre de l'onglet (suivi de « \| nom du site ») | Titre générique |
| `description` | Balise meta description (référencement) | Description générique |
| `head` | Ajouts dans `<head>` | vide |
| `body_class` | Classe sur `<body>` | vide |
| `content` | Contenu de la page | — |
| `cta` | Bandeau « Prêt à monter d'un échelon ? » avant le pied de page | affiché ; vidé (`{% block cta %}{% endblock %}`) sur les pages formulaire |

Morceaux réutilisables dans `templates/partials/` :

| Fichier | Utilisé par | Attend dans le contexte |
| --- | --- | --- |
| `formation_card.html` | catalogue, fiche (« À découvrir aussi ») | `formation` |
| `field.html` | formulaires | `field`, option `wide=True` (pleine largeur) |
| `fondateurs.html` | accueil, à propos | `fondateurs` (section masquée si vide) |

Filtres utilisés : `humanize` (`intcomma` pour les montants), `date:"j F Y"` (dates en français).

### CSS (`static/css/main.css`)

Un seul fichier, organisé en sections commentées (`/* --- Navigation --- */`, `/* --- Hero --- */`…).

**Tout le thème est dans les variables `:root` en haut du fichier** :

| Variable | Valeur | Usage |
| --- | --- | --- |
| `--ink` | `#04200f` | Fonds sombres, menu, texte principal |
| `--ink-2`, `--ink-3` | `#09381a`, `#072b16` | Fond sombre secondaire, cartes |
| `--line` | `#1f5a35` | Filets sur fond sombre |
| `--accent` / `--accent-ink` | `#88df9e` / `#04200f` | Boutons, étiquettes, mises en avant / texte posé dessus |
| `--band` / `--band-ink` | `#03702a` / blanc | Grands bandeaux verts (hero, vidéo, appel final) / texte posé dessus |
| `--paper`, `--paper-2` | blanc, `#f1f5f1` | Fonds clairs |
| `--muted`, `--muted-dark` | | Textes secondaires sur fond sombre / clair |
| `--font-display`, `--font-body` | Inter Tight, Inter | Chargées depuis Google Fonts dans `base.html` |
| `--radius`, `--container`, `--gutter`, `--section` | | Arrondis, largeur max, marges latérales, espacement des sections |

Les couleurs viennent du logo. Conventions de nommage : `.bloc`, `.bloc__element`, `.bloc--variante`.
Points de rupture : 520, 600, 760, 860 et 900 px.

### JavaScript (`static/js/main.js`)

Un seul fichier, sans dépendance, chargé en `defer`. Il ajoute la classe `js` sur `<html>` (les
animations ne s'appliquent que si le JavaScript tourne), puis :

1. **Menu mobile** : bouton `.nav__toggle`, menu `#menu`.
2. **Apparition au défilement** : tout élément `.reveal` reçoit `.is-visible` en entrant à l'écran.
3. **Lecteur vidéo** (`[data-player]`) : lecture en muet quand le lecteur est visible à 50 %, pause
   hors écran, bouton son. Respecte `prefers-reduced-motion`.
4. **Filtres du catalogue** (`.filters`) : masque les pôles non choisis et met à jour `?secteur=`
   dans l'adresse sans recharger.

### Médias

| Fichier | Origine | Régénérer |
| --- | --- | --- |
| `static/img/photo-1.jpg` … `photo-8.jpg` | Photos de `MEDIA/`, réduites à 1920 px | Script Pillow ponctuel |
| `static/img/logo.png`, `favicon.png`, `apple-touch-icon.png` | `logo/logo.jpg` | `changer_logo` |
| `static/video/echelonne-seance.mp4` | `MEDIA/Ech Sen.MOV` (verticale, 79 Mo) | ffmpeg, voir ci-dessous |
| `static/img/video-poster.jpg` | Image de la vidéo à 41 s | ffmpeg, voir ci-dessous |
| Photos des fondateurs | `photos_fondateurs/` | `photos_fondateurs` |

La vidéo est verticale : elle est placée au centre d'un cadre 16:9 rempli d'une version floutée
d'elle-même. Commande utilisée (ffmpeg fourni par le paquet `imageio-ffmpeg`) :

```bash
ffmpeg -i "MEDIA/Ech Sen.MOV" -filter_complex "[0:v]split[a][b];[a]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,boxblur=24:2,eq=brightness=-0.10:saturation=0.9[bg];[b]scale=-2:720[fg];[bg][fg]overlay=(W-w)/2:0" -c:v libx264 -profile:v high -pix_fmt yuv420p -preset slow -crf 26 -maxrate 2000k -bufsize 4000k -c:a aac -b:a 96k -movflags +faststart static/video/echelonne-seance.mp4
```

Chemin de l'exécutable : `.\.venv\Scripts\python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"`.
`-movflags +faststart` est indispensable : il permet au navigateur de démarrer la lecture avant la fin
du téléchargement.

---

## 12. Tests

Tous dans `apps/formations/tests.py` (5 tests). Ils chargent le contenu via `seed_cohorte4` dans une
base de test temporaire ; la base de développement n'est pas touchée.

| Test | Vérifie |
| --- | --- |
| `test_maquette_chargee` | 13 formations créées |
| `test_frais_inscription_conformes_a_la_maquette` | Frais calculés = valeurs du PDF |
| `test_pages_publiques` | Toutes les pages publiques répondent 200 |
| `test_inscription_enregistree` | Une inscription valide est enregistrée, rattachée à la cohorte, frais corrects |
| `test_robot_bloque_par_le_champ_piege` | Le honeypot bloque l'enregistrement |

```powershell
.\.venv\Scripts\python manage.py test                       # tout
.\.venv\Scripts\python manage.py test apps.formations -v 2  # détaillé
```

Ajouter une page publique : l'ajouter à la liste de `test_pages_publiques`.

---

## 13. Recettes : modifier le site

### Ajouter un champ à une formation (ex. « prérequis »)

1. `apps/formations/models.py` : `prerequis = models.TextField(blank=True)`.
2. `makemigrations` puis `migrate`.
3. `apps/formations/admin.py` : l'ajouter à un groupe de `FormationAdmin.fieldsets`.
4. `templates/formations/detail.html` : l'afficher, par ex.
   `{% if formation.prerequis %}<p>{{ formation.prerequis }}</p>{% endif %}`.

### Ajouter une page (ex. « FAQ »)

1. Vue dans `apps/core/views.py` :
   `def faq(request): return render(request, "core/faq.html")`.
2. Route dans `apps/core/urls.py` : `path("faq/", views.faq, name="faq")`.
3. Gabarit `templates/core/faq.html` commençant par `{% extends "base.html" %}` et remplissant
   `title` et `content` (s'inspirer de `temoignages.html` pour l'en-tête `page-head`).
4. Lien dans le menu et le pied de page de `templates/base.html`, avec la même condition
   `aria-current` que les liens existants.
5. `"core:faq"` dans `PagesSitemap.items` de `apps/core/sitemaps.py`.
6. `"/faq/"` dans `test_pages_publiques`.

Si la FAQ doit être éditable par l'équipe : créer un modèle `QuestionFAQ` (question, réponse, ordre),
l'enregistrer dans l'admin, et passer `QuestionFAQ.objects.all()` au gabarit.

### Ajouter une section à l'accueil

Ajouter un `<section class="section">` (fond clair), `section section--dark`, `section--ink2` ou
`section--lime` (bandeau vert) dans `templates/core/accueil.html`. Si elle affiche des données,
les ajouter au dictionnaire de contexte de `core.views.accueil`.

### Changer une URL publique

Modifier le premier argument de `path(...)` ; le `name` ne change pas, donc tous les liens suivent.
Prévoir une redirection depuis l'ancienne adresse si elle a déjà été partagée.

### Changer l'adresse de l'administration

`config/urls.py` : `path("gestion/", admin.site.urls)`. Penser à mettre à jour `robots.txt`
(`apps/core/views.py`), qui mentionne encore `/admin/`.

### Recevoir les notifications sur une autre adresse

`.env` : `NOTIFICATION_EMAILS=adresse1@…,adresse2@…`. En production, configurer aussi le SMTP.

### Ajouter un format de cours (ex. « hybride »)

`DemandeInscription.Modalite` : ajouter un choix ; ajouter un booléen sur `Cohorte` ; ajouter la
carte correspondante dans la section `#modalites` de l'accueil ; `makemigrations` + `migrate`.

### Changer les couleurs, la police, le logo

- Couleurs et police : variables `:root` de `static/css/main.css` (§11).
- Logo : commande `changer_logo` (§10).

### Créer une nouvelle app

```powershell
mkdir apps\blog
.\.venv\Scripts\python manage.py startapp blog apps\blog
```

Puis dans `apps/blog/apps.py` remplacer `name = 'blog'` par `name = 'apps.blog'`, ajouter
`"apps.blog"` à `INSTALLED_APPS` dans `config/settings/base.py`, et inclure ses URL dans
`config/urls.py`. Placer ses gabarits dans `templates/blog/`.

---

## 14. Mise en production

### Avant la mise en ligne

1. Copier `.env.example` en `.env` sur le serveur et renseigner au minimum :
   `DJANGO_SECRET_KEY` (longue chaîne aléatoire), `DJANGO_ALLOWED_HOSTS`,
   `DJANGO_CSRF_TRUSTED_ORIGINS` (`https://votre-domaine.sn`), le SMTP.
   Générer une clé :
   `python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"`
2. Vérifier la configuration :
   `DJANGO_SETTINGS_MODULE=config.settings.prod python manage.py check --deploy`
   (seul avertissement attendu : `SECURE_HSTS_PRELOAD`, volontairement désactivé).

### Déploiement

```bash
pip install -r requirements.txt
export DJANGO_SETTINGS_MODULE=config.settings.prod
python manage.py migrate
python manage.py collectstatic --noinput
gunicorn config.wsgi --bind 127.0.0.1:8000 --workers 3
```

Derrière un proxy HTTPS (Nginx, Caddy, ou la plateforme d'hébergement) qui :

- transmet l'en-tête `X-Forwarded-Proto` (attendu par `SECURE_PROXY_SSL_HEADER`) ;
- sert le dossier des médias à l'URL `/media/` (Django ne le fait pas en production) ;
- n'a pas besoin de servir `/static/` (WhiteNoise s'en charge).

À copier sur le serveur en plus du code : la base (ou ses données) et les fichiers envoyés via
l'admin (photos des fondateurs, témoignages). Voir §15 sur le dossier des médias.

### PostgreSQL

Décommenter `psycopg[binary]` dans `requirements.txt`, l'installer, renseigner `DB_ENGINE=postgres`
et les `DB_*` dans `.env`, puis `migrate`. Pour reprendre les données de SQLite :
`dumpdata --natural-foreign --exclude contenttypes --exclude auth.permission > data.json` avec
l'ancienne base, puis `loaddata data.json` avec la nouvelle.

### Sécurité active en production (`prod.py`)

Redirection HTTPS, cookies de session et CSRF sécurisés, HSTS 30 jours (sous-domaines inclus),
`nosniff`, politique de référent stricte. Administration déplacée sur `/gestion/`.

---

## 15. Pièges connus et limites

- **`media` et `MEDIA` sont le même dossier sous Windows.** `MEDIA_ROOT` vaut `media/`, mais Windows
  ne distingue pas les majuscules : les fichiers envoyés via l'admin (`fondateurs/`…) se retrouvent
  dans `MEDIA/`, à côté des photos et de la vidéo originales. Sous Linux ce seront deux dossiers
  distincts. Lors du déploiement, copier `MEDIA/fondateurs/` (et tout sous-dossier créé par l'admin)
  vers `media/` sur le serveur. Pour lever l'ambiguïté, renommer les originaux en `sources/` par exemple.
- **`seed_cohorte4` écrase les modifications faites dans l'admin** sur les 13 formations (§10).
- **Frais affichés sur la fiche formation à 25 % fixes**, alors que les demandes utilisent le taux de
  la cohorte (§6). Pour corriger : passer le taux de `Cohorte.courante()` à `frais_inscription`
  dans la vue `detail` et l'afficher dans le gabarit.
- **Frais professionnels** : la fiche n'affiche que les frais au tarif étudiant (comme la maquette),
  la page « Merci » ceux du profil choisi. Règle à confirmer côté métier.
- **Le slug ne suit pas le titre.** Renommer une formation garde son ancienne URL ; pour la changer,
  modifier le slug dans l'admin (l'ancienne URL renverra alors une 404).
- **`Cohorte.formations` n'est pas utilisé pour filtrer** : le formulaire propose toutes les
  formations actives, quelle que soit la cohorte.
- **`Formation.image` existe mais n'est affichée nulle part.**
- **`robots.txt` interdit `/admin/`** alors que l'administration est sur `/gestion/`.
- **Pas de limitation du nombre d'envois** sur les formulaires : seul le honeypot filtre les robots.
- **Vidéo** : la bande son n'a pas été vérifiée côté droits d'auteur.
- **Pas de dépôt git** à ce jour : initialiser le versionnement avant toute modification importante
  (`.gitignore` est prêt).
