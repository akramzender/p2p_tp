import socket
import threading

HOST = "127.0.0.1"
PORT = 9000

files = {}  # dictionnaire : mot-clé -> [(ip, port, fichier), ...]
lock = threading.Lock()  # Pour éviter les problèmes de concurrence

def handle_client(conn, addr):
    try:
        msg = conn.recv(1024).decode()
        print(f"[{addr}] Message reçu : {msg}")

        if msg.startswith("REGISTER"):
            parts = msg.split(";")
            if len(parts) != 5:
                conn.send("ERROR: Format invalide".encode())
                return
            
            keyword = parts[1]
            ip = parts[2]
            port = parts[3]
            filename = parts[4]

            with lock:
                if keyword not in files:
                    files[keyword] = []
                
                # Éviter les doublons
                entry = (ip, port, filename)
                if entry not in files[keyword]:
                    files[keyword].append(entry)
                    print(f"✅ Fichier enregistré : {keyword} -> {entry}")
                else:
                    print(f"⚠️  Fichier déjà enregistré : {keyword}")
            
            conn.send("OK".encode())

        elif msg.startswith("SEARCH"):
            parts = msg.split(";")
            if len(parts) != 2:
                conn.send("ERROR: Format invalide".encode())
                return
            
            keyword = parts[1]
            
            with lock:
                if keyword in files and len(files[keyword]) > 0:
                    # Retourner le premier serveur disponible
                    ip, port, filename = files[keyword][0]
                    response = f"{ip};{port};{filename}"
                    print(f"🔍 Recherche '{keyword}' : TROUVÉ")
                    conn.send(response.encode())
                else:
                    print(f"🔍 Recherche '{keyword}' : NON TROUVÉ")
                    conn.send("NOTFOUND".encode())
        
        elif msg.startswith("LIST"):
            with lock:
                if files:
                    result = []
                    for keyword, entries in files.items():
                        result.append(f"📁 {keyword}:")
                        for ip, port, filename in entries:
                            result.append(f"   - {filename} ({ip}:{port})")
                    conn.send("\n".join(result).encode())
                else:
                    conn.send("Aucun fichier enregistré.".encode())
        
        else:
            conn.send("ERROR: Commande inconnue".encode())

    except Exception as e:
        print(f"❌ Erreur avec {addr}: {e}")
        try:
            conn.send(f"ERROR: {str(e)}".encode())
        except:
            pass

    finally:
        conn.close()


def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(5)

    print("=" * 50)
    print("🖥️  SERVEUR CENTRAL DÉMARRÉ")
    print(f"📡 Écoute sur {HOST}:{PORT}")
    print("=" * 50)

    try:
        while True:
            conn, addr = s.accept()
            print(f"\n🔗 Nouvelle connexion : {addr}")
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.daemon = True
            thread.start()
    except KeyboardInterrupt:
        print("\n\n🛑 Arrêt du serveur...")
    finally:
        s.close()


if __name__ == "__main__":
    main()
