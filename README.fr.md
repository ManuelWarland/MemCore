# MemCore

### Ton IA se souvient, enfin.

Une petite base de données locale de ce qui mérite d'être gardé — décisions,
corrections, « on a déjà essayé ça » — **partagée par tous** les outils IA que
tu utilises, interrogeable en langage naturel, à travers tous tes projets.

Pas de démon. Pas de cloud. Pas de télémétrie. Un fichier SQLite qui t'appartient.

🇬🇧 [English version](README.md) · la référence technique complète (config MCP
par outil, API, schéma SQL) est dans le README anglais.

---

## Tu as déjà eu cette conversation

Tu es à fond dans un projet avec un agent IA. Ça avance super bien. Puis la
fenêtre de contexte se remplit, ou tu fermes le terminal, ou c'est juste
demain — et tu repars de zéro avec quelqu'un qui **ne sait plus qui tu es**.

Tu ré-expliques les contraintes. Tu ré-expliques, encore, que *« on a déjà
testé la version bufferisée et ça se bloque »*. Mardi dernier tu as passé une
heure à arbitrer un compromis de conception ; aujourd'hui l'agent te propose
pile l'option que tu avais écartée.

Et ça empire — il se met à inventer :

> **Toi :** Tu te rappelles, dans le projet de paiement, quand on a corrigé le
> bug de double débit ? On avait changé quoi exactement ?
>
> **Agent :** Oui — on a ajouté une clé d'idempotence sur la requête, mis la
> logique de retry derrière un mutex, et réglé le timeout à 8 secondes.

Rien de tout ça n'a eu lieu. Tu n'es même pas dans le dépôt de paiement là. Il
n'avait rien de réel pour répondre, alors il a sorti quelque chose qui *sonne*
juste — et tu ne le repères que parce que *toi* tu te souviens. La plupart du
temps, non.

Multiplie ça par chaque outil sur ta machine. Un agent ne sait pas ce que tu as
dit à un autre. Chacun se réveille vierge, à chaque fois. C'est **toi** qui es
devenu la mémoire. C'est ça, le bug.

## MemCore règle ça

MemCore est une petite base locale de **faits durables** — les décisions, les
corrections, le « voici comment ça marche vraiment », le « on a écarté ça et
voici pourquoi ». Chaque outil IA que tu lances lit et écrit dans **la même**
base.

Demande avant de ré-expliquer :

```
memory_search "pourquoi on a abandonné le design par file d'attente"
```

> Note `project`, écrite il y a trois semaines : *« design par file d'attente,
> deadlock en charge le 2026-08-02, revenu aux appels directs. »* — écrite dans
> un autre dépôt, retrouvée quand même.

Et quand il n'y a rien à trouver, il le dit — un simple *rien trouvé*, pas une
réponse improvisée avec assurance pour combler le vide.

Des corrections qui **tiennent**. Dis-lui une fois que l'API renvoie des
centimes, pas des euros ; note-le ; la session suivante — et l'outil suivant —
démarre déjà en le sachant.

Une trace. Chaque écriture est journalisée avec qui et quand. Un écrasement
garde l'ancienne version. Rien n'est jamais perdu en silence.

## Ce que ça donne concrètement

**Reprendre une session :**

