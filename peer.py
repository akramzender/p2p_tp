import socket
import threading
import os
import sys
import time

SERVER_IP = "127.0.0.1"
SERVER_PORT = 9000

class Peer:
    def __init__(self, ftp_port=0):
        self.ftp_port = ftp_port
        self.shared_files = {}  # keyword -> filename
        self.running = False
    
    def register_file(self, keyword, filename):
        """Enregistre un fichier auprès du serveur central"""
        if not os.path.exists(filename):
            print(f"❌ Le fichier '{filename}' n'existe pas !")
            return False
        
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((SERVER_IP, SERVER_PORT))
            
            msg = f"REGISTER;{keyword};127.0.0.1;{self.ftp_port};{filename}"
            s.send(msg.encode())
            
            response = s.recv(1024).decode()
            s.close()
            
            if response == "OK":
                self.shared_files[keyword] = filename
                print(f"✅ Fichier '{filename}' enregistré avec le mot-clé '{keyword}'")
                return True
            else:
                print(f"❌ Erreur d'enregistrement : {response}")
                return False
                
        except Exception as e:
            print(f"❌ Erreur connexion serveur central : {e}")
            return False
    
    def handle_ftp_client(self, conn, addr):
        """Gère une connexion FTP entrante"""
        try:
            # Recevoir le mot-clé demandé
            keyword = conn.recv(1024).decode()
            print(f"📥 Demande reçue de {addr} : '{keyword}'")
            
            if keyword in self.shared_files:
                filename = self.shared_files[keyword]
                
                if os.path.exists(filename):
                    print(f"📤 Envoi de '{filename}'...")
                    
                    with open(filename, "rb") as f:
                        data = f.read()
                        conn.sendall(data)
                    
                    print(f"✅ Fichier envoyé ({len(data)} octets)")
                else:
                    print(f"❌ Fichier '{filename}' introuvable !")
            else:
                print(f"❌ Mot-clé '{keyword}' inconnu !")
            
        except Exception as e:
            print(f"❌ Erreur transfert : {e}")
        finally:
            conn.close()
    
    def start_ftp_server(self):
        """Démarre le serveur FTP en arrière-plan"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("127.0.0.1", self.ftp_port))
            s.listen(5)
            
            # Récupérer le port réel
            self.ftp_port = s.getsockname()[1]
            
            print("=" * 60)
            print(f"📡 SERVEUR FTP DÉMARRÉ sur le port {self.ftp_port}")
            print("=" * 60)
            
            self.running = True
            
            while self.running:
                try:
                    s.settimeout(1.0)
                    try:
                        conn, addr = s.accept()
                        thread = threading.Thread(
                            target=self.handle_ftp_client, 
                            args=(conn, addr)
                        )
                        thread.daemon = True
                        thread.start()
                    except socket.timeout:
                        continue
                except Exception as e:
                    if self.running:
                        print(f"❌ Erreur serveur : {e}")
            
            s.close()
            print("🛑 Serveur FTP arrêté.")
            
        except Exception as e:
            print(f"❌ Impossible de démarrer le serveur FTP : {e}")
    
    def search_and_download(self, keyword, save_as=None):
        """Recherche et télécharge un fichier"""
        try:
            # Recherche
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect((SERVER_IP, SERVER_PORT))
            
            msg = f"SEARCH;{keyword}"
            s.send(msg.encode())
            
            response = s.recv(1024).decode()
            s.close()
            
            if response == "NOTFOUND":
                print(f"❌ Aucun fichier trouvé pour '{keyword}'")
                return None
            
            # Parsing
            ip, port, filename = response.split(";")
            print(f"✅ Fichier trouvé : {filename} sur {ip}:{port}")
            
            # Téléchargement
            print(f"📥 Téléchargement...")
            ftp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            ftp.connect((ip, int(port)))
            
            # Envoyer le mot-clé
            ftp.send(keyword.encode())
            
            # Recevoir le fichier
            if save_as is None:
                save_as = filename
            
            os.makedirs("downloads", exist_ok=True)
            save_path = os.path.join("downloads", save_as)
            
            with open(save_path, "wb") as f:
                total = 0
                while True:
                    data = ftp.recv(4096)
                    if not data:
                        break
                    f.write(data)
                    total += len(data)
            
            ftp.close()
            print(f"✅ Téléchargé : {save_path} ({total} octets)")
            return save_path
            
        except Exception as e:
            print(f"❌ Erreur : {e}")
            return None
    
    def stop(self):
        """Arrête le serveur"""
        self.running = False


def main():
    print("=" * 60)
    print("🌐 PEER P2P - Client/Serveur")
    print("=" * 60)
    
    peer = Peer()
    
    # Démarrer le serveur FTP en arrière-plan
    server_thread = threading.Thread(target=peer.start_ftp_server)
    server_thread.daemon = True
    server_thread.start()
    
    time.sleep(0.5)  # Attendre que le serveur démarre
    
    print("\n📋 COMMANDES :")
    print("  share <fichier> <mot-clé>  - Partager un fichier")
    print("  get <mot-clé>              - Télécharger un fichier")
    print("  list                       - Liste des fichiers partagés")
    print("  quit                       - Quitter")
    print()
    
    try:
        while True:
            cmd = input("👉 ").strip().split()
            
            if not cmd:
                continue
            
            if cmd[0] == "quit":
                break
            
            elif cmd[0] == "share" and len(cmd) == 3:
                filename = cmd[1]
                keyword = cmd[2]
                peer.register_file(keyword, filename)
            
            elif cmd[0] == "get" and len(cmd) == 2:
                keyword = cmd[1]
                peer.search_and_download(keyword)
            
            elif cmd[0] == "list":
                if peer.shared_files:
                    print("\n📁 Fichiers partagés :")
                    for kw, fname in peer.shared_files.items():
                        print(f"  {kw} → {fname}")
                else:
                    print("Aucun fichier partagé.")
                print()
            
            else:
                print("❌ Commande invalide\n")
    
    except KeyboardInterrupt:
        print("\n")
    
    print("🛑 Arrêt du peer...")
    peer.stop()
    time.sleep(1)


if __name__ == "__main__":
    main()
