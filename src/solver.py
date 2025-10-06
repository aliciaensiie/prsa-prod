import lib_solver as lsolver
import accessToMongodb as atm
import numpy as np


def solver(id_run):
    """
        @brief résoud l'équation à différents t et enregistre les résultats dans mongodb
        @param id_run le numéro du run en cours
    """

    p = atm.get_solver_properties(id_run)
    delta_t = p["timestep"]
    method = p["Scheme"]
    tmax = p["tmax"]
    
    slice = atm.read_information_state(id_run, 0)
    potential = atm.read_potential(id_run)
    mass = 1
    h_bar = 1
    avancement  = atm.avancement(id_run)

    if (avancement != 0):
        print("Poursuite du calcul")

    #rajouter la matrice de potentiel et les deux de la fonction d'onde
    solver = lsolver.Solver(method, mass, h_bar, p["xmin"], p["xmax"], p["ymin"], p["ymax"], p["nx"], p["ny"], delta_t)
    solver.initializePotential(np.asfortranarray(potential))
    solver.initializeWaveFunction(np.asfortranarray(slice["mat_reel"]), np.asfortranarray(slice["mat_img"]))
    # solver.updateGrid()
    # exit()

    for t in range(1, int((tmax-avancement)/delta_t)+1, 1):
        solver.updateGrid()
        if (t% 100== 0 or t*delta_t+avancement == tmax):
            real_mat = solver.getRealPart()
            #print (real_mat)
            img_mat = solver.getImaginaryPart()

            norm = solver.getNorm()
            if (norm > 1.1 or norm < 0.5):
                print(f"Norme incohérente , norme = {norm}")

            norm = solver.getNorm()
            atm.write_information_state(id_run, real_mat, img_mat, t*delta_t+avancement, norm)

