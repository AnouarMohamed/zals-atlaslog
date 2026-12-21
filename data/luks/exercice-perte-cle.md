# ZA-10 · Reprise LUKS2 — exercice à réaliser

Relecteur prévu Louki. Date, opérateur, témoin, début et fin d’indisponibilité à renseigner.

1. Après P3, vérifier la restauration restic, le coffre, l’en-tête hors VM et la clé de secours. Préparer une copie isolée de la VM arrêtée, sans carte réseau ni accès au disque original. Ne pas connecter deux volumes de même UUID. Confirmer la console et le déverrouillage au démarrage.
2. Sur cette copie, identifier le volume avec lsblk -f et cryptsetup status pgdata. Relever les slots et la version avec cryptsetup luksDump. Vérifier séparément chaque phrase par cryptsetup open --test-passphrase --key-slot NUMERO DEVICE avec les valeurs identifiées. Interrompre si un doute subsiste sur les slots ou le disque.
3. Relever le nombre de clients et leur empreinte avec la requête de data/backup/restore-test.sh. Suivre [C6](../../docs/02-Playbook/C-Challenges.md) sur la copie uniquement. Remplacer les exemples de périphérique et de slot par les valeurs vérifiées. Capturer les slots avant et après retrait du principal (P3-C2-01).
4. Chronométrer le redémarrage. Documenter le refus de la phrase retirée et l’ouverture par secours sans filmer la saisie (P3-C2-02). Ajouter une nouvelle phrase, la vérifier indépendamment, contrôler les deux slots, PostgreSQL et les mêmes données (P3-C2-03). Sauvegarder le nouvel en-tête de la copie séparément. Maintenir la copie isolée.
5. Consigner les horaires, la durée, les résultats, les problèmes et les améliorations. Ne déposer aucune clé, phrase, copie de disque ou sauvegarde d’en-tête dans Git. Aucun résultat acquis à ce stade.
