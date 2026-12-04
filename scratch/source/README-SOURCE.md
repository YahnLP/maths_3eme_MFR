# Code source correspondant (AGPL-3.0, article 6 et 13)

Ce dossier met à disposition le code source de l'éditeur Scratch hébergé dans le dossier parent.

- **Programme d'origine** : https://github.com/scratchfoundation/scratch-gui, version 5.3.0, commit `dae2a97a5bb0cd8a7513fafd60f9e7488f2a89a4`, licence AGPL-3.0-only.
- **Archive complète modifiée** : `scratch-gui-5.3.0-modifie.tar.gz` (sans `node_modules`, `build` ni `.git`).
- **Modifications** : `modifications.patch` (fichier `src/playground/render-gui.jsx`, 4 décembre 2026). Elles ajoutent le chargement d'un exercice `.sb3` (paramètre `?sb3=`) et un lien vers ce code source.
- **Exercices** : `../sb3/ex1.sb3` à `ex6.sb3`, générés par `sb3gen.py`.

## Compiler soi-même

```
tar xzf scratch-gui-5.3.0-modifie.tar.gz && cd scratch-gui
npm install --legacy-peer-deps --ignore-scripts
npm install --no-save react@16.14.0 react-dom@16.14.0
mkdir -p src/generated && echo "module.exports = '';" > src/generated/microbit-hex-url.cjs
NODE_OPTIONS=--openssl-legacy-provider NODE_ENV= BUILD_MODE=playground npx webpack --mode production
```

Le résultat est dans `build/`. L'archive contient déjà le fichier `src/generated/microbit-hex-url.cjs` vide (l'extension micro:bit est désactivée).
Les licences des dépendances sont dans `../THIRD-PARTY-LICENSES.txt`.
