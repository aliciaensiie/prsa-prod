#!/usr/bin/env python3

import accessToMongodb as atm
import numpy as np
from pyevtk.hl import gridToVTK
import sys
import os


## exporter matrices en .vtr

def post_processor(id_run):
    """
        @brief crée les fichiers vtk pour l'affichage avec paraview
        @param id_run le numéro du run en cours
    """

    # Lecture depuis la base de donnée
    informations_fonction_onde = atm.read_all_informations_states(id_run)
    informations_condition_initiales = atm.get_solver_properties(id_run)
    informations_potentiel = atm.read_potential(id_run)

    nx = informations_condition_initiales["nx"]
    ny = informations_condition_initiales["ny"]
    xmin = informations_condition_initiales["xmin"]
    xmax = informations_condition_initiales["xmax"]
    ymin = informations_condition_initiales["ymin"]
    ymax = informations_condition_initiales["ymax"]

    x = np.linspace(xmin, xmax, nx, dtype=np.float32)
    y = np.linspace(ymin, ymax, ny, dtype=np.float32)
    z = np.array([0.0], dtype=np.float32)

    # crée la direction si necessaire 
    dir = 'vtk/'+id_run
    os.makedirs(dir, exist_ok=True)

    # création .vtk potentiel
    filename = os.path.join(dir, "potential")
    gridToVTK(filename, x, y, z, pointData = {'potential': informations_potentiel.reshape((nx, ny, 1), order="C")})

    for t,dt in enumerate(informations_fonction_onde):
        # calcul proba
        
        re = dt["mat_reel"]
        im = dt["mat_img"]

        pb = re**2 + im**2

        filename = os.path.join(dir, f"frame_{t:04d}")

        gridToVTK(filename, x, y, z, pointData = {'probability': pb.reshape((nx, ny, 1), order="C")})

    print(f"  {len(informations_fonction_onde)} frames exported to {dir}/")


