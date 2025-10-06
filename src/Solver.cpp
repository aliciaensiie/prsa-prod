#include "Solver.h"
#include <iostream>
#include <complex>


/**
 * @brief Construct a new Solver:: Solver object. Contains all the necessary member functions and attributes to compute a step of the Schrodinger equation.
 * 
 * @param met The name of the method to be used. Only valid values are FTCS, BTCS and CTCS
 * @param mass The mass of the particule considered
 * @param planck_constant Value for the Planck constant hbar
 * @param x_min Minimum value for the x coordinate 
 * @param x_max Maximum value for the x coordinate
 * @param y_min Minimum value for the y coordinate 
 * @param y_max Maximum value for the y coordinate
 * @param size_x Number of desired subdivisions along the x axis
 * @param size_y Number of desired subdivisions along the y axis
 * @param delta_t Timestep value for the simulation
 * @param eps Optional epsilon parameter. Controls the precision target for implicit resolution. Default is 1e-5
 */
Solver::Solver(const std::string& met,double mass, double planck_constant, double x_min, double x_max, double y_min, double y_max,int size_x, int size_y,double delta_t, double eps){
    double delta_x = (x_max-x_min)/(size_x-1);
    double delta_y = (y_max - y_min)/(size_y-1);

    method = met;
    m = mass;
    hbar = planck_constant;
    dx = delta_x;
    dy = delta_y; 
    dt = delta_t; 
    nx = size_x;
    ny = size_y;
    epsilon = eps;
    
    // Initialize matrices with the right dimensions
    real = arma::mat(nx, ny, arma::fill::zeros);
    imaginary = arma::mat(nx, ny, arma::fill::zeros);
    potential = arma::mat(nx, ny, arma::fill::zeros);
    
    // Initialize additional ad hoc matrices for the schemes
    if (method == "FTCS"){
        padded_real = arma::mat(nx + 2, ny + 2, arma::fill::zeros);
        padded_imaginary = arma::mat(nx + 2, ny + 2, arma::fill::zeros);

    }
    if (method == "BTCS"){
        padded_implicit_real = arma::mat(nx+2, ny+2, arma::fill::zeros);
        padded_implicit_imaginary = arma::mat(nx+2, ny+2, arma::fill::zeros);
        implicit_real = arma::mat(nx, ny, arma::fill::zeros);
        implicit_imaginary = arma::mat(nx, ny, arma::fill::zeros);

    }
    if (method == "CTCS"){
        padded_real = arma::mat(nx + 2, ny + 2, arma::fill::zeros);
        padded_imaginary = arma::mat(nx + 2, ny + 2, arma::fill::zeros);
        padded_implicit_real = arma::mat(nx+2, ny+2, arma::fill::zeros);
        padded_implicit_imaginary = arma::mat(nx+2, ny+2, arma::fill::zeros);
        implicit_real = arma::mat(nx, ny, arma::fill::zeros);
        implicit_imaginary = arma::mat(nx, ny, arma::fill::zeros);
    }


    
    std::cout << "Solver initialized with:" << std::endl;
    std::cout << "  Method: " << method << std::endl;
    std::cout << "  Mass: " << m << std::endl;
    std::cout << "  ħ: " << hbar << std::endl;
    std::cout << "  Grid size: " << nx << "x" << ny << std::endl;
    std::cout << "  Spatial steps: dx = " << dx << ", dy = " << dy << std::endl;
    std::cout << "  Time step: dt = " << dt << std::endl;
    std::cout << "  epsilon: " << epsilon << std::endl;

}


/**
 * @brief Initialize the wave function from a given matrix
 * @note Normalizes the wave function if needed
 * @param psi0_real real part of the wave function
 * @param psi0_imaginary imaginary part of the wave function
 */
void Solver::initializeWaveFunction(arma::mat psi0_real, arma::mat psi0_imaginary) 
{

    real = arma::mat(psi0_real);
    imaginary = arma::mat(psi0_imaginary);

}

/**
 * @brief Initialize potential from a given real matrix
 * 
 * @param V 
 */
void Solver::initializePotential(arma::mat V) {
    potential = arma::mat(V);
}

/**
 * @brief Calculates the norm of the wave function from it's probability density
 * @see calculateProbabilityDensity
 * @return double, the norm
 */
