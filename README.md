# AtlasLog — ZALS (GRP04)

**Sécurisation de bout en bout d'une infrastructure hybride : réseau, systèmes, données, identité, supervision et cloud.**

![Groupe](https://img.shields.io/badge/groupe-GRP04-1f3a5f) ![Année](https://img.shields.io/badge/année-2026--2027-1f3a5f) ![Preuves](https://img.shields.io/badge/captures-219-2e7d32) ![Secrets](https://img.shields.io/badge/secrets%20dans%20Git-aucun-2e7d32)

AtlasLog est une entreprise fictive de logistique. Le groupe ZALS a conçu, déployé, durci et documenté son infrastructure : neuf machines virtuelles réparties sur trois ordinateurs, reliées par des tunnels chiffrés, et un socle AWS. Chaque résultat annoncé renvoie à une capture, à un rapport d'outil ou à un fichier de ce dépôt.

| | |
|---|---|
| **Cadre** | Projet intégrateur, module *Sécurité des infrastructures et du cloud* |
| **Formation** | Dernière année du cycle ingénieur, Sécurité et gestion des risques, Université Mundiapolis |
| **Encadrement** | Pr. Saad Khoudali |
| **Rapport final** | [Rapport du projet intégrateur (PDF, 164 pages)](docs/04-Rapport-projet-integrateur/Rapport-Projet-Integrateur_AtlasLog_GRP04-ZALS.pdf) |
| **Cahier des charges** | [docs/cahier_de_charges_projet_integrateur.pdf](docs/cahier_de_charges_projet_integrateur.pdf) |

**Sommaire** : [Architecture](#architecture) · [Résultats](#résultats) · [Contenu du dépôt](#contenu-du-dépôt) · [Documentation](#documentation) · [Preuves](#preuves) · [Limites connues](#limites-connues) · [Équipe](#équipe) · [Contribuer](#contribuer)

## Architecture

L'architecture suit trois principes : une **segmentation en zones** de confiance, un **refus par défaut** des flux non prévus et une **défense en profondeur** (pare-feu central, puis pare-feu local sur les machines). OPNsense est le centre du réseau : chaque machine distante est un pair WireGuard rattaché à sa zone, et tout échange entre deux zones passe par lui.

### Vue logique : zones et flux

```mermaid
flowchart LR
    subgraph EXT["EXT · 10.100.0.160/27"]
        CLI["atl-cli · .162<br/>client de test"]
    end

    subgraph MGMT["MGMT · 10.100.0.0/27"]
        ADM["atl-admin · .4<br/>administration"]
        SIEM["atl-siem · .3<br/>Wazuh"]
    end

    FW{{"atl-vpn<br/>OPNsense<br/>pare-feu, NAT<br/>VPN, Suricata"}}

    subgraph PROD["PROD · 10.100.0.32/27"]
        DC["atl-dc · .34<br/>Active Directory"]
    end

    subgraph DMZ["DMZ · 10.100.0.64/27"]
        WEB["atl-web · .66<br/>nginx et Flask"]
        DB[("atl-db · .67<br/>PostgreSQL, LUKS2")]
    end

    subgraph OFF["PKI hors ligne"]
        RCA["atl-rca<br/>AC racine"] -->|signe| ICA["atl-ica<br/>AC émettrice"]
    end

    subgraph AWS["AWS · eu-west-3"]
        S3[("Buckets S3<br/>privés, chiffrés")]
        TRAIL["CloudTrail<br/>et alerte SNS"]
    end

    CLI -->|"443, 80"| FW
    ADM -->|"SSH, RDP"| FW
    FW -->|"8443, 8080"| WEB
    FW -->|"RDP, AD"| DC
    FW -->|"agents 1514"| SIEM
    WEB -->|"5432 TLS"| DB
    DB -->|"Restic"| S3
    S3 -.->|"événements"| TRAIL
    ICA -.->|"certificats"| WEB

    classDef hub fill:#1f3a5f,stroke:#1f3a5f,color:#ffffff
    classDef vm fill:#e8eef7,stroke:#1f3a5f,color:#111111
    classDef cloud fill:#fff3e0,stroke:#e08a00,color:#111111
    classDef off fill:#eeeeee,stroke:#777777,color:#111111
    class FW hub
    class CLI,WEB,DB,DC,ADM,SIEM vm
    class S3,TRAIL cloud
    class RCA,ICA off
```

Le flux du serveur web vers la base passe lui aussi par OPNsense, bien que les deux machines soient dans la même zone. Les traits pointillés ne sont pas des flux réseau directs : les certificats sont transférés à la main depuis la PKI hors ligne et les événements AWS sont journalisés par CloudTrail.

### Vue physique : trois ordinateurs, un seul réseau

```mermaid
flowchart LR
    subgraph L["PC de Louki · VMware"]
        direction TB
        VPN{{"atl-vpn"}}
        SI["atl-siem"]
        AD["atl-admin"]
        VPN --- SI
        VPN --- AD
    end
    subgraph A["PC d'Anouar · KVM/QEMU"]
        direction TB
        W["atl-web"]
        D["atl-db"]
        C["atl-cli"]
        R["atl-rca · atl-ica<br/>hors ligne"]
    end
    subgraph S["PC de Soufiane · VMware"]
        DC2["atl-dc"]
    end

    W ===|"WG_DMZ · 51822"| VPN
    D ===|"WG_DMZ · 51822"| VPN
    C ===|"WG_EXT · 51823"| VPN
    DC2 ===|"WG_PROD · 51821"| VPN

    classDef hub fill:#1f3a5f,stroke:#1f3a5f,color:#ffffff
    classDef vm fill:#e8eef7,stroke:#1f3a5f,color:#111111
    classDef off fill:#eeeeee,stroke:#777777,color:#111111
    class VPN hub
    class SI,AD,W,D,C,DC2 vm
    class R off
```

Les trois postes ne partagent ni réseau local ni adresse publique stable. WireGuard chiffre les tunnels entre zones et [Tailscale](docs/tailscale-overlay.md) leur sert de transport.

### Machines

| Machine | Rôle | Système | Zone | Adresse |
|---|---|---|---|---|
| `atl-vpn-GRP04` | Pare-feu, passerelle WireGuard, NAT, Suricata | OPNsense 26.7 | Toutes | `.2` `.33` `.65` `.161` |
| `atl-siem-GRP04` | Supervision Wazuh | Ubuntu 24.04 | MGMT | `10.100.0.3` |
| `atl-admin-GRP04` | Poste d'administration | Debian 13 | MGMT | `10.100.0.4` |
| `atl-dc-GRP04` | Active Directory, DNS, NTP | Windows Server 2025 | PROD | `10.100.0.34` |
| `atl-web-GRP04` | nginx et application Flask | Ubuntu 24.04 | DMZ | `10.100.0.66` |
| `atl-db-GRP04` | PostgreSQL 16 sur volume LUKS2 | Ubuntu 24.04 | DMZ | `10.100.0.67` |
| `atl-cli-GRP04` | Client de test et d'attaque | Ubuntu 24.04 | EXT | `10.100.0.162` |
| `atl-rca-GRP04` | Autorité de certification racine | Ubuntu 24.04 | Hors ligne | aucune |
| `atl-ica-GRP04` | Autorité de certification émettrice | Ubuntu 24.04 | Hors ligne | aucune |

La zone APP (`10.100.0.128/27`) est réservée au bonus K3s, non déployé. Le plan complet et la matrice des flux sont dans le [dossier d'architecture](docs/01-Architecture/Dossier-architecture.md) ; les [valeurs de référence](docs/01-Architecture/Valeurs-de-reference.md) fixent les noms, adresses et ports.

## Résultats

| Domaine | Ce qui est en place | Où le vérifier |
|---|---|---|
| **Réseau** | Cinq zones, refus par défaut, quatre tunnels actifs, publication HTTPS par NAT, Suricata en détection | [evidence/P1](evidence/P1) |
| **PKI** | Racine et émettrice hors ligne, certificats de service, révocation testée | [pki/](pki/README.md) |
| **Systèmes** | Sept machines Linux durcies, toutes à 75 ou plus sur Lynis | [systems/](systems) |
| **Données** | LUKS2, PostgreSQL en TLS 1.3, mots de passe bcrypt, sauvegarde 3-2-1 avec restauration vérifiée | [evidence/P3](evidence/P3), [data/backup](data/backup) |
| **Identité** | Domaine Windows durci par GPO, comptes d'administration séparés, NTLMv1 refusé | [evidence/P5](evidence/P5), [identity/pingcastle](identity/pingcastle) |
| **Supervision** | Wazuh en HTTPS, deux agents actifs, événements classés selon MITRE ATT&CK | [evidence/P1](evidence/P1) |
| **Cloud** | MFA, buckets privés et chiffrés, VPC cloisonné, alerte CloudTrail testée de bout en bout | [cloud/](cloud/README.md) |
| **Virtualisation** | Politique de snapshots appliquée et vérifiée sur le contrôleur de domaine | [virtualization/](virtualization/politique-snapshots.md) |

### Durcissement mesuré avant et après

| Lynis (plus haut = mieux) | `admin` | `siem` | `cli` | `web` | `db` | `ica` | `rca` |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Avant | 65 | 64 | 59 | 59 | 59 | 65 | 59 |
| **Après** | **81** | **78** | **82** | **76** | **76** | **75** | **76** |

| PingCastle (plus bas = mieux) | Avant | Après |
|---|:-:|:-:|
| Risque du domaine Active Directory | 45 | **35** |

## Contenu du dépôt

```text
zals-atlaslog/
├── docs/             Architecture, playbook, journal de bord, décisions, rapport final
├── evidence/         Captures et relevés, classés par partie (P0 à P6), avec un index
├── inventory/        Postes, machines virtuelles, clés publiques WireGuard
├── pki/              Configurations OpenSSL, certificats publics, listes de révocation
├── systems/          Configurations de durcissement et rapports Lynis avant/après
├── data/             Sauvegarde Restic : script, service et minuterie systemd
├── identity/         Rapports PingCastle avant/après
├── virtualization/   Politique et registre des snapshots
├── cloud/            Politiques IAM et S3, réseau VPC, alerte CloudTrail, scripts d'audit
├── tools/            Contrôle du nommage et de l'indexation des preuves
└── vars/             Identifiant du groupe et nom de domaine
```

## Documentation

| Pour… | Lire |
|---|---|
| Lire le projet de bout en bout | [Rapport final](docs/04-Rapport-projet-integrateur/Rapport-Projet-Integrateur_AtlasLog_GRP04-ZALS.pdf) |
| Avoir une vue d'ensemble | [Index du projet](docs/00-INDEX.md) |
| Comprendre les choix techniques | [Dossier d'architecture](docs/01-Architecture/Dossier-architecture.md) · [Décisions](docs/decisions) |
| Reproduire une étape | Playbook : [P0 Préparation](docs/02-Playbook/P0-Preparation.md) · [P1 Réseau](docs/02-Playbook/P1-Reseau-socle.md) · [P2 Systèmes](docs/02-Playbook/P2-Systemes-socle.md) · [P3 Données](docs/02-Playbook/P3-Donnees-socle.md) · [P4 Virtualisation](docs/02-Playbook/P4-Virtualisation-socle.md) · [P5 Identité](docs/02-Playbook/P5-Identite-socle.md) · [P6 Cloud](docs/02-Playbook/P6-Cloud-socle.md) |
| Aller plus loin | [Challenges](docs/02-Playbook/C-Challenges.md) · [Bonus](docs/02-Playbook/B-Bonus.md) |
| Suivre le déroulement du projet | [Journal de bord](docs/journal-de-bord.md) · [Tâches par membre](docs/03-Equipe-et-depot/Taches-par-membre.md) |
| Voir les écarts au cahier des charges | [Registre des écarts](docs/99-Annexes/Registre-ecarts.md) |

## Preuves

Le dossier [evidence/](evidence) contient 219 captures, complétées par des relevés texte et JSON. L'[index des preuves](evidence/INDEX.md) relie chaque exigence à son fichier, à son auteur et à son statut.

Le nom d'un fichier suffit à le situer :

```text
P5-S4-01_atl-dc-GRP04_20261227_soufiane.png
   │            │          │        └── auteur
   │            │          └─────────── date
   │            └────────────────────── machine
   └─────────────────────────────────── exigence du cahier des charges
```

## Limites connues

Ces points sont assumés et documentés ; ils ne sont pas présentés comme réalisés.

- Le pare-feu, le SIEM et le poste d'administration reposent sur un seul ordinateur : c'est un point de défaillance unique.
- La matrice des flux n'est vérifiée que pour une partie des règles.
- L'arrivée des journaux OPNsense et Suricata dans Wazuh n'est pas démontrée.
- Le compte d'administration AWS conserve `AdministratorAccess`, plus large que le moindre privilège.
- AppArmor, LAPS, BloodHound, Prowler, Volatility et K3s ne sont pas livrés sur la branche `main`.

## Équipe

| Membre | Responsabilité |
|---|---|
| **Anouar Mohamed** | Responsable du groupe, PKI, durcissement des systèmes, cloud AWS |
| **Abdel-hamid Mahamat Louki** | Réseau, OPNsense, WireGuard, Tailscale, supervision Wazuh |
| **Soufiane Majd** | Active Directory, GPO, PingCastle, politique de snapshots |
| **Zakaria Bouzouba** | Données, serveur web, PostgreSQL, sauvegardes, revue croisée |

## Contribuer

1. Créer une branche par tâche, puis ouvrir une Pull Request relue par un autre membre.
2. Nommer les captures selon les [conventions](docs/02-Playbook/Conventions-captures-commits.md) et les ajouter à l'[index](evidence/INDEX.md).
3. Lancer `bash tools/check_evidence.sh` avant de pousser.
4. Consigner les décisions et les incidents dans le [journal de bord](docs/journal-de-bord.md).

> [!IMPORTANT]
> Aucun mot de passe, clé privée, coffre KeePassXC ou export sensible n'entre dans Git. Les fichiers partagés utilisent la notation `<VAULT:chemin>`. Les règles complètes sont dans [Dépôt GitHub](docs/03-Equipe-et-depot/Depot-GitHub.md).
