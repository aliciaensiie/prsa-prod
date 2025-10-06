#ifndef SOLVER_H
#define SOLVER_H

#include <armadillo>
#include <cmath>
#include <string>

/**
 * @class Solver
 * @brief Implements finite difference schemes for solving the 2D time-dependent Schrödinger equation
 * 
 * This class supports three numerical methods for solving the Schrödinger equation:
 * - FTCS (Forward Time Central Space)
 * - BTCS (Backward Time Central Space, implicit resolution)
 * - CTCS (Central Time Central Space, combines FTCS and BTCS)
 */
class Solver 
{
public:
    /**
     * @brief Construct a new Solver object
     * 
     * @param method a string describing the scheme that is to be used : "FTCS", "BTCS" or "CTCS"
     * @param mass The mass of the particle considered
     * @param planck_constant Value for the Planck constant hbar
     * @param x_min Minimum value for the x coordinate 
     * @param x_max Maximum value for the x coordinate
     * @param y_min Minimum value for the y coordinate 
     * @param y_max Maximum value for the y coordinate
     * @param size_x Number of desired subdivisions along the x axis
     * @param size_y Number of desired subdivisions along the y axis
     * @param delta_t Timestep value for the simulation
     * @param eps Optional epsilon parameter for precision in implicit resolution. Default is 1e-5
     */
    Solver(const std::string&, double, double, double, double, double, double, int, int, double, double eps = 1e-7);
    
    /**
     * @brief Initialize the wave function from given real and imaginary matrices
     * 
     * @param psi0_real Real part of the wave function
     * @param psi0_imaginary Imaginary part of the wave function
     * @note Normalizes the wave function if needed
     */
    void initializeWaveFunction(arma::mat, arma::mat);

    /**
     * @brief Initialize potential from a given real matrix
     * 
     * @param V Potential matrix
     */
    void initializePotential(arma::mat);

    /**
     * @brief Computes a step of the simulation using the given finite difference scheme
     * 
     * @param method Numerical method to use: "FTCS", "BTCS", or "CTCS"
     */
    void updateGrid();
        
    /**
     * @brief Calculate the probability density of the wave function
     * 
     * @return arma::mat Probability density matrix
     */
    arma::mat calculateProbabilityDensity();
    
    /**
     * @brief Calculates the norm of the wave function
     * 
     * @return double Norm of the wave function
     */
    double getNorm();

    /**
     * @brief Normalizes the wave function
     */
    void normalizeWaveFunction();

    // Getter methods
    arma::mat getRealPart() const { return real; }
    arma::mat getImaginaryPart() const { return imaginary; }
    arma::mat getPotential() const { return potential; }
    double getDx() const { return dx; }
    double getDy() const { return dy; }
    int getNx() const { return nx; }
    int getNy() const { return ny; }

private:
    // Physical parameters
    double m;          ///< Particle mass
    double hbar;       ///< Reduced Planck's constant
    double dx;         ///< Spatial step size in x-direction
    double dy;         ///< Spatial step size in y-direction
    double dt;         ///< Time step for numerical integration
    int nx;            ///< Number of grid points in x-direction
    int ny;            ///< Number of grid points in y-direction
    double epsilon;    ///< Convergence threshold for BTCS implicit solver

    std::string method; // Finite difference scheme to be used

    // Wave function components
    arma::mat real;                ///< Real part of the wave function
    arma::mat imaginary;           ///< Imaginary part of the wave function

    // Potential matrix
    arma::mat potential;           ///< Potential energy matrix

    // Initialize padded matrices. For manipulating coefficients with armadilllo submatrix views
    arma::mat padded_real;
    arma::mat padded_imaginary;

    
    // Initialize matrices for solving implicit method
    arma::mat implicit_real;
    arma::mat implicit_imaginary;

    arma::mat padded_implicit_real;
    arma::mat padded_implicit_imaginary;

    // // Intermediate calculation matrices for different methods
    // arma::mat ftcs_real;           ///< Real part from Forward Time Central Space method
    // arma::mat ftcs_imaginary;      ///< Imaginary part from Forward Time Central Space method
    // arma::mat padded_ftcs_real;         ///< Padded real part for FTCS
    // arma::mat padded_ftcs_imaginary;    ///< Padded imaginary part for FTCS

    // arma::mat btcs_real;           ///< Real part from Backward Time Central Space method
    // arma::mat btcs_imaginary;      ///< Imaginary part from Backward Time Central Space method
    // arma::mat padded_btcs_real;        ///< Padded real part for implicit method
    // arma::mat padded_btcs_imaginary;   ///< Padded imaginary part for implicit method

    // Private method implementations for numerical schemes
    /**
     * @brief Compute a step using Forward Time Central Space (FTCS) method
     * @note Updates the ftcs_{real,imaginary} attributes
     */
    void FTCS();

    /**
     * @brief Compute convergence error for implicit equation solver
     * 
     * @return double Error between current and next candidate solution
     */
    double convergenceError();
    
    /**
     * @brief Compute a step using Backward Time Central Space (BTCS) method
     * @note Updates the btcs_{real,imaginary} attributes
     */
    void BTCS();

    /**
     * @brief Compute a step using Central Time Central Space (CTCS) method
     * @note Combines FTCS and BTCS methods
     */
    void CTCS();
};

#endif // SOLVER_H