double Solver::getNorm(){
    return std::sqrt(arma::accu(calculateProbabilityDensity()) *dx *dy);
}

/**
 * @brief Normalizes the wave function
 * @see getNorm
 */
void Solver::normalizeWaveFunction() {
    // Normalization factor
    double norm_factor = 1.0 / getNorm();
    
    // Apply normalization
    real *= norm_factor;
    imaginary *= norm_factor;
}

/**
 * @brief Returns a matrix of the probability density of the wave function
 * 
 * @return arma::mat 
 */
arma::mat Solver::calculateProbabilityDensity() {
    return real % real + imaginary % imaginary;
}


/**
 * @brief Computes a step of the simulation using the given finite difference scheme
 * @note Updates the attributes, @see FTCS @see BTCS @see CTCS
 */
void Solver::updateGrid() {
    if (method == "FTCS"){
        // // Use FTCS method to update the grid for one time step
        FTCS();
    }
    else if (method == "BTCS"){
        // Use BTCS method to update the grid for one time step
        BTCS();
    }else if (method == "CTCS"){
        CTCS();
    }else{
        std::cout << "Wrong parameter : only FTCS, BTCS or CTCS" << std::endl;
    }
}

/**
 * @brief Compute a step of the FCTS method
 * @note Updates the ftcs_{real,imaginary} attributes.
 * 
 */
void Solver::FTCS() {
    double x_offset = hbar / (2 * m * dx * dx);
    double y_offset = hbar / (2 * m * dy * dy);
    double no_offset = -2*x_offset - 2*y_offset; // ADD POTENTIAL TERM V[x][y]

    // Fill the padded matrices with the actual matrices.
    // Padding rows and cols are 0
    padded_real.submat(1, 1, nx, ny) = real;
    padded_imaginary.submat(1, 1, nx, ny) = imaginary;

    // Update the real part
    real += -dt * ((no_offset - potential/hbar) % padded_imaginary.submat(1, 1, nx, ny)
                    + x_offset * (padded_imaginary.submat(0, 1, nx - 1, ny) + padded_imaginary.submat(2, 1, nx + 1, ny))
                    + y_offset * (padded_imaginary.submat(1, 0, nx, ny - 1) + padded_imaginary.submat(1, 2, nx, ny + 1)));

    // Update the imaginary part
    imaginary+= dt * ((no_offset - potential/hbar) % padded_real.submat(1, 1, nx, ny)
                    + x_offset * (padded_real.submat(0, 1, nx - 1, ny) + padded_real.submat(2, 1, nx + 1, ny))
                    + y_offset * (padded_real.submat(1, 0, nx, ny - 1) + padded_real.submat(1, 2, nx, ny + 1)));

}

/**
 * @brief Compute the convergence error (infinite norm of the difference of candidate and next candidate) for the implicit equation solver in the BTCS scheme
 * 
 * @return double The error between the current candidate for the solution and the next computed candidate
 */
double Solver::convergenceError(){
    double max_error = (padded_implicit_real.submat(1,1,nx,ny) - implicit_real).max() + (padded_implicit_imaginary.submat(1,1,nx,ny) - implicit_imaginary).max();
    return max_error;
}


/**
 * @brief Compute a step of the BCTS method
 * @note Updates the btcs_{real,imaginary} attributes.
 * 
 */
void Solver::BTCS() {
    double x_offset = hbar / (2 * m * dx * dx);
    double y_offset = hbar / (2 * m * dy * dy);
    double no_offset = -2*x_offset - 2*y_offset; // ADD POTENTIAL TERM V[x][y]

    double convergence_err = INFINITY;

    // Set the first approximation term to the current value. 
    padded_implicit_real.submat(1, 1, nx, ny) = real;
    padded_implicit_imaginary.submat(1, 1, nx, ny) = imaginary;

    do{
    // Update the real part
    implicit_real = real - dt * ((no_offset - potential/hbar) % padded_implicit_imaginary.submat(1, 1, nx, ny) 
                                + x_offset * (padded_implicit_imaginary.submat(0, 1, nx - 1, ny) + padded_implicit_imaginary.submat(2, 1, nx + 1, ny))
                                + y_offset * (padded_implicit_imaginary.submat(1, 0, nx, ny - 1) + padded_implicit_imaginary.submat(1, 2, nx, ny + 1)));

    // Update the imaginary part
    implicit_imaginary = imaginary + dt * ((no_offset - potential/hbar) % padded_implicit_real.submat(1, 1, nx, ny)
                                        + x_offset * (padded_implicit_real.submat(0, 1, nx - 1, ny) + padded_implicit_real.submat(2, 1, nx + 1, ny))
                                        + y_offset * (padded_implicit_real.submat(1, 0, nx, ny - 1) + padded_implicit_real.submat(1, 2, nx, ny + 1)));

    convergence_err = convergenceError();

    //Update the approximation term 
    padded_implicit_real.submat(1,1,nx,ny) = implicit_real;
    padded_implicit_imaginary.submat(1,1,nx,ny) = implicit_imaginary;

    }while (convergence_err > epsilon); //Loop until the error is under the threshold epsilon

   //When convergence criteria is attained, the solution is obtained and the process can repeat.
   real = padded_implicit_real.submat(1,1,nx,ny);
   imaginary = padded_implicit_imaginary.submat(1,1,nx,ny);

}