> **Toi :** me revoilà, où on en était ?
>
> *(l'agent : `memory_recent`, `memory_search`)*
>
> **Agent :** Dernière vraie action il y a 40 minutes : firmware 1.0.84
> déployé, pièces de rechange commandées, en attente de livraison. Tu allais
> attaquer le guide utilisateur. Rien d'autre n'a bougé.

Pas une supposition. Pas un résumé périmé. L'état réel, reconstruit depuis ce
qui a été enregistré.

**La question inter-projets — réponse franche :**

> **Toi :** on avait bien standardisé le format de date européen partout, non ?
>
> **Agent :** *(`memory_search "format date"`)* Oui — note `feedback`, scope
> global, toujours d'actualité. Et il y a une note de suivi : l'export CSV est
> la seule exception, il reste en ISO-8601.

**Faire prendre un dépôt en main à un agent tout neuf :**

```
memory_list --scope mon-projet --type feedback
```

> Toutes les leçons que les dix dernières sessions ont apprises sur ce dépôt,
> en une liste — avant qu'il n'écrive une seule ligne.

**Ne pas re-débattre d'une décision tranchée :** l'agent commence à proposer une
approche, vérifie MemCore d'abord, tombe sur la note où cette approche avait
déjà échoué, et propose autre chose. Tu ne vois même pas le faux départ.

**Clore la session :**

> **Toi :** memcorise-moi tout ça.
>
> *(l'agent écrit les faits durables de la session — ce qui est livré, ce qui
> reste ouvert, ce qu'on a décidé — dans MemCore)*

> ***memcoriser*** *(v.) : le noter une bonne fois, pour qu'aucune IA n'ait
> jamais à le redemander.*

## Pourquoi ce nom

Le **noyau** (*core*) de la mémoire. Pas un transcript, pas un log, pas « tout
ce que le modèle a jamais vu » — la petite partie sélectionnée et durable. La poignée
de faits que, si tu les perdais, tu devrais douloureusement re-gagner.

## La seule décision de conception qui compte

**Rien n'est capturé automatiquement.** Pas de hook en arrière-plan, pas de
démon qui surveille ta session. Une IA écrit dans MemCore comme elle s'écrit une
note à elle-même — délibérément, quand quelque chose mérite vraiment d'être
gardé. Ce seul choix explique pourquoi c'est petit, rapide, et pourquoi ça ne
casse pas : il n'y a presque rien qui puisse mal tourner.

## Ce que ça ne fait pas

MemCore te rend le texte qui a été écrit, avec son scope, sa date, tout son
historique. Demande-lui une chose que personne n'a jamais notée et tu obtiens
*rien trouvé* : un blanc honnête, pas une réponse plausible improvisée sur le
moment. Le mode d'échec, c'est « rien trouvé », que tu remarques, plutôt que
« ça sonne juste », que tu ne remarques pas.

Il ne va pas plus loin. Il ne juge pas si un fait stocké est encore *vrai* ou
*d'actualité* — ça, c'est à celui qui l'écrit, d'où la discipline d'écriture
stricte plus bas. Et une IA peut toujours mal lire un résultat qu'elle a
pourtant retrouvé. Ce que MemCore supprime, c'est la seule panne que tu ne peux
pas rattraper seul : une IA qui comble un trou de connaissance par de
l'invention.

---

## Un dispositif qui marche bien autour de lui

MemCore est la **couche de recherche**. Il se marie bien avec une base de
connaissance en fichiers plats et un peu de discipline — le motif « LLM wiki »
([la note de Karpathy](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)) :

- **Les fichiers comme source de vérité** — un vault Markdown (Obsidian s'y prête
  bien). Des notes qu'une IA lit, qu'un humain édite, que git compare.
- **Un classement auquel une IA peut se fier** —
  [IPCRA](https://asknadir.com/masterclass/methode-ipcra) ou
  [PARA](https://fortelabs.com/blog/para/) : quelques dossiers mutuellement
  exclusifs et un test de tri, pour qu'il soit toujours clair ce qui est actif,
  ce qui est de référence, ce qui est terminé. Ça compte double quand une IA lit
  le vault — le dossier lui dit ce qui est vivant.
- **Un fichier de schéma** que l'IA lit en premier (comment tu veux qu'elle se
  comporte, avec qui elle travaille). Le scope `global` de MemCore peut aussi
  porter ça.
- **MemCore comme index** — rappel rapide sur tous les scopes à la fois, ce
  qu'un simple dossier de fichiers ne donne pas. Tu gardes fichiers et index
  synchronisés ; MemCore ne réécrit jamais tes fichiers en silence.
- **Un journal append-only** pour la vue chronologique que les notes éparpillées
  perdent, et un **passage de cohérence périodique** (« lint ») pour les
  contradictions, chemins périmés et notes orphelines.

Choisis les noms de dossiers et les gabarits par projet qui collent à ton
travail — c'est le motif qui compte, pas la disposition précise.

---

## Fonctionnalités

Fonctionne avec Claude Code, Codex CLI, Kimi Code, OpenCode, AgentRoom — ou tout
outil qui parle [MCP](https://modelcontextprotocol.io) ou peut lancer un script.

| | |
|---|---|
| **Local & privé** | Un seul `memcore.db` (SQLite standard). Lisible par n'importe quel outil. Rien ne quitte la machine. |
| **Multi-client** | Serveur MCP, CLI, pont JSON ligne-par-ligne, ou SQLite direct — tout lit/écrit la même base. |
| **Recherche plein texte** | FTS5 sur tous les scopes. Une requête multi-mots tente d'abord un ET strict, puis retombe sur un OU classé — un mot manquant ne met jamais la recherche à zéro. |
| **Provenance & audit** | Chaque création / mise à jour / conflit / caviardage de secret / archivage / restauration est journalisé (`memory_events`) avec acteur + origine + référence de session. |
| **Concurrence sûre** | Verrouillage optimiste via `expected_updated_at`. Deux écrivains simultanés → `conflict`, rien n'est écrasé en silence. |
| **Suppressions réversibles** | Archivage (soft-delete) → restauration. Les versions écrasées sont gardées dans l'historique. |
| **Contrôle d'accès par connexion** | `--readonly` et/ou `--scope <nom>`, **imposé côté serveur** (une connexion verrouillée ne peut pas sortir de son scope même si elle le demande). |
| **Hygiène des secrets** | Les valeurs qui ressemblent à un secret (clés API, tokens, lignes `password: …`) sont **caviardées** à l'écriture — la note est gardée, la valeur retirée, le caviardage signalé et audité. Les fichiers `credentials_*` sont exclus de l'import par leur nom. |
| **Sync incrémental** | `memcore.py sync` ne réimporte que les fichiers Markdown dont le mtime a changé — un passage sans changement ne touche pas la base. |
| **Recherche sémantique (option)** | Installe `sqlite-vec` + `fastembed` et MemCore mêle le FTS à une recherche vectorielle par plus proches voisins (modèle de phrases multilingue) — retrouve des entrées sur la même idée sans mot-clé commun. Les embeddings sont calculés hors du chemin d'écriture : un serveur MCP en lecture/écriture calcule ceux des entrées nouvelles ou modifiées en arrière-plan, quelques secondes après l'écriture, et `embed-backfill` le fait à la demande. Non installé → lexical seul, zéro dépendance. |

---

## Installation

```bash
git clone https://github.com/ManuelWarland/MemCore.git
cd MemCore
python scripts/memcore.py init          # crée la base
python scripts/memcore.py healthcheck   # auto-test bout en bout (~1s)
```

**Emplacement de la base** — par défaut `~/MemCore/memcore.db`. Change-le via la
variable d'environnement `MEMCORE_DB_PATH` (un dossier synchronisé, un volume
chiffré, un dossier de projet…).

`memcore.db` est **git-ignoré** — le code se partage, tes mémoires non.

**Recherche sémantique (option)** — `pip install -r requirements-semantic.txt`
puis `python scripts/memcore.py embed-backfill`. Ajoute `sqlite-vec` (petite
extension C) et `fastembed` (ONNX, pas PyTorch). Modèle par défaut :
`paraphrase-multilingual-mpnet-base-v2` (~1 Go, téléchargé une fois) ;
`MEMCORE_EMBED_MODEL` pour en changer, `MEMCORE_SEMANTIC=0` pour couper.

**Calcul en arrière-plan** (serveur MCP seulement) : après une écriture, le
serveur calcule les embeddings en attente en quelques secondes, sans ralentir
l'écriture. Quand plusieurs serveurs partagent la même base (un par session
d'IA), un bail enregistré dans la base fait qu'un seul d'entre eux charge le
modèle pour ce travail. Le calcul démarre 90 s après le serveur, pour ne pas
gêner le démarrage du client. Réglages : `MEMCORE_AUTO_EMBED=0` le coupe,
`MEMCORE_AUTO_EMBED_DELAY` (secondes, 90 par défaut) et
`MEMCORE_AUTO_EMBED_INTERVAL` (secondes entre deux vérifications au repos, 10
par défaut). Les connexions en lecture seule ne le lancent jamais.

**Modèle déchargé au repos** : un processus libère le modèle après 10 minutes
sans recherche ni calcul, et le recharge à la demande suivante (en arrière-plan
pour un serveur : la recherche par mots répond pendant ce temps). Mesuré sous
Windows : environ 1,9 Go de mémoire privée avec le modèle, 0,55 Go une fois
déchargé, donc à peu près 1,3 Go rendu par session d'IA au repos. Le
rechargement prend 15 à 30 s sur un disque dur. `MEMCORE_EMBED_IDLE` règle le
délai en secondes (600 par défaut, `0` garde le modèle chargé).

---

## Mise à jour

MemCore est un dépôt git, pas un paquet — la mise à jour se fait comme
l'installation :

```bash
cd MemCore
git pull
```

C'est toute la procédure. **Ta base n'est pas touchée** — `memcore.db` est
git-ignoré, et si une version change le schéma, la prochaine commande que tu
lances le migre sur place (sens unique, idempotent, entrées existantes
préservées). Voir `CHANGELOG.md` pour le détail.

- `python scripts/memcore.py version` — ce que tu as installé (hors ligne).
- `python scripts/memcore.py check-updates` — demande à GitHub le tag de la
  dernière release et te dit si tu es en retard. **Sur demande** : c'est la
  seule commande de MemCore qui fait un appel réseau, elle ne tourne jamais
  toute seule, et elle n'envoie qu'un GET non authentifié.
- Tu préfères une notification ? Sur GitHub, **Watch → Custom → Releases**.

---

## En tant qu'humain (CLI)

Tout affiche du JSON sur stdout.

```bash
python scripts/memcore.py search "limite de débit telegram"
python scripts/memcore.py recent
python scripts/memcore.py list --scope mon-projet          # parcourir un scope
python scripts/memcore.py list --type feedback             # toutes les leçons
python scripts/memcore.py list --archived                  # ce qui est archivé
python scripts/memcore.py scopes
python scripts/memcore.py stats
python scripts/memcore.py version                          # version + schéma de ce dépôt (hors ligne)

python scripts/memcore.py add \
  --scope "mon-projet" --type "feedback" \
  --name "prefere-les-tabs" \
  --description "Résumé en une ligne, sert au classement lors du rappel" \
  --content "La note complète."

python scripts/memcore.py sync                             # réimport .md incrémental
python scripts/memcore.py backup [--dest CHEMIN]           # copie cohérente (API backup SQLite)
python scripts/memcore.py embed-backfill                   # embeddings manquants (sémantique)
python scripts/memcore.py search "comment je sauvegarde en ligne" --hybrid    # FTS + vecteur (~5-15s à froid)
python scripts/memcore.py search "comment je sauvegarde en ligne" --semantic  # vecteur seul
```

**Ce que ça renvoie** — chaque commande écrit du JSON sur stdout. `search`
renvoie l'entrée complète plus un `snippet` surligné et un `rank` de
pertinence ; `recent` et `list` renvoient la forme d'en-tête allégée ; rien
trouvé = un simple `[]` :

```console
$ python scripts/memcore.py search "queue design deadlock"
[
  {
    "id": 1,
    "scope": "payments-api",
    "type": "project",
    "name": "queue-ingest-dropped",
    "description": "Queue-based ingest abandoned — buffered writes deadlock under load",
    "content": "Load test past 200 req/s deadlocks the buffered writer. Switched to direct writes plus optimistic retry. See PR 412. Do not reintroduce a write queue without a load test that proves it holds.",
    "source_path": null,
    "updated_at": "2026-08-31T19:02:21.258146+00:00",
    "snippet": "Load test past 200 req/s [deadlocks] the buffered writer. Switched to...",
    "rank": -1.3496562315877076
  }
]

$ python scripts/memcore.py recent --limit 2
[
  {
    "id": 3,
    "scope": "payments-api",
    "type": "reference",
    "name": "oncall-runbook",
    "description": "On-call runbook is in the wiki, not the repo",
    "updated_at": "2026-08-31T19:02:21.863622+00:00"
  },
  {
    "id": 2,
    "scope": "global",
    "type": "feedback",
    "name": "prefers-direct-writes",
    "description": "Prefers direct writes over buffering on latency-sensitive targets",
    "updated_at": "2026-08-31T19:02:21.579769+00:00"
  }
]

$ python scripts/memcore.py search "something never recorded"
[]
```

`type` vaut `user` / `feedback` / `project` / `reference`. L'upsert est
automatique sur `scope` + `name`.

---

## En tant qu'IA (MCP)

Le serveur MCP a besoin du SDK MCP officiel pour Python, version 2. Installe-le une
fois avec `pip install "mcp>=2,<3"` (la CLI et le pont n'ont besoin de rien).

Ajoute MemCore comme serveur MCP local. **La forme exacte de la config dépend de
l'hôte** — la table complète (Claude Code, Codex, Kimi, OpenCode) et les
définitions des outils sont dans le [README anglais](README.md#use-it--as-an-ai-assistant-mcp).
Exemple Claude Code :

```json
{
  "mcpServers": {
    "memcore": {
      "type": "stdio",
      "command": "python",
      "args": ["/chemin/absolu/vers/MemCore/scripts/memcore_mcp.py",
               "--actor", "claude", "--origin", "terminal"]
    }
  }
}
```

Outils MCP : `memory_search` (avec `semantic`), `memory_write`, `memory_get`,
`memory_list`, `memory_recent`, `memory_history`, `memory_events`,
`memory_archive` / `memory_restore`, `memory_scopes`, `memory_stats`,
`memory_embed_status`, `memory_healthcheck`.

Profils d'accès par connexion : `--readonly`, `--scope <nom>`, ou les deux. Le
verrou de scope est imposé côté serveur (test adversarial `test_access_profiles.py`).

---

## Bien s'en servir

### Lire — chercher d'abord, par défaut

Cherche **avant** de :

- dire *« je ne sais pas »* ou *« il n'y a aucune trace de ça »*
- poser une question à laquelle l'utilisateur a peut-être déjà répondu
- proposer une approche — a-t-elle déjà été essayée et écartée ?
- confirmer ou corriger quelqu'un de mémoire
- traiter un résultat surprenant comme un mystère

En début de session : `memory_recent` + un `memory_search` ciblé pour
reconstruire l'état réel — pas de supposition, pas de résumé tiré d'une
checklist mentale périmée. Chercher ne coûte rien. Le coût de *ne pas* chercher,
c'est le mensonge confiant que cet outil existe pour supprimer.

### Écrire — seulement ce que tu détesterais re-gagner

Écris quand :

- une **décision** a été prise — surtout après un compromis ou un débat
- une **correction** est intervenue — *« non, c'est des centimes, pas des euros »*
- une **impasse** a été atteinte — *« essayé le design par file, deadlock en charge, revenu en arrière »*
- tu as appris **comment le montage marche vraiment** et ce n'est ni dans le code ni dans la doc
- l'utilisateur a exprimé une **préférence**

N'écris pas : le pas-à-pas de ce que tu viens de faire, ce que git ou le code
enregistrent déjà, ce qui ne compte que pour cette conversation, des
« pense-bête » pour toi-même. Écris **quand le fait se cristallise**, pas en lot
à la fin — tu en oublieras la moitié.

### Comment en écrire une

- **Un fait par entrée.** `name` court en kebab-case. Une `description` qui dit
  ce que le fait *est* — elle sert au classement lors du rappel — pas « notes sur X ».
- Choisis le `type` honnêtement : `user` / `feedback` / `project` / `reference`.
- Pour `feedback` et `project` : mets **pourquoi ça compte** et **comment
  l'appliquer**. Une règle sans justification est mal appliquée ou ignorée.
- Dates relatives → absolues (« mardi dernier » → la vraie date).
- **Mets à jour** l'entrée existante (même `scope` + `name`) — pas de quasi-doublon.
- Si ça se révèle faux, **archive ou supprime**. Un fait périmé est pire que rien.

### Faire confiance à ce qu'on lit

- Une mémoire rappelée est un **contexte de fond, pas un ordre neuf** — c'est ce
  qui était vrai *au moment où elle a été écrite*.
- Si elle nomme un fichier, une fonction, un flag : **vérifie qu'il existe
  encore** avant d'agir dessus.
- Un fait *« pas encore fait / en attente »* est **périssable** — revérifie-le,
  ne construis pas dessus.
- *« l'utilisateur a choisi X »* — était-ce sa décision propre, ou ta suggestion
  qu'il a acceptée ? N'attribue pas une décision à tort.

---

## Ce qui n'est PAS stocké

1. Les fichiers `credentials_*.md` d'un arbre Markdown importé sont **exclus par
   leur nom** — jamais importés.
2. Tout le reste est **caviardé, pas rejeté** : les sous-chaînes qui ressemblent
   à un secret (clés privées, `ghp_…`, `sk-…`, tokens Telegram, JWT, lignes
   `password:` / `api_key =`…) sont remplacées par `[REDACTED]`. La note est
   gardée, le caviardage retourné à l'appelant et journalisé.

Si une IA a besoin d'un vrai identifiant, elle demande à l'utilisateur — pas ici.

---

## Sauvegarde & restauration

`python scripts/memcore.py backup [--dest CHEMIN]` fait une copie cohérente (API
backup SQLite, sûre même sous écriture concurrente). Vise un dossier lui-même
sauvegardé.

Restauration, du pire au moins pire :

- **Base corrompue, une sauvegarde existe** → arrête tous les outils qui
  utilisent MemCore, remplace `memcore.db` par la sauvegarde, `memcore.py healthcheck`.
- **Plus de base, mais les `.md` sources existent** → `import_claude_md.py` puis
  `import_md.py` reconstruisent l'index. Perdu : `memory_history`,
  `memory_events`, les archives — le contenu vivant de chaque entrée ayant un
  `.md` revient.
- **Base saine mais MCP muet** → `memcore.py healthcheck` (si `ok`, c'est la
  couche MCP) : redémarre complètement l'hôte, vérifie son entrée
  `mcpServers.memcore`. La CLI fonctionne sans MCP en attendant.

---

## Contribuer & support

Projet personnel, maintenu sur le temps libre — les issues et pull requests sont
lues, mais les réponses peuvent être lentes.

- **Bug** → [ouvrir une issue](../../issues/new/choose)
- **Question ou idée** → [Discussions](../../discussions)
- **Sécurité** → [SECURITY.md](SECURITY.md) (signalement privé)
- **Envoyer une PR** → [CONTRIBUTING.md](CONTRIBUTING.md)

## Crédits

Conçu et écrit par **Claude** (Anthropic), dirigé par **Manuel Warland**
([@ManuelWarland](https://github.com/ManuelWarland)), qui le maintient.

## Licence

[MIT](LICENSE) — Copyright (c) 2026 Manuel Warland.
