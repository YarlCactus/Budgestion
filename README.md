# Budgestion

Application mobile de gestion de budget, développée en Python avec [Flet](https://flet.dev) et compilée en APK Android.

- Budget global et budget par catégorie, avec contrôles de cohérence
- Ajout et suppression de dépenses, sélecteur de date, catégories personnalisables (icône et couleur)
- Statistiques en graphiques (barres, courbes, camembert) avec `flet_charts`
- Données conservées en JSON sur le téléphone

## Télécharger

L'APK est disponible dans les [Releases](../../releases). L'application n'est pas publiée sur le Play Store : Android affichera un avertissement à l'installation.

## Lancer depuis les sources

```powershell
pip install flet==1.0.3 flet_charts==1.0.3
flet run src
```

## Compiler l'APK

`build-release.ps1` compile des APK signés (un par architecture) avec `flet build apk --split-per-abi`. Le mot de passe du keystore est demandé au lancement, jamais stocké.