void Solver::CTCS(){
    double x_offset = hbar / (2 * m * dx * dx);
    double y_offset = hbar / (2 * m * dy * dy);
    double no_offset = -2*x_offset - 2*y_offset; // ADD POTENTIAL TERM V[x][y]

    double convergence_err = INFINITY;
    double prev_err = INFINITY;
    // Save the current state.
    padded_real.submat(1, 1, nx, ny) = real;
    padded_imaginary.submat(1, 1, nx, ny) = imaginary;

    // Set the first approximation term to the current value. 
    padded_implicit_real.submat(1, 1, nx, ny) = real;
    padded_implicit_imaginary.submat(1, 1, nx, ny) = imaginary;
    do{


        prev_err=convergence_err;
        // std::cout<< "max "<<implicit_real.max()<<"min" << implicit_real.min() << std::endl;
    // Update the real part
    implicit_real = real - (dt/2) * (
        (no_offset - potential/hbar) % padded_imaginary.submat(1, 1, nx, ny)
        + x_offset * (padded_imaginary.submat(0, 1, nx - 1, ny) + padded_imaginary.submat(2, 1, nx + 1, ny))
        + y_offset * (padded_imaginary.submat(1, 0, nx, ny - 1) + padded_imaginary.submat(1, 2, nx, ny + 1))

        +(no_offset - potential/hbar) % padded_implicit_imaginary.submat(1, 1, nx, ny) 
        + x_offset * (padded_implicit_imaginary.submat(0, 1, nx - 1, ny) + padded_implicit_imaginary.submat(2, 1, nx + 1, ny))
        + y_offset * (padded_implicit_imaginary.submat(1, 0, nx, ny - 1) + padded_implicit_imaginary.submat(1, 2, nx, ny + 1))
                            );

    //Update the imaginary part
    implicit_imaginary = imaginary + (dt/2) * (
        (no_offset - potential/hbar) % padded_real.submat(1, 1, nx, ny)
        + x_offset * (padded_real.submat(0, 1, nx - 1, ny) + padded_real.submat(2, 1, nx + 1, ny))
        + y_offset * (padded_real.submat(1, 0, nx, ny - 1) + padded_real.submat(1, 2, nx, ny + 1))
        
        + (no_offset - potential/hbar) % padded_implicit_real.submat(1, 1, nx, ny)
        + x_offset * (padded_implicit_real.submat(0, 1, nx - 1, ny) + padded_implicit_real.submat(2, 1, nx + 1, ny))
        + y_offset * (padded_implicit_real.submat(1, 0, nx, ny - 1) + padded_implicit_real.submat(1, 2, nx, ny + 1))
    );

    convergence_err = convergenceError();
    // std::cout << convergence_err << std::endl;
    if (convergence_err > prev_err)
        break;

    // //Update the approximation term 
    padded_implicit_real.submat(1,1,nx,ny) = implicit_real;
    padded_implicit_imaginary.submat(1,1,nx,ny) = implicit_imaginary;

    }while (convergence_err > epsilon && convergence_err <= prev_err); //Loop until the error is under the threshold epsilon

    //When convergence criteria is attained, the solution is obtained and the process can repeat.
    real = padded_implicit_real.submat(1,1,nx,ny);
    imaginary = padded_implicit_imaginary.submat(1,1,nx,ny);
}