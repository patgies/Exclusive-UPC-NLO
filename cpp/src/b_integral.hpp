
#ifndef _B_INTEGRAL_H
#define _B_INTEGRAL_H


#include "amplitudelib.hpp"
#include <string>
using namespace std;


// Impact-parameter grid of the nuclear dipole files (b in GeV^-1): file i holds the dipole at b = B_STEP*i.
// The b-integral uses the files up to b_last = B_STEP*B_LAST with the trapezoid rule, and for b > B_MIN_TAIL
// the dilute tail A*T_A(b)*sigma0/2*N_proton(r).
// B_MIN_TAIL is where A*T_A(b)*sigma0/2 = 1 (the nucleus becomes thinner than one proton), so it depends on
// the fit through sigma0/2 (Pb: 27.8 KCBK Bal+SD, 33.1 KCBK parent dipole, 33.5 GeV^-1 NLO-BK MV Bal+SD).
const int    N_B_MAX = 64;
const double B_STEP  = 2.0;
extern int    B_LAST;
extern double B_MIN_TAIL;
extern double W_LAST;   // trapezoid weight b*db of the file at b_last
extern double W_TAIL;   // trapezoid weight b*db of the tail at B_MIN_TAIL (last step: b_last -> B_MIN_TAIL)

extern AmplitudeLib *amplitudes [N_B_MAX];
extern AmplitudeLib *amp_default;

void initialize_b_tail();
void initialize_amplitudes(string folder, string default_file);
struct int_params_dipole_qq{double r; double Y;};
struct int_params_dipole_qqg{double x10;  double x20; double x21; double Y;};
struct int_params_T_A{double b;};
double rho_A(double x3, void *params);
double rho_A_r2(double r, void *params);
void initialize_rho0();
void initialize_T_A();
void initialize_T_A_squared();
double T_A_integrand(double b, void *params);
double T_A_squared_integrand(double b, void *params);
double T_A(double b);
double qq_dipole_integrated(double r, double Y);
double qqg_dipole_integrated(double x10, double x20, double x21, double Y);
double qqg_dipole_value( double N_10, double N_20, double N_21 );
double qqg_dipole_value_b_independent( double N_10, double N_20, double N_21);
double qq_dipole_value_high_b(double r, double Y, double b);
double qq_dipole_integrand_high_b(double b, void *params);
double qqg_dipole_integrand_high_b(double b, void *params);
double qq_dipole_value_b_independent(double r, double Y);

#endif