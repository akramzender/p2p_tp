# 📋 RÉCAPITULATIF DES CORRECTIONS

## 🔴 Problèmes Identifiés dans le Code Original

### 1. **ftp_server.py - Logique de transfert incorrecte**

**Problème :**
```python
# Le serveur attend que le client envoie le nom du fichier
filename = conn.recv(1024).decode()  # ❌ Le client n'envoie jamais ceci !
```

**Impact :** Le serveur reste bloqué en attente et le transfert n'a jamais lieu.

**Solution :**
```python
# Le serveur connaît déjà le fichier à envoyer
filename = "Ingénierie des réseaux tout IP.pdf"
with open(filename, "rb") as f:
    conn.sendall(f.read())
```

---

### 2. **ftp_client.py - Écrasement de fichier**

**Problème :**
```python
with open(filename, "wb") as f:  # ❌ Écrase l'original si sur même machine !
```

**Impact :** Le fichier original est perdu.

**Solution :**
```python
save_path = f"downloads/{filename}"
with open(save_path, "wb") as f:
```

---

### 3. **ftp_client.py - Appels subprocess non synchronisés**

**Problème :**
```python
subprocess.Popen(["python", "ftp_server.py"])      # Démarre en arrière-plan
subprocess.Popen(["python", "register_file.py"])   # S'exécute immédiatement !
# ❌ Le serveur FTP n'est pas encore prêt !
```

**Impact :** L'enregistrement échoue car le serveur FTP n'écoute pas encore.

**Solution :**
```python
# Utiliser des threads ou attendre le démarrage
server_thread = threading.Thread(target=start_ftp_server)
server_thread.start()
time.sleep(1)  # Attendre le démarrage
register_file()
```

---

### 4. **Conflits de ports multiples**

**Problème :**
```python
s.bind(("127.0.0.1", 8000))  # ❌ Tous les clients utilisent le même port !
```

**Impact :** Erreur "Address already in use" avec plusieurs peers.

**Solution :**
```python
s.bind(("127.0.0.1", 0))  # ✅ Port automatique
actual_port = s.getsockname()[1]
```

---

### 5. **Absence de gestion d'erreurs**

**Problème :** Aucun try-catch, le programme plante au moindre problème.

**Solution :** Ajouter des try-catch partout avec messages clairs.

---

### 6. **central_server.py - Pas de gestion des doublons**

**Problème :**
```python
files[keyword] = (ip, port, filename)  # ❌ Écrase l'entrée précédente !
```

**Impact :** Un seul serveur par mot-clé, pas de redondance.

**Solution :**
```python
if keyword not in files:
    files[keyword] = []
files[keyword].append((ip, port, filename))
```

---

## ✅ Solutions Implémentées

### Architecture Améliorée

```
┌─────────────────────┐
│  Serveur Central    │  Port 9000
│  (Index des pairs)  │  - REGISTER
└──────────┬──────────┘  - SEARCH
           │              - LIST
     ┌─────┴─────┐
     │           │
┌────▼────┐ ┌───▼─────┐
│ Peer 1  │ │ Peer 2  │
│ (8001)  │ │ (8002)  │
└─────────┘ └─────────┘
     │           │
     └─────┬─────┘
           │
      Transfert P2P
```

### Fichiers Créés

1. **central_server.py** ✅
   - Multi-threading avec lock
   - Gestion des doublons
   - Support de multiples serveurs par fichier
   - Commande LIST

2. **peer.py** ⭐ (NOUVEAU - Recommandé)
   - Interface interactive
   - Client + Serveur intégré
   - Port automatique
   - Commandes : share, get, list, quit

3. **ftp_server.py** ✅
   - Port automatique ou manuel
   - Fonction réutilisable
   - Gestion d'erreurs complète
   - Mode standalone

4. **ftp_client.py** ✅
   - Téléchargement dans downloads/
   - Barre de progression
   - Gestion d'erreurs
   - Interface claire

5. **register_file.py** ✅
   - Mode interactif et ligne de commande
   - Vérification d'existence
   - Paramètres par défaut

6. **test_system.py** ✅ (NOUVEAU)
   - Tests automatisés
   - Vérifie l'intégrité du système
   - Nettoie automatiquement

