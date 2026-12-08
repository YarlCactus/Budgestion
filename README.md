<div align="center">

<img src="src/assets/icon.png" alt="Logo Budgestion" width="120">

# Budgestion

**Application mobile de gestion de budget, écrite en Python avec Flet et compilée en APK Android.**

![Version](https://img.shields.io/badge/version-1.1.0-22c55e)
![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![Flet](https://img.shields.io/badge/Flet-1.0.3-0175C2?logo=flutter&logoColor=white)
![Android](https://img.shields.io/badge/Android-APK-3DDC84?logo=android&logoColor=white)

[**Télécharger l'APK**](../../releases)

</div>

## En bref

Budgestion permet de fixer un budget mensuel, de le répartir par catégorie et de suivre ses dépenses au jour le jour,
avec des graphiques pour voir où part l'argent. Toutes les données restent sur le téléphone.

| | |
|---|---|
| 💰 **Budgets** | budget global et budget par catégorie, avec contrôles de cohérence entre les deux |
| 🧾 **Dépenses** | ajout et suppression rapides, sélecteur de date en français |
| 🎨 **Catégories** | personnalisables : nom, icône et couleur |
| 📊 **Statistiques** | graphiques en barres, en courbes et en camembert (`flet_charts`) |
| 🔒 **Données locales** | stockage JSON sur le téléphone, aucun compte ni serveur |
| 🧭 **Prise en main** | tutoriel au premier lancement et catégories par défaut |

L'application s'organise en quatre onglets : **Accueil**, **Stats**, **Budget** et **Paramètres**.

## Points techniques notables

- **Une seule base de code Python** pour une application mobile native (Flet s'appuie sur Flutter).
- **Interface asynchrone** (`asyncio`) : lecture et écriture des données sans bloquer l'interface.
- **Données par mois** : chaque mois a sa propre sauvegarde, et les mois passés sont nettoyés automatiquement.
- **Build de release propre** : `build-release.ps1` produit des APK signés, un par architecture (`--split-per-abi`),
  et demande le mot de passe du keystore au lancement, sans jamais l'enregistrer.

## Stack

`Python` · `Flet` · `flet_charts` · `asyncio` · `JSON (SharedPreferences)` · `PowerShell` · `Android`

## Installer

L'APK est disponible dans les [Releases](../../releases). L'application n'est pas publiée sur le Play Store : Android
affichera un avertissement à l'installation.

## Lancer depuis les sources

```powershell
pip install flet==1.0.3 flet_charts==1.0.3
flet run src
```

## Compiler l'APK

```powershell
.\build-release.ps1
```

Le script compile des APK signés avec `flet build apk --split-per-abi`. Le mot de passe du keystore est demandé au
lancement et jamais stocké.

---

## Auteur

**Lucas Gagosz** : étudiant en BUT Réseaux et Télécommunications (parcours Cybersécurité) à l'IUT de La Roche-sur-Yon,
en alternance.

[LinkedIn](https://www.linkedin.com/in/lucas-gagosz-a58440357) · [Portfolio](https://lucas-gagosz-webfolio.netlify.app) · [GitHub](https://github.com/YarlCactus)
