# AME Energy Monitor

## Démarrage rapide

Dans le **terminal de VS Code**, exécute ces trois commandes.

```bash
cd ~/Bureau/AME
source .venv/bin/activate
streamlit run app.py --theme.base light
```

Laisse le terminal ouvert et affiche le [tableau de bord](http://localhost:8501).

Dans **VS Code**, ouvre le dossier `AME`, appuie sur **Ctrl + Maj + P**, puis sélectionne la commande suivante et valide avec **Entrée**.

```text
Wokwi: Start Simulator
```

## Présentation

Démonstration IoT pour l’Agence de maîtrise de l’énergie en Guinée. **Toutes les puissances électriques sont simulées.** Le transport MQTT est réel. Aucun composant physique, port USB, abonnement ou serveur à installer.

Le potentiomètre représente la puissance d’un bâtiment fictif. L’ESP32 virtuel lit sa position, commande la LED et publie un nombre entier en watts toutes les deux secondes. Le broker public relaie ce nombre à Python. Streamlit actualise l’écran chaque seconde.

## 1. Ouvrir le tableau de bord sur Ubuntu

Il faut Internet, un navigateur et Python 3.11 ou plus récent avec le module venv. Prévoir environ 20 minutes selon le débit et la file de compilation Wokwi. Commencer par les téléchargements et préparer le circuit en parallèle.

Dans un terminal ouvert dans le dossier du projet, exécuter à la première installation uniquement

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Si Ubuntu signale que venv manque, installer le paquet avec `sudo apt install python3-venv`, puis recommencer. Sur ce poste, le dossier est `/home/fawzane/Bureau/AME`.

Pour chaque démonstration, lancer

```bash
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1 --theme.base light
```

Laisser le terminal ouvert et aller sur [localhost, port 8501](http://127.0.0.1:8501). Si Streamlit propose de fournir un e-mail, appuyer sur Entrée pour passer. Tant que le circuit ne publie rien, les indicateurs restent vides. Pour quitter, utiliser Ctrl+C dans le terminal.

## 2. Lancer le circuit dans VS Code

1. Dans VS Code, choisir **Fichier → Ouvrir le dossier** et sélectionner `/home/fawzane/Bureau/AME`. Le dossier doit contenir `wokwi.toml` et `diagram.json`.
2. Appuyer sur **Ctrl+Maj+P**, taper **Wokwi: Start Simulator** et appuyer sur Entrée. Choisir la commande simple, sans débogueur. Si le circuit est en pause, cliquer sur ▶.
3. Attendre « MQTT connecté » puis les valeurs dans le terminal Wokwi. Afficher [le tableau de bord](http://127.0.0.1:8501) à côté. Tourner le bouton virtuel à fond vers la droite pour voir 3 000 W et la LED allumée.
4. Pour arrêter, ouvrir à nouveau la palette et choisir **Wokwi: Stop Simulation**.

Le programme est déjà compilé. Wokwi utilise la passerelle réseau intégrée à l’extension. Si une licence est demandée, utiliser **Wokwi: Request a New License** si un essai gratuit est proposé. Si ton compte ne permet pas de lancer l’extension gratuitement, utiliser la méthode web ci-dessous. Ne lancer qu’une simulation à la fois pour éviter de mélanger les valeurs.

### Si tu modifies sketch.ino

L’extension lit le fichier compilé. Pour le mettre à jour sans autre logiciel, suivre les étapes 1 à 4 de la méthode web avec le nouveau code. Cliquer dans le code Wokwi, appuyer sur F1 et choisir **Download Compiled Firmware**. Remplacer `build/firmware.bin` avec le fichier téléchargé en conservant ce nom. Relancer la simulation dans VS Code.

### Autre méthode avec Wokwi dans le navigateur

1. Ouvrir [un projet Arduino ESP32 dans Wokwi](https://wokwi.com/projects/new/esp32). Utiliser la version web avec la passerelle publique par défaut.
2. Dans l’onglet **sketch.ino**, remplacer tout le code par le contenu du fichier local du même nom. Pour le lire, utiliser l’éditeur de texte Ubuntu.
3. Dans **diagram.json**, remplacer également tout le texte par celui du fichier local. Le potentiomètre doit apparaître à gauche de l’ESP32 et la LED à droite.
4. Dans **Library Manager**, cliquer sur **+**, chercher **PubSubClient** et sélectionner exactement ce nom. Wokwi crée alors **libraries.txt** avec la même bibliothèque que le fichier fourni. WiFi est déjà inclus.
5. Cliquer sur le triangle vert **Start the simulation**. Attendre la compilation, puis la connexion. Le moniteur série doit afficher « MQTT connecté » puis « Puissance simulée envoyée » avec les watts. Un premier échec peut être suivi d’une reconnexion automatique.
6. Placer Wokwi et Streamlit côte à côte avec Super+← et Super+→. Garder les deux fenêtres visibles. Si besoin, réduire le zoom dans la zone du circuit ou replier le moniteur série.

Aucune sauvegarde en ligne n’est nécessaire. Conserver la fenêtre Wokwi ouverte pour éviter de refaire le collage. Le fichier local wokwi.toml préexistant ne sert pas dans le navigateur.

## 3. Présenter la démonstration

| Manipulation dans Wokwi | Résultat attendu |
| --- | --- |
| Démarrer | Environ 1 000 W, LED éteinte, capteur en ligne après réception. |
| Tourner le bouton avec la souris ou cliquer dessus puis appuyer sur Fin | Au maximum, 3 000 W, LED rouge allumée, alerte et hausse de la courbe. |
| Cliquer sur le bouton puis appuyer sur Début | 0 W, LED éteinte, fin de l’alerte. Le maximum précédent reste visible. |
| Arrêter Wokwi et attendre 8 secondes après le dernier message | Capteur silencieux, puissance instantanée vide. L’historique reste visible. |
| Relancer le circuit | Retour en ligne dès la première nouvelle mesure. |

Attendre quelques secondes entre les gestes. La LED est commandée localement. Le tableau de bord attend le prochain envoi et le délai du réseau. Deux points sont nécessaires pour tracer un segment.

**Phrase de présentation** — « Je simule la charge électrique d’un bâtiment. L’ESP32 convertit la position du bouton en watts. Au-dessus de 2 000 W, il allume la LED. Le tableau de bord reçoit les mêmes watts par Internet, calcule la moyenne et le maximum et permet de voir quand la consommation dépasse le seuil. »

La moyenne est la somme des valeurs reçues divisée par leur nombre. La courbe, la moyenne et le maximum portent sur les 60 dernières mesures, soit environ deux minutes en régime normal. L’heure est celle de réception sur le PC. Tout reste en mémoire. Pour repartir de zéro, arrêter puis relancer Streamlit. Les watts expriment une puissance instantanée. Le projet ne calcule ni facture ni énergie en kWh.

## 4. Comprendre les fichiers

| Fichier | Fonction |
| --- | --- |
| wokwi.toml | Indique à l’extension où trouver le programme compilé. |
| build/firmware.bin | Programme ESP32 compilé à partir de sketch.ino. Ne pas modifier à la main. |
| sketch.ino | Programme Arduino. setup prépare le Wi-Fi et MQTT. loop lit la broche 34, convertit 0–4095 en 0–3 000 W, commande la broche 23 et publie. |
| diagram.json | Trois composants virtuels et leurs fils. Potentiomètre sur 3V3, GND et GPIO 34. LED entre GPIO 23 et GND. TX/RX alimentent le moniteur série virtuel. |
| libraries.txt | Nom de la bibliothèque MQTT Arduino à ajouter dans Wokwi. |
| app.py | Paho écoute en arrière-plan. Streamlit lit les mesures reçues et met à jour l’affichage. |
| requirements.txt | Versions des deux dépendances Python directes. |
| README.md | Installation, scénario et dépannage. |

Le seuil est strictement supérieur à 2 000 W. À 2 000 W la LED reste éteinte. Pour modifier le seuil, changer la comparaison dans le sketch et SEUIL ainsi que les libellés dans app.py.

## 5. Réseau et dépannage

- **Trajet** — ESP32 → Wokwi-GUEST → passerelle Internet publique → test.mosquitto.org sur TCP 1883 → Paho sur Ubuntu → écran local. Le navigateur Wokwi ne peut pas joindre directement localhost via cette passerelle. Les deux clients initient leur connexion vers le broker. Aucun port entrant à ouvrir.
- **Topic dédié** — `ame/guinee/6222dccd-ad75-47de-871a-0a2f2e794c67/watts`. Chaque message contient uniquement un entier, par exemple `997`. Le topic est public, sans chiffrement ni authentification. Ne jamais envoyer de données privées. Si plusieurs groupes utilisent ces fichiers, remplacer le même identifiant dans les deux programmes par un UUID différent par groupe et redémarrer les deux.
- **MQTT en cours de connexion** — Vérifier Internet et l’accès sortant au port 1883. Si netcat est disponible, essayer `nc -vz -w 5 test.mosquitto.org 1883`. Le service de test peut être indisponible. Réessayer avant la présentation.
- **MQTT connecté, capteur en attente ou silencieux** — Vérifier que la simulation tourne, que le moniteur série annonce les envois et que TOPIC est identique des deux côtés. Une simulation en pause ou ralentie peut déclencher le délai de 8 secondes. Le statut repose sur les messages valides récents. Un autre émetteur connaissant le topic pourrait être confondu avec le circuit.
- **Erreur PubSubClient.h** — Refaire l’étape Library Manager. Aucun Arduino IDE, pilote USB ou module VS Code n’est nécessaire.

## Références consultées

- [Réseau ESP32 et passerelle publique Wokwi](https://docs.wokwi.com/guides/esp32-wifi), [potentiomètre](https://docs.wokwi.com/parts/wokwi-potentiometer), [offre Community pour projets ouverts](https://wokwi.com/pricing) et [licence VS Code](https://docs.wokwi.com/vscode/getting-started).
- [Exemple ESP32, potentiomètre et MQTT](https://wokwi.com/projects/480252128982888449) et [exemple de suivi d’énergie](https://wokwi.com/projects/478212421660056577).
- [Entrée analogique Arduino-ESP32](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html), [broker de test Mosquitto](https://test.mosquitto.org/), [client Eclipse Paho](https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html) et [actualisation Streamlit](https://docs.streamlit.io/develop/api-reference/execution-flow/st.fragment).
