#!/usr/bin/env python3

import sys
sys.path.append("./src") 

import field_generator as fg
import solver 
import post_processor as pp

# Affichage
if len(sys.argv) > 1:
    if sys.argv[1] == "help":
        print("create <json file>: prend en argument un fichier json, initalise les valeurs dans la base de donnée")
        print("solve <id_run>: prend en argument l'id d'un run et solve")
        print("plot <id_run>: prend en argument l'id d'un run et crée les fichiers vtk pour la visualisation dans vtk/run{id_run}")

    elif sys.argv[1] == "create":
        if len(sys.argv) > 2:
            fg.field_generator(sys.argv[2])
        else: 
            print("fichier json manquant")

    elif sys.argv[1] == "solve":
        if len(sys.argv) > 2:
            solver.solver(sys.argv[2])
        else: 
            print("id du run manquant")

    elif sys.argv[1] == "plot":
        if len(sys.argv) > 2:
            pp.post_processor(sys.argv[2])
        else: 
            print("id du run manquant") 

    else: 
        print("Option non reconnue")
else : 
    print("Ajouter l'option help pour connaitre les options disponibles")