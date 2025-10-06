import pickle
import bson
from pymongo import MongoClient
import pymongo.errors
import numpy as np

# connexion à la base de donnée
username, password, host, dbname = 'user', 'pwd', '127.0.0.1', 'prsa'
client = MongoClient('mongodb://%s:%s@%s/%s' % (username, password, host, dbname))
db = client[dbname]    


def is_conflicting_collection(id, hash):
    """
        @brief Check si la collection existe dejà
        @param id 
        @param hash
        @return True si une autre collection possèdent le même nom mais pas le même hash ou inversement, False sinon
    """
    # Liste de toutes les collections existantes dans la base de données
    collections = db.list_collection_names()
    
    for collection_name in collections:
        collection = db[collection_name]
        if collection.find_one({"id": id}) and collection.find_one({"hash": hash}):
            return False
        elif collection.find_one({"id": id}):
            print(f"Une collection nommée '{collection_name}' contient déjà un document avec cet ID.")
            return True 
        elif collection.find_one({"hash": hash}):
            print(f"Une collection nommée '{collection_name}' a déjà été créé avec le même json.")
            return True
    return False


def write_json(data, hash): 
    """
        @brief Ecriture du json dans une nouvelle collection de la base de donnée
        @param data dictionnaire json
        @return l'avancement du run
    """
     
    try:

        boolean = is_conflicting_collection(data["id"], hash)

        if boolean: 
            return -1
        
        else : 
            #création de la collection avec le json
            id_run = data["id"]
            collection_name = f"run_{id_run}"  
            collection = db[collection_name]
            collection.update_one(
                {"id": id_run}, 
                {"$set": data}, 
                upsert=True  
            )
            collection.update_one(
                {'hash': {"$exists": True}},
                {'$set': {'hash': hash}},
            upsert=True 
            )
            return avancement(id_run)

    except pymongo.errors.OperationFailure as e:
        print("ERROR: %s" % (e))


def write_potential(id_run, matrix):
    """
        @brief ajoute le potentiel dans la collection du run
        @param id_run le numéro du run en cours
        @param matrix
    """
     
    try:
        collection = db[f"run_{id_run}"]
        #on sérialise la matrice
        serialized_matrix = bson.binary.Binary(pickle.dumps(matrix, protocol=5))

        collection.update_one(
            {'potential': {"$exists": True}},
            {'$set': {'potential': serialized_matrix}},
            upsert=True  
        )
        
    except pymongo.errors.OperationFailure as e:
        print("ERROR: %s" % (e))


def read_potential(id_run): 
    """
        @brief lecture du potentiel d'un run donné
        @param id_run le numéro du run en cours
        @return la matrice de potentiel
    """
    try: 
        collection = db[f"run_{id_run}"]
        serialized_matrix = collection.find_one({'potential': {"$exists": True}})
        matrix = pickle.loads(serialized_matrix['potential'])  
        return matrix

    except pymongo.errors.OperationFailure as e:
        print("ERROR: %s" % (e))


def write_information_state(id_run, matrix_reel, matrix_img, dt, norm):
    """
        @brief ajout des informations(matrices imaginaires et réels, normes et dt) pour un temps dt dans la collection du run
        @param id_run le numéro du run en cours
        @param matrix_reel
        @param matrix_img
        @param dt 
    """
     
    try:
        collection = db[f"run_{id_run}"]
        #on sérialise les matrices
        serialized_matrix_reel = bson.binary.Binary(pickle.dumps(matrix_reel, protocol=5))
        serialized_matrix_img = bson.binary.Binary(pickle.dumps(matrix_img, protocol=5))

        result  = collection.find_one({'time': dt})
        
        if result:
            collection.replace_one(result, {'time': dt, 'mat_reel': serialized_matrix_reel, 'mat_img': serialized_matrix_img, 'norm': norm})
        else: 
            collection.insert_one({'time': dt, 'mat_reel': serialized_matrix_reel, 'mat_img': serialized_matrix_img, 'norm': norm})
        
    except pymongo.errors.OperationFailure as e:
        print("ERROR: %s" % (e))



def read_information_state(id_run, dt):
    """
        @brief lecture des informations calculées pour un temps dt
        @param id_run le numéro du run en cours
        @param dt
        @return la matrice complexe au temps dt
    """

    try: 
        collection = db[f"run_{id_run}"]
        slice = collection.find_one({'time': dt})
        
        slice["mat_reel"] = pickle.loads(slice["mat_reel"])  
        slice["mat_img"] = pickle.loads(slice["mat_img"]) 

        return slice

    except pymongo.errors.OperationFailure as e:
        print("ERROR: %s" % (e))


def read_all_informations_states(id_run):
    """
        @brief lecture de toutes les informations à chaque dt
        @param id_run le numéro du run en cours
        @return toutes informations de chaque dt
    """

    try: 
        collection = db[f"run_{id_run}"]
        result = collection.find({"time": {"$exists": True}}).sort("time", pymongo.ASCENDING)

        cube = []
        for slice in result: 
            slice["mat_reel"] = pickle.loads(slice["mat_reel"])  
            slice["mat_img"] = pickle.loads(slice["mat_img"]) 

            cube.append(slice)

        return cube

    except pymongo.errors.OperationFailure as e:
        print("ERROR: %s" % (e))


def avancement(id_run):
    """
        @brief donne le dt de la dernière slice enregistrée
        @param id_run le numéro du run en cours
        @return 0 si le run n'a pas encore de matrice associée, l'avancement dt sinon
    """

    try: 
        collection = db[f"run_{id_run}"]
        result = collection.find_one({"time": {"$exists": True}}, sort=[("time", pymongo.DESCENDING)])
        if result: 
            return result['time']
        else: 
            return 0

    except pymongo.errors.OperationFailure as e:
        print("ERROR: %s" % (e))

def get_solver_properties(id_run):
    """
        @brief donne les propriétés générales fixes
        @param id_run le numéro du run en cours
        @return les propriétés générales fixesdont le solver a besoin
    """

    try: 
        collection = db[f"run_{id_run}"]
        properties  = collection.find_one({"id": {"$exists": True}}, {'Scheme': 1, 'tmax': 1, 'timestep': 1, 'xmin': 1, 'xmax': 1, 'nx': 1, 'ymin': 1, 'ymax': 1, 'ny': 1})
        return properties

    except pymongo.errors.OperationFailure as e:
        print("ERROR: %s" % (e))


def clean(): 
    """
        @brief supprime toutes les collections 
    """ 
    for collection in db.list_collection_names():
        db[collection].drop()
