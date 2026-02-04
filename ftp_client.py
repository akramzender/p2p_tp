import socket
import os
import sys

SERVER_IP = "127.0.0.1"
SERVER_PORT = 9000

def search_file(keyword):
    """Recherche un fichier auprès du serveur central"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((SERVER_IP, SERVER_PORT))
        
        msg = f"SEARCH;{keyword}"
        s.send(msg.encode())
        
        response = s.recv(1024).decode()
        s.close()
        
        return response
    except Exception as e:
        print(f"❌ Erreur connexion serveur central : {e}")
        return None


def download_file(ip, port, filename, save_as=None):
    """Télécharge un fichier depuis un serveur FTP"""
    try:
        print(f"📥 Connexion au serveur FTP {ip}:{port}...")
        
        ftp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        ftp.connect((ip, int(port)))
        
        # Nom du fichier de destination
        if save_as is None:
            save_as = f"downloaded_{filename}"
        
        # Créer le dossier downloads s'il n'existe pas
        os.makedirs("downloads", exist_ok=True)
        save_path = os.path.join("downloads", save_as)
        
        # Téléchargement
        print(f"⏳ Téléchargement en cours...")
        with open(save_path, "wb") as f:
            total_bytes = 0
            while True:
                data = ftp.recv(4096)
                if not data:
                    break
                f.write(data)
                total_bytes += len(data)
        
        ftp.close()
        
        print(f"✅ Téléchargement terminé !")
        print(f"📁 Fichier sauvegardé : {save_path}")
        print(f"📊 Taille : {total_bytes} octets\n")
        
        return save_path
        
    except Exception as e:
        print(f"❌ Erreur téléchargement : {e}")
        return None


def main():
    print("=" * 60)
    print("🔍 CLIENT FTP P2P")
    print("=" * 60)
    
    # Demander le mot-clé
    if len(sys.argv) > 1:
        keyword = sys.argv[1]
    else:
        keyword = input("🔎 Entrez le mot-clé à rechercher : ")
    
    print(f"\n🔍 Recherche de '{keyword}'...\n")
    
    # Recherche auprès du serveur central
    response = search_file(keyword)
    
    if response is None:
        print("❌ Impossible de contacter le serveur central.")
        return
    
    if response == "NOTFOUND":
        print(f"❌ Aucun fichier trouvé pour '{keyword}'.")
        return
    
    # Parsing de la réponse
    try:
        ip, port, filename = response.split(";")
        print(f"✅ Fichier trouvé !")
        print(f"📁 Nom : {filename}")
        print(f"🖥️  Serveur : {ip}:{port}\n")
    except:
        print(f"❌ Réponse invalide du serveur : {response}")
        return
    
    # Téléchargement
    downloaded_file = download_file(ip, port, filename)
    
    if downloaded_file:
        print("🎉 Téléchargement réussi !")
        print(f"💡 Vous pouvez maintenant partager ce fichier avec peer.py")
    else:
        print("❌ Échec du téléchargement.")


if __name__ == "__main__":
    main()
