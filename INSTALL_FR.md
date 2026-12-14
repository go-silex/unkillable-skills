# Installer le plugin Unkillable (5 minutes)

Le plugin ajoute à ton outil IA les rituels de ton second cerveau : vider l'inbox, clore une session, brancher un outil, faire le point en début de session. Choisis une seule méthode d’installation par outil.

## 0. Ce qu'il te faut

- **Claude Code** (app Claude desktop, onglet Code, ou terminal) : un compte Claude payant (Pro, Max, Team ou Enterprise). Rien d'autre à installer.
- **Codex, OMP ou Antigravity** : vérifie que **Git** est installé dans le Terminal (Mac) ou PowerShell (Windows) avec `git --version`. Une réponse du type `git version 2.x` : c'est bon. Sinon :
  - **Mac** : tape `xcode-select --install`, puis clique **Installer** dans la fenêtre qui s'ouvre (5 à 10 minutes, ton mot de passe Mac peut être demandé). Ça installe aussi Python, utile pour les skills `slides` et `onepage`.
  - **Windows** : installe **Git for Windows** depuis [git-scm.com/downloads/win](https://git-scm.com/downloads/win), options par défaut, en gardant cochée l'option qui ajoute Git au PATH.
  - Puis ferme et rouvre ton outil pour qu'il voie Git.

**Après l’installation**, aucun skill n’exige Node.js ni Bash pour suivre sa procédure principale ; seul `onepage` exige Python 3.8+, sans paquet tiers, pour produire sa page. La ligne `Needs` de chacun indique les accès et outils nécessaires. Pour `slides` et `onepage`, un navigateur sert à relire le résultat. Pour `slides`, le contrôle automatique et l’export en un seul fichier utilisent aussi Python 3.8+ ; si Python manque, tu peux conserver le brouillon HTML et le vérifier manuellement. Vérifie `python3 --version` ou `py -3 --version` sous Windows dans l’environnement de ton assistant.

## 1. Installer, selon ton outil

### Claude Code (app desktop ou terminal)

Dans une conversation, tape ces deux lignes, l'une après l'autre (copie-colle la première, elle est longue) :

```
/plugin marketplace add https://raw.githubusercontent.com/go-silex/unkillable-skills/main/install/claude-marketplace.json
/plugin install unkillable@unkillable-companies
```

Puis, une seule fois, active les mises à jour automatiques : tape `/plugin`, va dans **Marketplaces**, choisis `unkillable-companies`, puis **Enable auto-update**. Les nouveaux skills arriveront tout seuls.

Cette méthode télécharge le plugin en ZIP depuis GitHub : pas besoin de Git. Si tu as déjà Git, `/plugin marketplace add go-silex/unkillable-skills` marche aussi (garde une seule des deux méthodes).

### Codex

Dans un terminal :

```
codex plugin marketplace add go-silex/unkillable-skills
```

Puis lance `codex plugin add unkillable@unkillable-companies` ou installe **Unkillable** depuis `/plugins`. Ouvre une nouvelle conversation. Pour actualiser le catalogue : `codex plugin marketplace upgrade`. Dans ChatGPT, vérifie séparément les skills et connecteurs disponibles dans ton espace de travail.

### OMP

Dans un terminal :

```sh
omp plugin marketplace add go-silex/unkillable-skills
omp plugin install unkillable@unkillable-companies
```

Dans une nouvelle session, utilise `/skill:brain-check`. Les autres skills s’appellent sur le même modèle, par exemple `/skill:welcome`.

### Antigravity

Dans un terminal :

```
agy plugin install https://github.com/go-silex/unkillable-skills
```

Pour recevoir les nouveaux skills : relance la même commande.

## 2. Ouvrir ton cerveau

Ouvre ton dossier de notes dans l'outil (le dossier qui contient ton `AGENTS.md`). Puis lance `brain-check` : il vérifie que tout est en place et te demande avant de changer quoi que ce soit.

En équipe, indique où se trouve le modèle à jour et qui le maintient. Par exemple, la communication garde la charte dans Drive ou SharePoint ; `slides` prépare une présentation et `onepage` une page à lire, chacun en **HTML distinct**. Si l’assistant ne peut pas lire le modèle, rétablis l’accès au lieu de créer une deuxième version. Le partage du résultat est une décision séparée.

## 3. Les commandes du quotidien

| Pour… | Claude Code | Codex (menu `$` du plugin) | Antigravity |
|---|---|---|---|
| Faire le point en début de session | `/unkillable:welcome` | `unkillable:welcome` | `/welcome` |
| Clore une session | `/unkillable:done` | `unkillable:done` | `/done` |
| Noter une idée vite | `/unkillable:capture` | `unkillable:capture` | `/capture` |
| Ranger l'inbox | `/unkillable:inbox` | `unkillable:inbox` | `/inbox` |
| Brancher un nouvel outil (CRM, mail…) | `/unkillable:connect` | `unkillable:connect` | `/connect` |
| Te faire challenger avant de trancher | `/unkillable:challenge` | `unkillable:challenge` | `/challenge` |

Tu peux aussi le dire avec tes mots : « on reprend », « on clôture », « vide mon inbox », « j'ai connecté Attio ».

La liste complète des skills est dans le [README](README.md).

## Si ça bloque

| Message | Solution |
|---|---|
| `Executable not found in $PATH: "git"`, `Command 'git' not found` (Windows), `Failed to clone`, `git: command not found` | Git manque. Claude Code : utilise la première commande de l'étape 1 (l'adresse en `https://`), elle n'a pas besoin de Git. Codex ou Antigravity : installe Git (étape 0), puis ferme et rouvre l'outil. |
| `xcrun: error: invalid active developer path` (Mac) | Les outils Apple sont absents ou cassés après une mise à jour de macOS : `xcode-select --install`, puis rouvre l'outil. |
| `Plugin "unkillable" not found in marketplace` | La première commande (`marketplace add`) a échoué ou n'a pas été lancée : relance-la, puis la seconde. |
| Les commandes `/unkillable:` n'apparaissent pas | Ouvre une nouvelle conversation (ou redémarre l'app). |
| `python3: command not found` pendant `slides` | Demande la vérification manuelle du brouillon. Pour un export monofichier, utilise un environnement autorisé avec Python 3.8+. |
| `python3: command not found` pendant `onepage` | Le skill s’arrête avant de produire la page. Utilise un environnement autorisé avec Python 3.8+. |

## Bon à savoir

- `connect` déclare le rôle d’un outil déjà connecté. Si une source obligatoire est inaccessible, rétablis l’accès : une copie locale ne la remplace pas. Une source facultative absente peut être signalée et omise.
- Conserve tes règles dans `AGENTS.md` et vérifie que l’outil les a chargées. Si plusieurs fichiers d’instructions coexistent, examine-les avant de changer ton installation.
- L’accès à un outil ne vaut pas autorisation d’écrire. Vérifie le résultat et la destination avant d’approuver un envoi ou une publication.
