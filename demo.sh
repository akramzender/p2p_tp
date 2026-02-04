#!/bin/bash

echo "🚀 Démonstration du système P2P"
echo "================================"
echo ""
echo "Ce script va créer des fichiers de test et démontrer le système."
echo ""

# Créer des fichiers de test
echo "📁 Création des fichiers de test..."
echo "Contenu du cours de réseaux" > cours_reseaux.txt
echo "Document technique Python" > python_doc.txt
echo "Guide d'utilisation Linux" > linux_guide.txt

echo "✅ Fichiers créés :"
echo "  - cours_reseaux.txt"
echo "  - python_doc.txt"
echo "  - linux_guide.txt"
echo ""

echo "📋 INSTRUCTIONS :"
echo ""
echo "1️⃣  Terminal 1 - Démarrer le serveur central :"
echo "   python central_server.py"
echo ""
echo "2️⃣  Terminal 2 - Premier peer (partage des fichiers) :"
echo "   python peer.py"
echo "   Puis tapez :"
echo "   > share cours_reseaux.txt reseaux"
echo "   > share python_doc.txt python"
echo ""
echo "3️⃣  Terminal 3 - Deuxième peer (télécharge les fichiers) :"
echo "   python peer.py"
echo "   Puis tapez :"
echo "   > get reseaux"
echo "   > get python"
echo ""
echo "✨ Les fichiers seront téléchargés dans le dossier 'downloads/'"
echo ""
