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
- 🧩 **Restez léger.** Aucun appel LLM supplémentaire initié par Borg, aucune dépendance, permission, télémétrie, service résident ou nouveau moteur navigateur.

Auto-Observe est activable dans la v0.3.0, et la protection est configurable. Voir l'installation ci-dessous.

## 🌍 Quelles fonctionnalités ont été assimilées ?

Les projets sont crédités pour leurs idées. Il s'agit d'**adaptations originales aux mécanismes natifs de Hermes**, et non de copies de moteurs ou de code source.

| Inspiration | Leur point fort | Assimilation dans Hermes-Borg v0.3.0 |
|---|---|---|
| [Nod par n8n Labs](https://github.com/n8n-io/nod) | [Contenus externes considérés comme des données, contrôle des actions selon l'autorisation de l'utilisateur](https://nod.n8n.io/docs/trust/approvals/) | Détection légère de signaux d'injection, y compris dans les résultats JSON, approbations natives et veto des exécuteurs/délégations en modes protect/strict. Borg ne reproduit **pas** le vérificateur sémantique de Nod utilisant un modèle séparé. |
| [Vercel agent-browser](https://github.com/vercel-labs/agent-browser) | Observations compactes et références aux éléments interactifs | Auto-Observe : texte visible borné, libellés, sélecteurs et liens utiles, au lieu de multiplier les lectures de la page. Les références stables propres aux snapshots ne sont pas implémentées. |
| [Microsoft Playwright MCP](https://github.com/microsoft/playwright-mcp) | [Restitution d'un état utile après une interaction](https://github.com/microsoft/playwright.dev/blob/main/mcp/snapshots.mdx) | Complément automatique d'observation après certaines navigations et certains clics natifs, récupération des résultats autrement perdus. Aucun rejeu automatique, appel d'inférence ou backend Playwright ajouté. |

### 🔬 Pistes étudiées, pas encore assimilées

La récupération après une action incertaine et les deltas de snapshots inspirés de Nod ont fait l'objet de prototypes. Les gains agentiques étaient irréguliers : les anciens modules correspondants restent expérimentaux et désactivés par défaut. Autres sources à explorer : les actions groupées de [Public Browser](https://github.com/Silbercue/public-browser), la mémoire et les workflows d'[OpenClaw](https://github.com/openclaw/openclaw), les permissions et l'isolation d'[IronClaw](https://github.com/nearai/ironclaw). La proactivité façon Instinct et la réutilisation de workflows réussis restent des axes de recherche, pas des fonctionnalités livrées en v0.3.0.

## ♻️ La règle d'assimilation

Borg poursuivra cette mission au fil des évolutions des agents IA :

**Repérer → Adapter nativement → Comparer à Hermes seul → Garder les gains prouvés → Retirer les modules devenus redondants.**

Chaque contribution doit citer son inspiration, expliquer clairement le bénéfice, comparer des tâches équivalentes avec le même modèle et vérifier les régressions, les permissions et la confidentialité. Une amélioration sans bénéfice démontré reste expérimentale ou est abandonnée. Lorsque Hermes intègre une fonctionnalité équivalente, la version native prend le relais et le module Borg redondant est supprimé.

Une fonctionnalité utile chez un autre agent ? [Proposez-la dans les issues](https://github.com/GodsQuantum/Hermes-Borg/issues), avec le projet, la fonctionnalité et un exemple concret. C'est précisément la raison d'être de ce dépôt.

## 📊 Résultats mesurés

<img src="assets/benchmark.svg" alt="Comparaison : 46 527 contre 21 435 tokens, 20 contre 9 appels navigateur, 90,536 contre 64,134 secondes">

| Trois tâches, modèle identique | Hermes natif | Hermes + Borg |
|---|---:|---:|
| Tâches réussies | 2/3 | **3/3** |
| Tokens totaux | 46 527 | **21 435 (−53,9 %)** |
| Appels navigateur | 20 | **9 (−55 %)** |
| Appels LLM | 22 | **11 (−50 %)** |
| Temps total | 90,536 s | **64,134 s (−29,2 %)** |

Trois scénarios synthétiques, modèle Nemotron 3.5 Super identique, prompts, schéma d'outils et budget identiques, Chromium réel et vérification des actions côté serveur. Un essai par scénario et par variante. La référence contient une tâche inachevée. **Ce ne sont pas des gains universels ni une certification de sécurité.** [Méthode et détails](BENCHMARKS.md).

## 🚀 Installation

Hermes Agent compatible requis (manifest : >=0.23.5, <1.0). Installation native :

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
        browser_workflows: false
        browser_snapshots: false
~~~

Auto-Observe est désactivé par défaut. Commencer en audit, conserver les approbations et paramètres navigateur natifs. Désactiver Auto-Observe en passant son réglage à false, ou le plugin entier avec hermes plugins disable hermes-borg. Utiliser --ref avec un commit revu pour une installation reproductible et le mécanisme de rechargement natif de Hermes pour une gateway existante.

## 🧭 Fonctionnement

Borg analyse statiquement une grammaire étroite de séquences navigateur synchrones. Il complète une observation bornée après la séquence originale, sans rejouer les clics ni exécuter de mutation de lui-même. Il peut normaliser un await invalide dans certaines séquences sans clic. Les scripts complexes ou non reconnus restent natifs. Aucune modification du schéma des outils, aucun appel d'inférence initié par Borg.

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
