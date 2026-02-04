import socket
import sys
import os

def start_ftp_server(filename, port=0):
    """
    Démarre un serveur FTP pour partager un fichier
    
    Args:
        filename: Nom du fichier à partager
        port: Port à utiliser (0 = port automatique)
    
    Returns:
        Le port utilisé
    """
    if not os.path.exists(filename):
        print(f"❌ Erreur : Le fichier '{filename}' n'existe pas !")
        return None
    
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        s.bind(("127.0.0.1", port))
        s.listen(1)
        
        # Récupérer le port réellement utilisé
        actual_port = s.getsockname()[1]
        
        print("=" * 60)
        print(f"📤 SERVEUR FTP DÉMARRÉ")
        print(f"📁 Fichier partagé : {filename}")
        print(f"📡 Port : {actual_port}")
        print(f"📊 Taille : {os.path.getsize(filename)} octets")
        print("=" * 60)
        print("⏳ En attente de connexion...\n")
        
        conn, addr = s.accept()
        print(f"🔗 Client connecté : {addr}")
        
        # Envoi du fichier
        with open(filename, "rb") as f:
            data = f.read()
            conn.sendall(data)
            print(f"✅ Fichier envoyé ({len(data)} octets)")
        
        conn.close()
        s.close()
        
        print("🏁 Transfert terminé, serveur fermé.\n")
        return actual_port
        
    except Exception as e:
        print(f"❌ Erreur serveur FTP : {e}")
        s.close()
        return None


if __name__ == "__main__":
    # Utilisation standalone
    if len(sys.argv) < 2:
        print("Usage: python ftp_server.py <fichier> [port]")
        print("Exemple: python ftp_server.py document.pdf 8000")
        sys.exit(1)
    
    filename = sys.argv[1]
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    
    start_ftp_server(filename, port)