7. **README.md** ✅
   - Documentation complète
   - Exemples d'utilisation
   - Guide de dépannage

---

## 🎯 Comparaison Avant/Après

| Aspect | Avant ❌ | Après ✅ |
|--------|----------|----------|
| **Logique FTP** | Client envoie nom fichier | Serveur envoie directement |
| **Ports** | Fixes (conflits) | Automatiques |
| **Fichiers téléchargés** | Écrasent l'original | Dossier downloads/ |
| **Synchronisation** | Aucune (race conditions) | Threads + sleep |
| **Gestion erreurs** | Absente | Complète avec try-catch |
| **Interface** | Scripts séparés | Peer interactif |
| **Doublons** | Écrasés | Liste de serveurs |
| **Documentation** | Absente | README complet |
| **Tests** | Manuels | Script automatisé |

---

## 🚀 Comment Utiliser

### Méthode Recommandée : peer.py

```bash
# Terminal 1 : Serveur central
python central_server.py

# Terminal 2 : Premier peer
python peer.py
> share document.pdf reseaux
> share code.py python

# Terminal 3 : Deuxième peer
python peer.py
> get reseaux
> get python
> list
```

### Méthode Alternative : Scripts séparés

```bash
# Terminal 1 : Serveur central
python central_server.py

# Terminal 2 : Serveur FTP
python ftp_server.py document.pdf 8000

# Terminal 3 : Enregistrement
python register_file.py reseaux document.pdf

# Terminal 4 : Téléchargement
python ftp_client.py reseaux
```

---

## 🧪 Tests

```bash
# Test automatisé complet
python test_system.py

# Démonstration
./demo.sh
```

---

## 📊 Améliorations Clés

### 1. Architecture
- ✅ Threads pour serveurs concurrents
- ✅ Port automatique pour éviter conflits
- ✅ Lock pour éviter race conditions

### 2. Robustesse
- ✅ Try-catch partout
- ✅ Messages d'erreur clairs
- ✅ Vérifications d'existence
- ✅ Timeouts appropriés

### 3. Utilisabilité
- ✅ Interface interactive (peer.py)
- ✅ Messages avec emojis
- ✅ Progression visible
- ✅ Commandes intuitives

### 4. Maintenabilité
- ✅ Code commenté
- ✅ Fonctions réutilisables
- ✅ Documentation complète
- ✅ Tests automatisés

---

## 🎓 Concepts Réseaux Illustrés

Ce projet démontre :

1. **Architecture Client-Serveur**
   - Serveur central (annuaire)
   - Clients multiples

2. **Peer-to-Peer**
   - Chaque peer est client ET serveur
   - Transferts directs entre peers

3. **Sockets TCP**
   - Connexions fiables
   - Transfert de données
   - Fermeture propre

4. **Multi-threading**
   - Serveur concurrent
   - Gestion de multiples connexions

5. **Protocole applicatif**
   - Format de messages défini
   - Commandes : REGISTER, SEARCH, LIST

6. **Gestion de ports**
   - Ports fixes vs dynamiques
   - Éviter les conflits

---

## 💡 Pour Aller Plus Loin

### Améliorations Possibles

1. **Sécurité**
   - Chiffrement SSL/TLS
   - Authentification
   - Vérification d'intégrité (hash)

2. **Scalabilité**
   - Base de données persistante
   - Plusieurs serveurs centraux
   - DHT (Distributed Hash Table)

3. **Fonctionnalités**
   - Reprise de téléchargement
   - Recherche avancée
   - Interface graphique (GUI)
   - Statistiques de transfert

4. **Robustesse**
   - Heartbeat pour vérifier les peers
   - Réplication de fichiers
   - Équilibrage de charge

---

## 📚 Ressources

- [Python Socket Programming](https://docs.python.org/3/library/socket.html)
- [Threading in Python](https://docs.python.org/3/library/threading.html)
- [BitTorrent Protocol](https://www.bittorrent.org/beps/bep_0003.html)
- [Peer-to-Peer Architecture](https://en.wikipedia.org/wiki/Peer-to-peer)

---

**Date :** 2026-02-04
**Version :** 2.0 (Corrigée et complète)
