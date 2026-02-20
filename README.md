# ☁️ Cloud Photo MG

> **Mes photos, dans mon Cloud !**  
> Projet scolaire — Module développement de services Web Cloud

![Cloud Photo MG](cloud.png)

---

## 📖 Description

**Cloud Photo MG** est une application web de gestion de photos dans le cloud, développée dans le cadre d'un module scolaire sur le développement de services Web Cloud. Elle simule un environnement AWS complet en local grâce à **LocalStack**, sans nécessiter de compte AWS ni de frais.

L'application permet d'uploader des photos, de les stocker dans un bucket S3 simulé, et de les consulter depuis une galerie web avec des URLs présignées valables 24h.

---

## 🏗️ Architecture

```
cloud-photo-manager/
├── backend/          # API Python FastAPI
│   ├── main.py       # Endpoints REST
│   ├── database.py   # Configuration SQLite
│   ├── models.py     # Modèles SQLAlchemy
│   └── Dockerfile
├── frontend/         # Interface React
│   └── src/
├── localstack/       # Configuration AWS local
├── docker-compose.yml
└── README.md
```

### Stack technique

| Couche | Technologie |
|---|---|
| Frontend | React, CSS Neumorphisme |
| Backend | Python 3.11, FastAPI |
| Base de données | SQLite + SQLAlchemy |
| Stockage | AWS S3 (simulé via LocalStack) |
| Conteneurisation | Docker, Docker Compose |
| SDK AWS | boto3 |

---

## 🚀 Lancement du projet

### Prérequis

- [Docker](https://www.docker.com/) installé et démarré
- [AWS CLI](https://aws.amazon.com/cli/) installé
- [Node.js](https://nodejs.org/) (pour le frontend)

### Étape 1 — Démarrer les services Docker

```bash
docker compose up -d
```

Vérifie que tout tourne :

```bash
docker compose ps
```

Les deux services `backend` et `localstack` doivent être en statut **`Up`**.

### Étape 2 — Créer le bucket S3

```bash
aws --endpoint-url=http://localhost:4566 s3 mb s3://cloud-photo-bucket
```

### Étape 3 — Lancer le frontend

```bash
cd frontend
npm install   # uniquement à la première fois
npm start
```

---

## 🌐 Accès aux services

| Service | URL |
|---|---|
| 🖼️ Application Web | http://localhost:3000 |
| 📋 API Documentation (Swagger) | http://localhost:8000/docs |
| ☁️ LocalStack (AWS local) | http://localhost:4566 |

---

## 📡 Endpoints API

| Méthode | Route | Description |
|---|---|---|
| `GET` | `/` | Statut de l'API |
| `POST` | `/upload` | Upload une image |
| `GET` | `/images` | Liste toutes les images |

---

## ✨ Fonctionnalités

- 📤 Upload d'images par **glisser-déposer** ou sélection de fichier
- 🗄️ Stockage des fichiers dans **AWS S3 local** (LocalStack)
- 💾 Sauvegarde des **métadonnées** en base SQLite (nom, taille, date)
- 🖼️ **Galerie** d'affichage des photos uploadées
- 🔗 Génération d'**URLs présignées** valables 24h
- ⬇️ **Téléchargement** des images depuis la galerie

---

## ⚠️ Notes importantes

- LocalStack est **éphémère** : à chaque redémarrage Docker, il faut recréer le bucket S3 (étape 2)
- Les données de la base SQLite (`images.db`) sont conservées entre les sessions
- Ce projet est conçu pour un environnement de développement local uniquement

---

## 👤 Auteur

**Maxime G.** — Projet scolaire 2026