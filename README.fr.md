<div align="center">

<img src="assets/logo.svg" width="100" alt="Logo géométrique Hermes-Borg">

# Hermes-Borg

**Gardez Hermes natif. Assimilez ce qui fonctionne.**

Plugin modulaire pour [Hermes Agent](https://github.com/NousResearch/hermes-agent), par **GodsQuantum**.

[English](README.md) · Français · [简体中文](README.zh-CN.md)

</div>

## Pourquoi Borg ?

Hermes possède déjà un navigateur, des outils, une mémoire et des approbations natives. Borg apporte de petites améliorations mesurées issues de l'écosystème des agents, sans créer un autre agent ni dupliquer les services natifs. Une amélioration devenue redondante avec Hermes a vocation à disparaître.

- ⚡ **Moins d'allers-retours navigateur** : Auto-Observe complète les résultats de séquences natives reconnues, sans appel LLM supplémentaire.
- 🛡️ **Défense en profondeur** : détection de signaux d'injection dans les résultats d'outils, approbation native ou blocage d'exécuteurs opaques en option.
- 🔒 **Minimisation des observations** : métadonnées limitées, exclusion des champs cachés et suspension sur des routes et formulaires sensibles courants.
- 🧩 **Aucune dépendance, permission, télémétrie ou service résident supplémentaire.**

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

## 🔐 Limites

Borg n'est ni un sandbox, ni une protection DLP, ni une garantie contre les injections. Les heuristiques peuvent manquer des attaques et signaler des citations légitimes. Les observations visibles et les lectures explicites peuvent contenir des données personnelles. Le stockage, la journalisation, les appels aux modèles et les approbations natives de Hermes continuent de s'appliquer ; l'auto-approbation sans utilisateur n'est pas protectrice. Conserver le moindre privilège et isoler les comptes.

[Politique de sécurité](SECURITY.md) · [Tests et reproduction](BENCHMARKS.md)

~~~sh
python3 -B -m unittest discover -s tests -v
hermes plugins validate --json .
hermes plugins doctor --ci .
~~~

Projet communautaire indépendant, non affilié à Nous Research. Implémentation originale sous licence Apache-2.0.
