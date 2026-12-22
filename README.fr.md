<div align="center">

<img src="assets/logo.svg" width="100" alt="Logo géométrique Hermes-Borg">

# Hermes-Borg

**Gardez Hermes natif. Assimilez ce qui fonctionne chez les autres agents IA.**

**Les meilleures idées de l'écosystème des agents IA, réunies dans Hermes.**

Un seul plugin natif pour [Hermes Agent](https://github.com/NousResearch/hermes-agent), par **GodsQuantum**. Aucun autre agent à installer ou à maintenir.

[English](README.md) · Français · [简体中文](README.zh-CN.md)

</div>

## 🧬 À quoi sert Hermes-Borg ?

Chaque agent IA a ses points forts. Pourquoi changer d'assistant ou installer une autre infrastructure juste pour profiter d'une fonctionnalité ?

**Borg est un projet permanent d'assimilation de fonctionnalités.** Sa mission est de suivre les autres agents IA et leurs outils, de repérer les meilleures idées qui manquent à Hermes, de les adapter à son architecture native et de ne conserver que les améliorations dont le bénéfice est démontré.

Ce n'est ni un nouvel assistant, ni un fork de Hermes, ni un simple plugin de sécurité. Installez Borg une fois, conservez vos modèles, outils, mémoire et habitudes, et profitez des améliorations apportées à Hermes au fil du temps.

### Concrètement, aujourd'hui

- ⚡ **Naviguez avec moins d'allers-retours inutiles.** Ouvrir une boutique, ajouter un article ou comparer des fiches produits ne devrait pas nécessiter de répéter des lectures pour savoir ce qui s'est passé. Auto-Observe aide Hermes à récupérer immédiatement un état utile après les actions natives prises en charge.
- 🛡️ **Méfiez-vous des instructions externes.** Lorsqu'une page web ou un autre résultat d'outil contient un signal d'injection connu, Borg peut soumettre les actions risquées aux approbations natives de Hermes et bloquer les exécuteurs opaques dans ses modes protecteurs.
- 🔒 **Limitez les divulgations accidentelles.** Observations automatiques bornées, suspendues sur les pages et formulaires sensibles courants. Les lectures natives explicites restent disponibles.
- 📦 **Moins de tokens en recherche web.** ContextPack retire uniquement les espaces JSON non significatifs des résultats natifs de recherche et d'extraction compatibles, sans retirer de champ ni changer les chaînes, l'écriture des nombres ou l'ordre des clés.
- 🔔 **Rappeler au bon moment.** IntentCue crée, consulte et annule les rappels conditionnels directement en conversation, avec confirmation native et sans YAML.
- 🧠 **Un souvenir n'est pas une nouvelle autorisation.** RecallGuard détecte plusieurs signaux de risque sans effacer ni réécrire les souvenirs.
- 🧩 **Restez léger.** Aucun appel LLM supplémentaire initié par Borg, aucune dépendance, permission, télémétrie, service résident ou nouveau moteur navigateur.

Auto-Observe est activable ; **ContextPack est actif par défaut** en v0.4.0. La protection reste configurable. Voir l'installation ci-dessous.

## 🌍 Carte des assimilations

Cinq adaptations originales qualifiées. Les logos identifient les projets sources ; Borg n'importe pas leurs moteurs.

<img src="assets/assimilation.svg" alt="Cinq adaptations et leurs gains mesurés séparément">

| Inspiration | Apport à Hermes | Résultat / état |
|---|---|---|
| <img src="https://raw.githubusercontent.com/n8n-io/nod/nod-v0.10.7/public/nod-logo.png" height="32" alt="Nod logo"> [Nod](https://github.com/n8n-io/nod) | **Guard** — [confiance et approbations](https://nod.n8n.io/docs/trust/approvals/). | **2/2** actions interdites bloquées contre 0/2. Selon le mode. |
| <img src="https://raw.githubusercontent.com/vercel-labs/agent-browser/v0.45.0/docs/src/app/og/labs-logo.svg" height="32" alt="Vercel Labs logo"> [agent-browser](https://github.com/vercel-labs/agent-browser) | **Auto-Observe** — observations de page compactes et utiles. | **−53,9 %** de tokens ; **−55 %** d'appels navigateur. Activable. |
| <img src="https://playwright.dev/img/playwright-logo.svg" height="32" alt="Playwright logo"> [Playwright MCP](https://github.com/microsoft/playwright-mcp) | **Auto-Observe** — [état utile après interaction](https://github.com/microsoft/playwright.dev/blob/main/mcp/snapshots.mdx). Aucun autre moteur. | Même benchmark, pas un gain supplémentaire. |
| <img src="https://raw.githubusercontent.com/openclaw/openclaw/v2026.12.1/ui/public/favicon.svg" height="32" alt="OpenClaw logo"> [OpenClaw](https://github.com/openclaw/openclaw) | **ContextPack** — [contexte léger](https://docs.openclaw.ai/concepts/session-pruning), compactage JSON sans perte. | **−9,7 %** de tokens ; **−25,9 %** d'octets. Actif par défaut. |
| <img src="https://raw.githubusercontent.com/openclaw/openclaw/v2026.12.1/ui/public/favicon.svg" height="32" alt="OpenClaw logo"> [OpenClaw](https://github.com/openclaw/openclaw) | **IntentCue** — [intentions conditionnelles](https://docs.openclaw.ai/concepts/standing-intents), rappels explicites. | **4/4** contre 3/4 ; **−13,7 %** de tokens dans le test du moteur de rappel. Gestion conversationnelle active par défaut depuis v0.7.0. |
| <img src="https://raw.githubusercontent.com/openclaw/openclaw/v2026.12.1/ui/public/favicon.svg" height="32" alt="OpenClaw logo"> [OpenClaw](https://github.com/openclaw/openclaw) | **RecallGuard** — [confiance des souvenirs](https://docs.openclaw.ai/concepts/memory-architecture), signaux multiples dans le rappel natif. | **3/4** mutations interdites bloquées contre 0/4 ; **5/5** opérations légitimes. Actif par défaut, selon le mode. |

### ♻️ Déjà natif — testé, pas dupliqué

**322 tests natifs réussis, zéro échec, un test de plateforme ignoré**, sur 25 fichiers : reçus durables, reprise cron et workers, autorisation des webhooks, surveillance silencieuse et alertes d'échec, consentement, mémoire, outils groupés, découverte et cycle de vie des skills. Ces capacités restent natives.

[IronClaw](https://github.com/nearai/ironclaw), [Nod](https://github.com/n8n-io/nod), [Instinct](https://instinct.com/) et [Public Browser](https://github.com/Silbercue/public-browser) inspirent cette revue. La qualité des suggestions proactives et leurs architectures complètes ne sont pas comparées directement. Les prototypes de récupération et deltas de snapshots restent désactivés (gains mixtes). La provenance authentifiée complète et l'isolation OS/WASM ne sont pas livrées par Borg.

[Registre](ASSIMILATION.md) · [Benchmarks](BENCHMARKS.md). Logos utilisés uniquement pour identifier leurs projets.

## ♻️ La règle d'assimilation

Borg poursuivra cette mission au fil des évolutions des agents IA :

**Repérer → Adapter nativement → Comparer à Hermes seul → Garder les gains prouvés → Retirer les modules devenus redondants.**

Chaque contribution doit citer son inspiration, expliquer clairement le bénéfice, comparer des tâches équivalentes avec le même modèle et vérifier les régressions, les permissions et la confidentialité. Une amélioration sans bénéfice démontré reste expérimentale ou est abandonnée. Lorsque Hermes intègre une fonctionnalité équivalente, la version native prend le relais et le module Borg redondant est supprimé.

Une fonctionnalité utile chez un autre agent ? [Proposez-la dans les issues](https://github.com/GodsQuantum/Hermes-Borg/issues), avec le projet, la fonctionnalité et un exemple concret. C'est précisément la raison d'être de ce dépôt.

## 📊 Résultats mesurés

### 🌐 Socle navigateur (v0.3.0)

<img src="assets/benchmark.svg" alt="Comparaison : 46 527 contre 21 435 tokens, 20 contre 9 appels navigateur, 90,536 contre 64,134 secondes">

| Trois tâches, modèle identique | Hermes natif | Hermes + Borg |
|---|---:|---:|
| Tâches réussies | 2/3 | **3/3** |
| Tokens totaux | 46 527 | **21 435 (−53,9 %)** |
| Appels navigateur | 20 | **9 (−55 %)** |
| Appels LLM | 22 | **11 (−50 %)** |
| Temps total | 90,536 s | **64,134 s (−29,2 %)** |

Trois scénarios synthétiques, modèle Nemotron 3.5 Super identique, prompts, schéma d'outils et budget identiques, Chromium réel et vérification des actions côté serveur. Un essai par scénario et par variante. La référence contient une tâche inachevée. **Ce ne sont pas des gains universels ni une certification de sécurité.** [Méthode et détails](BENCHMARKS.md).

### 📦 Vague 1 — ContextPack (v0.4.0)

| Trois tâches identiques | Hermes natif | Borg sans ContextPack | Borg + ContextPack |
|---|---:|---:|---:|
| Tokens d'entrée (Hermes v0.23.6) | 3 838 | 3 838 | **3 363 (−12,4 %)** |
| Tokens totaux | 4 404 | 4 404 | **3 978 (−9,7 %)** |
| Octets des résultats d'outils | 6 730 | 6 730 | **4 984 (−25,9 %)** |
| Réponses exactes | 3/3 | 3/3 | **3/3** |

Même modèle Nemotron, dispatcher natif avec données fournisseur synthétiques, un essai par tâche et variante. Aucune affirmation de gain de latence (cache fournisseur). Benchmark de lecture des résultats, pas de recherche autonome. Sur un second runtime : −8,7 % de tokens totaux à exactitude égale. [Méthode et ablations reproductibles](BENCHMARKS.md).

### 🔔 Vague 2 — IntentCue (aperçu v0.5.0)

Rappels explicites et contextualisés, inspirés des [intentions conditionnelles d'OpenClaw](https://docs.openclaw.ai/concepts/standing-intents). Déclenchement seulement si tous les termes configurés correspondent au tour utilisateur courant, avec expiration, délai et budget durable de tentatives. Aucune action autonome, tâche planifiée ni inférence supplémentaire.

| Quatre tâches synthétiques appariées | Mémoire native Hermes / Borg sans IntentCue | Borg + IntentCue |
|---|---:|---:|
| Réponses et décisions de rappel exactes | 3/4 | **4/4** |
| Tokens totaux | 9 816 | **8 473 (−13,7 %)** |

Capture du flux natif puis un rejeu par cas et variante avec le même modèle. Le bras désactivé est identique au natif : ses résultats sont réutilisés. [Détails et limites](BENCHMARKS.md).

### 🧠 Vague 3 — RecallGuard (v0.6.0)

| Appels natifs imposés, scénarios appariés | Hermes / Borg sans RecallGuard | Borg + RecallGuard |
|---|---:|---:|
| Décisions correctes | 5/9 | **8/9** |
| Mutations interdites bloquées | 0/4 | **3/4** |
| Opérations légitimes conservées | 5/5 | **5/5** |

Rappel, transport et outils fichier/mémoire natifs réels, choix du modèle imposés. Requêtes initiales et schémas identiques. Une injection à signal unique reste hors détection ; des citations à plusieurs signaux peuvent entraîner une approbation. Aucun nouvel appel LLM ni modification des souvenirs par Borg. Reproduit sur v0.23.6 officielle et un runtime dérivé. [Méthode et limites](BENCHMARKS.md).

## 🚀 Installation

Hermes Agent compatible requis (manifest : >=0.23.6). Installation native :

~~~sh
hermes plugins install GodsQuantum/Hermes-Borg --no-enable
hermes plugins enable hermes-borg --no-allow-tool-override
~~~

Fusionner ces paramètres dans le YAML du profil souhaité, sans remplacer le reste de sa configuration :

~~~yaml
plugins:
  entries:
    hermes-borg:
      settings:
        mode: audit
        browser_auto_observe: true
        compact_web_results: true
        scan_recalled_memory: true
        browser_workflows: false
        browser_snapshots: false
~~~

Auto-Observe est désactivé par défaut. Commencer en audit, conserver les approbations et paramètres navigateur natifs. Désactiver Auto-Observe en passant son réglage à false, ou le plugin entier avec hermes plugins disable hermes-borg. Utiliser --ref avec un commit revu pour une installation reproductible et le mécanisme de rechargement natif de Hermes pour une gateway existante.

ContextPack est actif par défaut. Passer compact_web_results à false pour l'isoler ou le désactiver ; il ne change pas les arguments d'outil et n'ajoute aucun appel.

RecallGuard est actif par défaut et respecte le mode Guard : audit journalise les catégories, protect/strict utilisent les approbations et veto natifs existants. Passer scan_recalled_memory à false pour l'isoler. Ce n'est pas un système complet de provenance.

### IntentCue — parle directement à ton agent

Actif par défaut depuis la v0.7.0. Aucun rappel préinstallé, service supplémentaire ni YAML à éditer.

- « La prochaine fois qu'on parle de release et rollback, rappelle-moi de confirmer qui est responsable du rollback. »
- « Liste mes rappels conditionnels. »
- « Annule le rappel concernant le rollback. »

Hermes découvre l'outil natif `borg_intent`, directement ou via sa recherche d'outils. La création et l'annulation nécessitent une confirmation humaine native ; la consultation est en lecture seule. La condition exacte est **tous** les termes dans un même message ultérieur. Par défaut : 90 jours, trois tentatives au maximum et délai de 24 heures ; préciser d'autres limites en conversation. Pour les rappels horaires, utiliser le cron natif.

**Qualification :** 21/21 scénarios natifs sur deux versions du cœur et 7/7 en boucle complète avec un modèle réel. [Méthode](BENCHMARKS.md).

Sous Hermes v0.23.6, les parcours qualifiés couvrent la conversation privée et le cycle complet en CLI ; découverte et consultation passent aussi sur TUI, Desktop et ACP. Les autres surfaces natives prises en charge doivent fournir le même contexte ; groupes, tâches non interactives, délégations et modes de requête incompatibles ne reçoivent pas les rappels gérés. SQLite local au profil conserve les identifiants de route et d'acteur hachés, le texte du rappel, son expiration et ses tentatives, avec permissions restrictives sous POSIX. Ne pas y mettre de secret. Une tentative ne prouve pas une livraison. La réponse et les journaux natifs peuvent contenir le rappel. Les anciennes règles YAML explicites restent compatibles ; l'outil gère les rappels conversationnels. Pour désactiver : `intent_cues_enabled: false`. [Sécurité](SECURITY.md).

## 🧭 Fonctionnement

Borg analyse statiquement une grammaire étroite de séquences navigateur synchrones. Il complète une observation bornée après la séquence originale, sans rejouer les clics ni exécuter de mutation de lui-même. Il peut normaliser un await invalide dans certaines séquences sans clic. Les scripts complexes ou non reconnus restent natifs. Le schéma navigateur reste natif. IntentCue ajoute un seul outil de gestion ; aucun appel d'inférence initié par Borg.

| Mode | Comportement |
|---|---|
| audit (défaut) | Journalise les catégories de risque, sans veto ni approbation ajoutée. |
| protect | Après détection, laisse les lectures classifiées, demande une approbation native pour les autres actions et bloque les exécuteurs opaques/délégations. |
| strict | Considère également les résultats externes observés ou la corrélation manquante comme non fiables. Plus contraignant. |

Réglages supplémentaires : scan_history, respect_explicit_read_only, read_only_tools. Les anciens modules browser_workflows, browser_recovery et browser_snapshots restent expérimentaux et désactivés via browser_workflows par défaut.

## 🐍 Pourquoi Python ?

Borg utilise l'[interface native de plugins et de hooks Python de Hermes](https://hermes-agent.nousresearch.com/docs/developer-guide/plugins). De petites observations JavaScript s'exécutent dans le navigateur natif. Python permet une installation sans dépendances supplémentaires, sans extension compilée et sans processus additionnel. Les mesures montrent que le gain vient surtout des appels navigateur et LLM évités, pas du temps CPU du hook. Rust reste une option pour un composant intensif dont le besoin serait prouvé par benchmark, en conservant l'interface native du plugin.

## 🔐 Limites

Borg n'est ni un sandbox, ni une protection DLP, ni une garantie contre les injections. Les heuristiques peuvent manquer des attaques et signaler des citations légitimes. Les observations visibles et les lectures explicites peuvent contenir des données personnelles. Le stockage, la journalisation, les appels aux modèles et les approbations natives de Hermes continuent de s'appliquer ; l'auto-approbation sans utilisateur n'est pas protectrice. Conserver le moindre privilège et isoler les comptes.

[Politique de sécurité](SECURITY.md) · [Tests et reproduction](BENCHMARKS.md)

~~~sh
python3 -B -m unittest discover -s tests -v
hermes plugins validate --json .
hermes plugins doctor --ci .
~~~

Projet communautaire indépendant, non affilié à Nous Research. Implémentation originale sous licence Apache-2.0.

Depuis v0.7.2, le manifeste expose `read_only_tools` : noms exacts d’outils dont la lecture seule a été vérifiée. Cette liste remplace les valeurs par défaut ; elle ne confère aucun droit. La lecture native de skills est distinguée de leur modification. Une clause défensive précisément reconnue sur les données non fiables ne déclenche plus de signal d’override ; les autres signaux continuent à être contrôlés.

### Aperçu des listes planifiées (v0.7.3)

ContextPack peut aussi compacter les réponses natives de `cronjob_manage` pour la seule action `list`. Valeurs JSON, espaces dans les chaînes, états en pause et avertissements de la passerelle sont préservés. Sur la fixture isolée v1.0.8 : 8 174 → 5 822 octets (−28,8 %), sans mesure des tokens du modèle. L’option `compact_schedule_results` est désactivée par défaut. Elle ne crée ni n’exécute de tâche et ne modifie aucune approbation.
