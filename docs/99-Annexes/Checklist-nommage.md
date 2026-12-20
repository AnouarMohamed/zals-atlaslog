---
titre: Checklist de nommage (annexe exigée par le CdC §10)
tags: [zals, nommage, annexe]
---

# Checklist de nommage

> [!important] Règle d'originalité (CdC §6.1)
> Toute réalisation sans l'identifiant `GRP04` n'est **pas notée**. Cette checklist est remplie au jalon J7 et annexée au rapport d'audit. Chaque ligne renvoie à une capture.

| Élément | Nom retenu | Règle CdC | Preuve (capture) | ✔ |
|---|---|---|---|---|
| VM OPNsense | `atl-vpn-GRP04` | préfixe rôle + identifiant | `evidence/P0/P0-03-01_*` (inventaire VMware) | ☐ |
| VM SIEM | `atl-siem-GRP04` | idem | idem | ☐ |
| VM administration | `atl-admin-GRP04` | idem | idem | ☐ |
| VM DC | `atl-dc-GRP04` | idem | idem | ☐ |
| VM web | `atl-web-GRP04` | idem | idem | ☐ |
| VM base | `atl-db-GRP04` | idem | idem | ☐ |
| VM client de test | `atl-cli-GRP04` | idem | idem | ☐ |
| VM AC racine | `atl-rca-GRP04` | idem | idem | ☐ |
| VM AC émettrice | `atl-ica-GRP04` | idem | idem | ☐ |
| VM K3s (bonus) | `atl-k3s-GRP04` | idem | idem | ☐ |
| Hostnames | identiques aux noms de VM | visibles dans tout terminal | `hostnamectl` sur chaque VM (`P0-05-*`) | ☐ |
| Domaine AD | `grp04.atlaslog.local` | contient l'identifiant | `P5-S1-*` | ☐ |
| AC racine | `CN=AtlasLog Root CA GRP04` | identifiant dans l'AC | `P1-S1-*` | ☐ |
| AC émettrice | `CN=AtlasLog Issuing CA GRP04` | idem | `P1-S1-*` | ☐ |
| Certificat web | `CN=atl-web-GRP04.grp04.atlaslog.local, O=Université Mundiapolis, OU=3ALI-SEC-2627` | DN imposé | `P1-S1-*`, `P1-S2-*` | ☐ |
| Certificat VPN (GUI OPNsense) | `CN=atl-vpn-GRP04.grp04.atlaslog.local`, même O et OU | DN imposé | `P1-S1-*` | ☐ |
| Comptes Linux | `prenom.nom` ×4, groupe `zals-admins` | pas de compte générique | `getent passwd` (`P2-S4-*`) | ☐ |
| Comptes AD quotidiens | `prenom.nom` ×4 | idem | `P5-S2-*` | ☐ |
| Comptes AD admin | `adm.prenom.nom` | tiering | `P5-S2-*` | ☐ |
| Comptes de service | `svc-web`, `svc-backup`, `svc-sql` | préfixe `svc-` | `P3-*`, `P5-C1-*` | ☐ |
| Bucket documents | `atlaslog-docs-grp04` | contient l'identifiant | `P6-S1-*` | ☐ |
| Bucket sauvegardes | `atlaslog-backup-grp04` | idem | `P3-S3-*` | ☐ |
| Bucket CloudTrail | `atlaslog-trail-grp04` | idem | `P6-S3-*` | ☐ |
| VPC et sous-réseaux | `vpc-atlaslog-grp04`, `snet-*-grp04` | idem | `P6-S2-*` | ☐ |
| Rôles IAM | `role-*-grp04` | idem | `P5-C3-*` | ☐ |
| Archive de dépôt | `atlas-groupe-04` | CdC §10 | dépôt final | ☐ |
