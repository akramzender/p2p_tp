#!/usr/bin/env python3
"""
Script de test automatisé pour le système P2P
"""

import subprocess
import time
import os
import signal
import sys

def create_test_files():
    """Crée des fichiers de test"""
    print("📁 Création des fichiers de test...")
    
    files = {
        "test_reseaux.txt": "Cours d'ingénierie des réseaux - IP, TCP, UDP, HTTP",
        "test_python.txt": "Guide Python - Variables, fonctions, classes",
        "test_linux.txt": "Manuel Linux - Commandes bash, scripts, administration"
    }
    
    for filename, content in files.items():
        with open(filename, "w") as f:
            f.write(content)
        print(f"  ✅ {filename}")
    
    return list(files.keys())


def test_basic_flow():
    """Test du flux complet"""
    print("\n" + "="*60)
    print("🧪 TEST AUTOMATISÉ DU SYSTÈME P2P")
    print("="*60)
    
    processes = []
    
    try:
        # 1. Créer les fichiers de test
        test_files = create_test_files()
        
        # 2. Démarrer le serveur central
        print("\n1️⃣  Démarrage du serveur central...")
        central_server = subprocess.Popen(
            ["python", "central_server.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        processes.append(central_server)
        time.sleep(1)
        print("   ✅ Serveur central démarré")
        
        # 3. Démarrer un serveur FTP
        print("\n2️⃣  Démarrage du serveur FTP...")
        ftp_server = subprocess.Popen(
            ["python", "ftp_server.py", test_files[0], "8000"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        processes.append(ftp_server)
        time.sleep(0.5)
        print("   ✅ Serveur FTP démarré sur le port 8000")
        
        # 4. Enregistrer le fichier
        print("\n3️⃣  Enregistrement du fichier...")
        result = subprocess.run(
            ["python", "register_file.py", "reseaux", test_files[0]],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if "ENREGISTRÉ AVEC SUCCÈS" in result.stdout or "OK" in result.stdout:
            print("   ✅ Fichier enregistré")
        else:
            print("   ❌ Échec de l'enregistrement")
            print(result.stdout)
            return False
        
        time.sleep(0.5)
        
        # 5. Télécharger le fichier
        print("\n4️⃣  Test de téléchargement...")
        result = subprocess.run(
            ["python", "ftp_client.py", "reseaux"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if "Téléchargement terminé" in result.stdout or "réussi" in result.stdout:
            print("   ✅ Téléchargement réussi")
            
            # Vérifier que le fichier existe
            if os.path.exists(f"downloads/{test_files[0]}"):
                print("   ✅ Fichier présent dans downloads/")
                
                # Vérifier le contenu
                with open(test_files[0], "r") as f1:
                    original = f1.read()
                with open(f"downloads/{test_files[0]}", "r") as f2:
                    downloaded = f2.read()
                
                if original == downloaded:
                    print("   ✅ Contenu identique")
                else:
                    print("   ❌ Contenu différent")
                    return False
            else:
                print("   ❌ Fichier non trouvé dans downloads/")
                return False
        else:
            print("   ❌ Échec du téléchargement")
            print(result.stdout)
            print(result.stderr)
            return False
        
        print("\n" + "="*60)
        print("✅ TOUS LES TESTS SONT PASSÉS !")
        print("="*60)
        return True
        
    except Exception as e:
        print(f"\n❌ Erreur durant les tests : {e}")
        return False
    
    finally:
        # Nettoyer les processus
        print("\n🧹 Nettoyage...")
        for p in processes:
            try:
                p.terminate()
                p.wait(timeout=2)
            except:
                try:
                    p.kill()
                except:
                    pass
        
        time.sleep(0.5)
        print("   ✅ Processus arrêtés")


def cleanup_test_files():
    """Nettoie les fichiers de test"""
    print("\n🗑️  Nettoyage des fichiers de test...")
    
    import shutil
    
    # Supprimer les fichiers de test
    for f in ["test_reseaux.txt", "test_python.txt", "test_linux.txt"]:
        if os.path.exists(f):
            os.remove(f)
            print(f"   🗑️  {f}")
    
    # Supprimer le dossier downloads
    if os.path.exists("downloads"):
        shutil.rmtree("downloads")
        print("   🗑️  downloads/")


if __name__ == "__main__":
    try:
        success = test_basic_flow()
        
        # Demander si on doit nettoyer
        print()
        response = input("Voulez-vous supprimer les fichiers de test ? (o/n) : ")
        if response.lower() == 'o':
            cleanup_test_files()
        
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrompu")
        sys.exit(1)
