#include <stdlib.h>
/* v0+10: the matched crowded-grid stepper's stencils in C, the SAME scheme as tests/sharpening.py (MCan).
   Arrays are (N+1)x(N+1), row-major, index [i*(N+1)+j], i = radius, j = height. Interior i, j = 1..N-1. */
#define A(a,i,j) a[(i)*(N+1)+(j)]
#ifdef BADSIGN
#define S2 (+1.0)          /* KNOWN-BAD build: one sign flipped in the second form */
#else
#define S2 (-1.0)
#endif
/* the averaged carrying term, UNSCALED (j1 + j2 + j3), interior only; out is (N-1)x(N-1) */
void arakawa(const double *p, const double *f, double *out, int N) {
  for (int i = 1; i < N; i++) for (int j = 1; j < N; j++) {
    double j1 = (A(p,i+1,j)-A(p,i-1,j))*(A(f,i,j+1)-A(f,i,j-1)) - (A(p,i,j+1)-A(p,i,j-1))*(A(f,i+1,j)-A(f,i-1,j));
    double j2 = A(p,i+1,j)*(A(f,i+1,j+1)-A(f,i+1,j-1)) + S2*A(p,i-1,j)*(A(f,i-1,j+1)-A(f,i-1,j-1))
              - A(p,i,j+1)*(A(f,i+1,j+1)-A(f,i-1,j+1)) + A(p,i,j-1)*(A(f,i+1,j-1)-A(f,i-1,j-1));
    double j3 = A(f,i,j+1)*(A(p,i+1,j+1)-A(p,i-1,j+1)) - A(f,i,j-1)*(A(p,i+1,j-1)-A(p,i-1,j-1))
              - A(f,i+1,j)*(A(p,i+1,j+1)-A(p,i+1,j-1)) + A(f,i-1,j)*(A(p,i-1,j+1)-A(p,i-1,j-1));
    out[(i-1)*(N-1)+(j-1)] = j1 + j2 + j3;
  }
}
/* face fluxes from ψ (axis and wall faces carry nothing), centred face values, divergence at interior nodes */
void divflux(const double *p, const double *G, double *out, int N) {
  for (int i = 1; i < N; i++) for (int j = 1; j < N; j++) {
    double s = 0;
    for (int side = 0; side < 2; side++) {             /* radial faces i+½ (side 0) and i−½ (side 1) */
      int a = side ? i-1 : i;                           /* face a+½ between nodes a and a+1 */
      double F = (a == 0 || a == N-1) ? 0.0 : -(A(p,a,j+1)-A(p,a,j-1)+A(p,a+1,j+1)-A(p,a+1,j-1))/4;
      double v = F*(A(G,a,j)+A(G,a+1,j))/2; s += side ? -v : v;
    }
    for (int side = 0; side < 2; side++) {             /* height faces j+½ and j−½ */
      int b = side ? j-1 : j;
      double F = (b == 0 || b == N-1) ? 0.0 : (A(p,i+1,b)-A(p,i-1,b)+A(p,i+1,b+1)-A(p,i-1,b+1))/4;
      double v = F*(A(G,i,b)+A(G,i,b+1))/2; s += side ? -v : v;
    }
    out[(i-1)*(N-1)+(j-1)] = s;
  }
}
/* the mirror K(Γ) with g = 2Γ/r² (metric-free); out is full (N+1)x(N+1), zeroed here */
void mirror(const double *G, const double *r, double *out, int N) {
  for (int k = 0; k < (N+1)*(N+1); k++) out[k] = 0;
  #define g(i,j) (((i) >= 1 && (i) < N && (j) >= 1 && (j) < N) ? 2*A(G,i,j)/(r[i]*r[i]) : 0.0)
  for (int i = 1; i < N-1; i++) for (int j = 1; j < N; j++) {          /* radial face i+½ at height j */
    double ar = (A(G,i,j)+A(G,i+1,j))/2*(g(i,j)-g(i+1,j))/4;
    A(out,i,j+1) -= ar; A(out,i,j-1) += ar; A(out,i+1,j+1) -= ar; A(out,i+1,j-1) += ar;
  }
  for (int i = 1; i < N; i++) for (int j = 1; j < N-1; j++) {          /* height face j+½ at radius i */
    double az = (A(G,i,j)+A(G,i,j+1))/2*(g(i,j)-g(i,j+1))/4;
    A(out,i+1,j) += az; A(out,i-1,j) -= az; A(out,i+1,j+1) += az; A(out,i-1,j+1) -= az;
  }
}
/* n independent tridiagonal solves (one per height-mode = column k): (o[i-1] x[i-1] + d[i,k] x[i] + o[i] x[i+1]) = b[i,k]
   rows outermost so memory is walked in order (v0+10 second draft; the first walked it column by column) */
void thomas(const double *d, const double *o, double *b, int n) {
  double *cp = (double *)malloc(sizeof(double)*n*n);
  for (int k = 0; k < n; k++) { cp[k] = o[0]/d[k]; b[k] = b[k]/d[k]; }
  for (int i = 1; i < n; i++) { double oi = (i < n-1 ? o[i] : 0), om = o[i-1];
    for (int k = 0; k < n; k++) { double m = d[i*n+k] - om*cp[(i-1)*n+k]; cp[i*n+k] = oi/m; b[i*n+k] = (b[i*n+k] - om*b[(i-1)*n+k])/m; } }
  for (int i = n-2; i >= 0; i--) for (int k = 0; k < n; k++) b[i*n+k] -= cp[i*n+k]*b[(i+1)*n+k];
  free(cp);
}
