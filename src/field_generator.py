import json
from jsonschema import validate, ValidationError
import numpy as np
from PIL import Image
import hashlib as hashlib
from scipy.special import hermite, factorial
from accessToMongodb import write_information_state
from accessToMongodb import write_json
from accessToMongodb import write_potential

def validate_initial_state(data):

    dic = {"harmonic": None, "gaussian": None}

    if data["ini_state_type"] in dic:
        if (data["ini_state_type"] == "harmonic"):
            levelx = data.get("x_quantum_number",[0])
            levely = data.get("y_quantum_number", [0])
            weight = data.get("weight", [0])
            if not (len(levelx) == len(levely) == len(weight)  ) :
                raise ValueError(f"ERROR : not the same number of energy level is given on x and y, superposition impossible")

    else:
        raise ValueError(f"ERROR : ini_state_type does not correspond as type expected (gaussian, harmonic)")
    

def validate_json(path_json, path_schema_json):
    """
        @brief Verify if the json given has all field that are mandatory
        @return True if the json is valid, False else
        @params path_json the path of the given json 
    """
    
    with open(path_json, "r", encoding="utf-8") as file:
        data = json.load(file)
        with open(path_schema_json, "r", encoding="utf-8") as f:
            schema = json.load(f)
            try:
                validate(data, schema)
                validate_initial_state(data)
                return True
                
            except ValidationError as e:
                print("Validation Error :", e.message)
                return False

def hashing_json(data):

    """
    @brief hash the jsonfrom scipy.special import hermite, factorial
    @param data is the json loaded 
    """
    return hashlib.md5(data.encode('utf-8')).hexdigest()

def normalisation(matrix,dx,dy):

    """
        @brief: calculate the norm of the initial,state and normalise it if it is not
        @return the matrix normalised
        @params matrix is the initial state as result of the gaussian distribution
        @params dx is the spacestep on x
        @params dy is the spacestep on y
    """

    epsilon = 1e-6
    norm = np.sqrt(np.sum(np.abs(matrix)**2) * dx * dy)
    if abs(1 - norm) == 0:
        return matrix
    else:
        if (abs(1 - norm) > epsilon):
            print("Normalisation of the initiale state by applicating a factor :", (norm))
        if (norm != 0):

            return (matrix / norm)
        else:
            print("initial function have a norm equal to 0")
            return matrix

def create_harmonic_field( k, mat,X,Y):
    
    mat = (1/k**2 * (X**2 + Y**2))

    return mat 

def calcul_initial_energy(ini_state_type, w, x_quantum_number, y_quantum_number, kx, ky, x0, y0):

    E=20

    if (ini_state_type == "gaussian"):
        E = ((kx**2 + ky**2 + 1/(w**2)) + w**2*(x0**2 + y0**2 + w**2/2))/2

    if (ini_state_type == "harmonic"):
        E = w * ((sum(x_quantum_number) + sum(y_quantum_number))*2)

    return E

