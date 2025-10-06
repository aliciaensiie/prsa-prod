#!/usr/bin/env python3
import json
from pymongo import MongoClient
import pymongo.errors
import sys

#connexion à la base de données
username, password, host, dbname = 'user', 'pwd', '127.0.0.1', 'prsa'
client = MongoClient('mongodb://%s:%s@%s/%s' % (username, password, host, dbname))
db = client[dbname]    

def list_run():
    """
        @brief liste tous les runs en cours ou terminé
    """

    try:
        collections = db.list_collection_names()
        print (collections)
        #for run in runs:
        #    print(run["_id"])  # Imprimer chaque document (run)
    
    except Exception as e:
        print(f"Une erreur est survenue : {e}")


def delete(id):
    """
        @brief Supprime un run de la base de données
        @param id id du run à supprimer
    """

    collection_name = f"run_{id}"
    
    try:
        if collection_name in db.list_collection_names():
            db[collection_name].drop()
            print("Le run a été supprimé.")
        else:
            print(f"La collection '{collection_name}' n'existe pas.")

    except Exception as e:
        print(f"Une erreur est survenue : {e}")


def delete_all():
    """
        @brief Supprime tous les runs 
    """
    try:
        collections = db.list_collection_names()

        for collection_name in collections:
            db.drop_collection(collection_name)
            print(f"{collection_name}' supprimée.")

    except Exception as e:
        print(f"Une erreur est survenue : {e}")

def avancement_run(id):
    """
        @brief donne le dt de la dernière slice enregistrée
        @param id_run le numéro du run en cours
    """

    try: 
        collection = db[f"run_{id}"]
        dt = collection.find_one({"time": {"$exists": True}}, sort=[("time", pymongo.DESCENDING)])
        dt_max = collection.find_one({"tmax": {"$exists": True}})

        if dt and dt_max: 
            print(f"avancement: {dt['time']/dt_max['tmax'] *100} %")
        else: 
            print ("Le run n'existe pas ou n'a pas encore été initialisé")

    except pymongo.errors.OperationFailure as e:
        print("ERROR: %s" % (e))


def regeneration(id):
    """
        @brief Régère le json à partir de l'id du run
        @param id id du run
    """

    try: 
        collection = db[f"run_{id}"]

        cursor = collection.find({"xmin": {"$exists": True}})  
        
        with open(f"run_{id}.json", "w") as fp:
            for doc in cursor:
                json.dump(doc, fp, default=str, indent=4)

    except Exception as e:
        print(f"Une erreur est survenue : {e}")    


# Affichage
if len(sys.argv) > 1:
    if sys.argv[1] == "list":
        list_run()

    elif sys.argv[1] == "del":
        if len(sys.argv) > 2: 
            delete(sys.argv[2])
        else : 
            print("Vous n'avez pas précisé l'id du run à supprimer")

    elif sys.argv[1] == "del_all":
            delete_all()

    elif sys.argv[1] == "regeneration" : 
        if len(sys.argv) > 2:
            regeneration(sys.argv[2])
        else : 
            print("Vous n'avez pas précisé l'id du run comportant le json à regénérer")

    elif sys.argv[1] == "avancement" : 
        if len(sys.argv) > 2:
            avancement_run(sys.argv[2])
        else : 
            print("Vous n'avez pas précisé l'id du run comportant le json à regénérer")

    elif sys.argv[1] == "help":
        print("list : liste des run réalisés et en cours\ndel <id> : supprimer un run\ndel_all : supprimer tous les runs\nregeneration <id> : régénerer un json à partir de l'id du run\navancement <id> : donne l'avancement d'un run")
else : 
    print("Ajouter l'option help pour connaitre les options disponibles")