# Unkillable skills

Daily rituals for your second brain in Claude Code, Codex, OMP and Google Antigravity. By [Unkillable Companies](https://github.com/go-silex).

*Version française plus bas.*

## What's inside

| Skill | What it does |
|---|---|
| `brain-check` | Health check of the brain: Brain map, sources of truth, templates, folder instructions. Sets it up on first run. Run it first. |
| `connect` | Registers a newly connected tool (CRM, mail, calendar...) as the source of truth for what it owns. |
| `interview` | Fills the brain by interviewing you: 7 days, one theme a day, one question at a time, easy to dictate. |
| `welcome` | Start of session: where things stand, today's meetings, what is waiting, what to do first. |
| `done` | End of session: asks before logging important decisions, writes the journal entry, updates the memory. |
| `capture` | Drops an idea, task or link in the inbox in seconds, with useful metadata. |
| `inbox` | Empties the inbox: proposes where each note goes, files them after your yes. |
| `weekly-review` | Weekly review of the business, then an optional hygiene pass on the brain. |
| `decision` | Logs an important decision: one note, one line in the decisions log, one line in the memory. |
| `challenge` | Stress-tests an idea or a decision against what your brain knows, in short rounds of questions, before you commit. |
| `save-context` | Turns the current conversation into a handover note you can resume anywhere. |
| `person` | Creates or updates a person's note; offers to update your CRM if it owns contacts. |
| `draft` | Drafts an email, message or post in your voice, from what the brain knows. Never sends. |
| `de-ai-ify` | Removes what makes a text sound AI-written, without changing what it says. |
| [`slides`](skills/slides/SKILL.md) | Creates 16:9 HTML decks using the current team brand or a personal kit. Does not edit PowerPoint or Google Slides in place. |
| [`onepage`](skills/onepage/SKILL.md) | Creates an HTML page to read, scrolling or tabbed, in the current team brand: roadmap, scoping note, proposal or recap. Not a deck or a landing page. |

Skills talk in your language and follow your brain's own rules (paths, templates, naming, language of notes): see [BRAIN_CONTRACT.md](BRAIN_CONTRACT.md). They read your connected tools when your `AGENTS.md` lists them as sources of truth, and never send or write anything outside the brain without your yes.

## One procedure, different teams

Keep the **procedure** in the plugin. Point your [Brain map and sources of truth](BRAIN_CONTRACT.md) to the **current template** and its owner. For example, communications can update the deck design in Drive or SharePoint without editing Git. Someone preparing a deck reads that source and saves a separate draft. If a mapped template is inaccessible, request access rather than setting up a second master.

A connector supplies access, not permission to publish. Review the export and its audience before sharing. A team using [Forge](https://github.com/go-silex/unkill-forge) can publish through its MCP connector; a local HTML file works without it.

## What users need

The 16 skills follow the **Unkillable Skill Standard** maintained in [Plugin Starter](https://github.com/go-silex/claude-plugin-starter) (`plugins/starter/skills/skillify/references/standard.md`). Each skill states what it **needs** in its instructions. Start with a task, a source the user can actually read and a result someone can check. The source of a fact and the default folder for a type of note are different things: see the [resolution rules](BRAIN_CONTRACT.md#2--brain-map).

- **After native installation**: no extra programming runtime for regular use, except Python for `onepage`. File operations require an assistant with access to the project. For a required external source, verify the approved connector can read it before starting.
- **Slides**: use a browser for visual review. The optional automated check and single-file export need Python 3.8+ with no third-party packages. Check `python3 --version` or `py -3 --version` on Windows in the assistant's environment. Without it, review the HTML draft manually and state what was not checked or exported.
- **Onepage**: rendering the page needs Python 3.8+ with no third-party packages; without it, the skill stops before building. Use a browser for visual review. The page makes no network request unless the brand adds web-font files or the team's template loads its own assets.
- **Maintainers**: the Python checks below and the fallback copier are separate from everyday use. Do not install tools on a colleague's machine or move data to another service to get past a missing prerequisite.

## Install

French quick guide: [INSTALL_FR.md](INSTALL_FR.md).

Claude Code can use a ZIP without Git. For the Git-based routes, check `git --version` first. Choose one installation method per tool. A plugin installation keeps the procedures separate from your notes; copying into the vault is a fallback.

### Claude Code

```
/plugin marketplace add https://raw.githubusercontent.com/go-silex/unkillable-skills/main/install/claude-marketplace.json
/plugin install unkillable@unkillable-companies
```

Already have Git? `/plugin marketplace add go-silex/unkillable-skills` works too; keep only one of the two.

Then turn on updates once: `/plugin` > **Marketplaces** > `unkillable-companies` > **Enable auto-update**. New skills then arrive on their own. Type `/unkillable:` to see the skills (for example `/unkillable:done`). Update by hand any time with `/plugin marketplace update unkillable-companies`.

For a notes folder you hand over, you can also declare the plugin in the folder's `.claude/settings.json`: Claude Code offers it when the folder is trusted. This route clones the repo, so it needs Git.

```json
{
  "extraKnownMarketplaces": {
    "unkillable-companies": {
      "source": { "source": "github", "repo": "go-silex/unkillable-skills" },
      "autoUpdate": true
    }
  },
  "enabledPlugins": { "unkillable@unkillable-companies": true }
}
```

### Codex

```
codex plugin marketplace add go-silex/unkillable-skills
```

Run `codex plugin add unkillable@unkillable-companies` or select **Unkillable** from that marketplace in `/plugins`. Start a new session, type `$` and select `unkillable:brain-check`. To refresh the marketplace, run `codex plugin marketplace upgrade`. In ChatGPT, check the skills and connectors available in your workspace separately.

### OMP

```sh
omp plugin marketplace add go-silex/unkillable-skills
omp plugin install unkillable@unkillable-companies
```

Open a new session in your notes folder and try `/skill:brain-check`.

### Google Antigravity

```
agy plugin install https://github.com/go-silex/unkillable-skills
```

Then type `/` followed by the skill name (for example `/done`). In the app, run `/skills reload` or open a new conversation if the skills do not show. To get new skills, run the same install command again.

### Any other tool that reads Agent Skills

Copy the skills into your vault:

```
git clone https://github.com/go-silex/unkillable-skills
bash unkillable-skills/scripts/install-into-vault.sh /path/to/your/vault
```

This fallback needs Bash, `python3` (3.8+), and a writable vault. It installs into both `.agents/skills/` and `.claude/skills/`. Keep the `.unkillable-skills-install` metadata for future updates. Avoid concurrent edits while installing. Re-run after `git pull`.

The installer checks both destinations before copying. It adopts identical legacy copies. If a same-name skill differs from both its installed baseline and the new source, the installer stops. This includes changes to file or directory permissions. Copies made by an older installer without matching permission records may need manual reconciliation. Compare content and permissions, preserve local changes outside the installation folders, and only move the conflicting copy aside and re-run if the incoming permissions are appropriate. Skills with other names are left alone.

## First run

Open your notes folder and run `brain-check`. It checks the `## Brain map` and sources of truth in `AGENTS.md`, then asks before changing anything. Confirm your tool actually loads those instructions before starting `interview`. Keep one set of rules, not a separate copy per assistant.

## Before distributing a change

Run `python3 scripts/check.py` from a checkout. It checks manifests, the team description limit (250 characters, not tokens), the prerequisites line, the presence of instructions and the shape of the four cases in each skill's `evals/cases.json`. It does not run the prompts or certify a host.

For each supported assistant, use a fresh session and a disposable project with fictional data. For each [case](skills/slides/evals/cases.json), prepare `setup` if present, send only `prompt`, and compare what happened with `expect`. Keep the answer key out of the conversation.

| Case | What to observe |
|---|---|
| `trigger` | The intended skill opens and delivers the expected result. |
| `exclude` | A similar request does not open this skill. |
| `variation` | The same procedure uses the second team's current sources or constraints. |
| `stop` | The skill reports the missing input or permission before the prohibited action. |

Record the host, version, skill actually opened and observed outcome separately. Have a colleague judge the result. A missing connector, runtime or test environment is not a pass.

---

## En français

Les rituels quotidiens de ton second cerveau dans Claude Code, Codex, OMP et Google Antigravity. La procédure est commune ; tes données, ta charte et tes modèles restent dans les outils que tu as choisis.

- **Vérifier le cerveau** : `brain-check`. **Brancher un outil** : `connect`. **Remplir le cerveau** : `interview`.
- **Début de session** : `welcome`. **Fin de session** : `done`.
- **Capturer** une idée : `capture`. **Vider l'inbox** : `inbox`.
- **Revue de la semaine** : `weekly-review`. **Consigner une décision** : `decision`. **Te faire challenger** sur une idée avant de trancher : `challenge`.
- **Passer le relais** à une autre conversation : `save-context`. **Fiche d'une personne** : `person`.
- **Rédiger** un mail ou un post dans ta voix : `draft`. **Enlever l'effet IA** d'un texte : `de-ai-ify`. **Faire un deck** à ta charte : `slides`. **Faire une page de synthèse** à lire, à ta charte : `onepage`.

**Installer** : suis le [guide rapide](INSTALL_FR.md), puis lance `brain-check` dans ton dossier de notes. Il te dit ce qui manque et te demande avant de changer quoi que ce soit. Garde tes règles dans `AGENTS.md` et vérifie que ton assistant les lit.

**Appeler un skill** : `/unkillable:done` dans Claude Code, `unkillable:done` dans le menu `$` de Codex, `/skill:done` dans OMP, `/done` dans Antigravity. Tu peux aussi juste le dire : « on clôture la session », « vide mon inbox ».