def create_young_field(nx, ny, mat, E):

    mid_x = nx // 2
    mid_y = ny // 2 
    slit_width_ratio = 0.05
    slit_lengh_ratio = 0.05
    slit_distance_ratio = 0.1
    slit_width = max(1, int(slit_width_ratio * nx))
    slit_lengh = max(1, int(slit_lengh_ratio * ny))
    slit_distance = max(2, int(nx * slit_distance_ratio))

    for i in range (mid_x, mid_x + slit_lengh +  1):
        for j in range (0,ny):
            mat[i,j]= 10 * E
            for k in range (slit_width):
                mat[i, mid_y - (slit_distance // 2) - k] = 0
                mat[i, mid_y + (slit_distance // 2) + k] = 0
            
    return mat

def create_barrier_field(nx, ny, width, height, mat ):

    if (width == 0):
        width = max(1, int(0.1 * ny))
    
    mid_y = ny // 2 

    for i in range(ny):
        for j in range (int(nx/2)-1):
            mat[j,i] = 0.05
        for j in range (int(nx/2)+1, nx):
            mat[j,i] = 0.05

    for i in range(mid_y, mid_y+ width +1):
        for j in range (nx):
            mat[j,i] = height
    


    return mat 


def create_field_image(image_path, E):
    img = Image.open(image_path).convert("L")
    mat = E *(1- (np.array(img) / 255.0))
    nx,ny = np.shape(mat)

    return mat, nx, ny

def create_potential_field(data):
    xmax, xmin, nx = data.get("xmax",10), data.get("xmin",10), data.get("nx",101)
    ymax, ymin, ny = data.get("ymax",10), data.get("ymin",10), data.get("ny",101)
    X, Y = np.meshgrid(np.linspace(xmin, xmax, nx), np.linspace(ymin, ymax, ny))
    k = data.get("field_coefficient", 3)
    potential_type = data["potential_field_type"]
    x_quantum_number, y_quantum_number, kx, ky = data.get("x_quantum_number",[0]), data.get("y_quantum_number", [0]), data.get("kx",0), data.get("ky",0)

    E0 = calcul_initial_energy(data["ini_state_type"], data.get("pulsation",1), x_quantum_number, y_quantum_number, kx, ky, data.get("x0", 0), data.get("y0", 0))
    E = data.get("max_potential",E0)
    mat = np.zeros((nx,ny))

    if (potential_type == "null"):
        return mat,data
    
    if (potential_type == "harmonic"):
        mat = create_harmonic_field(k,mat,X,Y)

    if (potential_type == "young"):
        mat =create_young_field(nx,ny, mat, E)

    if (potential_type == "barrier"):

        width = 0
        width = data.get("barrier_width",0)

        mat = create_barrier_field(nx,ny,width, E, mat)

    if (potential_type == "image"):
        
        
        mat, nx, ny = create_field_image(data["image_path"], E)
        data["nx"], data["ny"] = nx,ny


    return mat,data


def calcul_initial_harmonic(data,X,Y):
    """
        @brief: calculate the solution of harmonic osciltor and suprpose them if there are many
        @return the superposition of solution 2D of quantic harmonic oscillator 
        @params data is the loaded json 
    """
    x_quantum_number = data.get("x_quantum_number",[0])
    y_quantum_number = data.get("y_quantum_number",[0])
    weight = data.get("weight",[1])


    w = data.get("pulsation",1)
    x0 = data.get("x0",0)
    y0 = data.get("y0",0)
    
    initial_state = np.zeros((data.get("nx",101),data.get("ny",101)))
    function_x, function_y = [], []

    # We calculate the value of each point on axis x and axis y as solution 1D of harmonic oscillator
    for i in x_quantum_number:
        Hi = hermite(i)
        f_i_x = ( 1/np.sqrt(2**i * factorial(i)) ) * (w/np.pi)**(1/4) * np.exp(-(w*(X-x0)**2)/2) * Hi(np.sqrt(w)*X) 
        function_x.append(f_i_x)

    for i in y_quantum_number:
        Hi = hermite(i)
        f_i_y = ( 1/np.sqrt(2**i * factorial(i)) ) * (w/np.pi)**(1/4) * np.exp(-(w*(Y-y0)**2)/2) * Hi(np.sqrt(w)*Y) 
        function_y.append(f_i_y)


    for i in range (len(function_x)):
        initial_state += weight[i] * function_x[i]  * function_y[i]

    return initial_state

def calcul_initial_gaussian(data, X, Y):

    """
        @brief calculate the initial state that follow a gaussian distribution 
        @return matrix that is the initial state resulting of the gaussian distribution
        @param data is the json loaded that contains parameters of the gaussian
    """

    A = data.get("normalisation_coefficient",1)
    w = data.get("gaussian_width",1)
    x0 = data.get("x0",0)
    y0 = data.get("y0",0)
    kx = data.get("vx0",0)
    ky = data.get("vy0",0)

    initial_state = A * (np.exp(-( (X - x0)**2 + (Y - y0)**2 ) / w**2)) * np.exp( 1j * (kx * X + ky * Y))

    return initial_state

def calcul_initial_state(data):

    """
        @brief: calculate the initial state if the user want a gaussian or an harmonc type
        @return the initial state no matter the type of
        @params data is the loaded json 
    """
    xmax, xmin, nx = data.get("xmax",10), data.get("xmin",10), data.get("nx",101)
    ymax, ymin, ny = data.get("ymax",10), data.get("ymin",10), data.get("ny",101)
    X, Y = np.meshgrid(np.linspace(xmin, xmax, nx), np.linspace(ymin, ymax, ny))
    
    dx = (xmax - xmin) / (nx - 1)
    dy = (ymax - ymin) / (ny - 1)

    ini_state_type = data["ini_state_type"]

    if ini_state_type == "harmonic":

        initial_state = calcul_initial_harmonic(data, X, Y)

    else:

        initial_state = calcul_initial_gaussian(data, X, Y)
    
    initial_state = normalisation(initial_state,dx,dy)
    return initial_state



        

def field_generator(path_json):

    """
        @brief calculate the initial state and send it and the json in mongodb
        @return a boolean True if the json is valid and sent, False esle
        @params path_json the path of the given json
    """
    
    if  validate_json(path_json, "./json/template.json"):
        with open(path_json, "r", encoding="utf-8") as file:
            data = json.load(file)

            id_run = str(data["id"])  
            data_line = json.dumps(data, sort_keys=True)
            hash = hashing_json(data_line)
            potential_matrix, data = create_potential_field(data)
            avancement = write_json(data, hash)

            if avancement == 0:

                    
                    state_matrix = calcul_initial_state(data)
                    


                    write_potential(id_run, potential_matrix)
                    write_information_state(id_run, np.real(state_matrix), np.imag(state_matrix), 0, 1)
                    print("The job submitted is ready to be runned with this id :", id_run)
                    return 0

            if avancement > 0:
                    print("A job is already register with this id : ", id_run)
                    return 1
        print("Error when trying to open the json with this id :", id_run)
        return -1
        



    






        

    