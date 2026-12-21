# ZA-07 · nginx sur atl-web

Après validation de P3, appliquer [C3](../../docs/02-Playbook/C-Challenges.md) depuis la console. Sauvegarder le profil précédent s’il existe. Vérifier la présence des abstractions et la syntaxe avec `apparmor_parser -Q -T systems/apparmor/usr.sbin.nginx` avant installation dans /etc/apparmor.d/. Passer par le mode complain, tester la connexion, les clients, la déconnexion et le rechargement TLS. Examiner les événements avec aa-logprof avant de passer en enforce. Ne pas accorder de lecture du code ou des identifiants. Les règles audit deny s’appliquent aussi en complain.

Une fois en enforce, relever aa-status et la réponse HTTPS normale (P2-C1-01). Pour le test C3, limiter le serveur temporaire à la boucle locale et au seul fichier factice avec cette configuration.

~~~nginx
server {
    listen 127.0.0.1:8099;
    location = /secret-test.txt { alias /opt/atlasapp/secret-test.txt; }
    location / { return 404; }
}
~~~

Utiliser un fichier factice inédit, lisible par www-data au niveau Unix. Vérifier nginx -t, recharger puis demander /secret-test.txt. Exiger à la fois HTTP 403 et une ligne DENIED du noyau indiquant le profil nginx et ce fichier (P2-C1-02). Même en cas d’échec, retirer les deux fichiers temporaires puis vérifier nginx -t et recharger. Rejouer le parcours HTTPS et faire relire par Louki.
