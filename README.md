## 2D time-dependent Shrödinger equation solver with C++ and python

# Context
This project was made during the 'PSA' (Programmation Scientifique Avancée) engineering course
and aimed at creating a python module and using it to compute, monitor and display using paraview, the
2D time-dependent Shrödinger's Equation solutions using armadillo C++ as a backend and python as a frontend.


# Installation
This project uses python and so it is required that you have python 3 installed on your system: 
```shell
sudo apt install -y python3
```
This project also uses swig and pip packages, so you need to have them in your system too.
```shell
sudo apt install -y swig
sudo apt install -y python3-pip
```
Next you will have to install several modules, using pip, that are used by this project.
```shell
pip install numpy pickle bson pymongo json pyarma pillow jsonschema scipy
```
Now, you will have to compile and install the module lib_solver : 
```shell
cd lib
python3 setup.py build
python3 setup.py install
cd ..
```

## Usage
If you want to get information about your runs, use the command ./run_manager.py. 

If you want to get information about how to run a simulation, use the command ./simulation.py. 