import socket
import sys
import os

SERVER_IP = "127.0.0.1"
SERVER_PORT = 9000

def register_file(keyword, filename, ip="127.0.0.1", port=8000):
    """
    Enregistre un fichier auprès du serveur central
    
    Args:
        keyword: Mot-clé pour rechercher le fichier
        filename: Nom du fichier à partager
        ip: IP du serveur FTP (par défaut localhost)
        port: Port du serveur FTP
    """
    if not os.path.exists(filename):
        print(f"⚠️  Attention : Le fichier '{filename}' n'existe pas localement")
        response = input("Continuer quand même ? (o/n) : ")
        if response.lower() != 'o':
            return False
    
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((SERVER_IP, SERVER_PORT))
        
        msg = f"REGISTER;{keyword};{ip};{port};{filename}"
        s.send(msg.encode())
        
        response = s.recv(1024).decode()
        s.close()
        
        if response == "OK":
            print("=" * 60)
            print("✅ FICHIER ENREGISTRÉ AVEC SUCCÈS")
            print(f"📁 Fichier : {filename}")
            print(f"🔑 Mot-clé : {keyword}")
            print(f"📡 Serveur : {ip}:{port}")
            print("=" * 60)
            return True
        else:
            print(f"❌ Erreur : {response}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur de connexion au serveur central : {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("📝 ENREGISTREMENT DE FICHIER")
    print("=" * 60)
    print()
    
    if len(sys.argv) == 5:
        # Mode ligne de commande
        keyword = sys.argv[1]
        ip = sys.argv[2]
        port = int(sys.argv[3])
        filename = sys.argv[4]
    elif len(sys.argv) == 3:
        # Mode simplifié (keyword et filename seulement)
        keyword = sys.argv[1]
        filename = sys.argv[2]
        ip = "127.0.0.1"
        port = 8000
    else:
        # Mode interactif
        print("Usage: python register_file.py <mot-clé> <ip> <port> <fichier>")
        print("   ou: python register_file.py <mot-clé> <fichier>")
        print()
        
        keyword = input("🔑 Mot-clé : ")
        filename = input("📁 Nom du fichier : ")
        ip = input(f"🌐 IP du serveur FTP [127.0.0.1] : ") or "127.0.0.1"
        port = input(f"📡 Port du serveur FTP [8000] : ") or "8000"
        port = int(port)
    
    register_file(keyword, filename, ip, port)
