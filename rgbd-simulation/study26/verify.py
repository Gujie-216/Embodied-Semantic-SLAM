from solver import *
# Numerical check of the local landmark factor under right rotation increments.
rng=np.random.default_rng(26)
errors=[]
for _ in range(100):
    A=R.random(random_state=rng).as_matrix()
    p,L=rng.normal(size=(2,3))
    def factor(x):
        B=A@R.from_rotvec(x[3:6]).as_matrix()
        return B.T@(L+x[6:]-p-x[:3])
    J=np.c_[-A.T,skew(factor(np.zeros(9))[None])[0],A.T]
    h=1e-6*np.eye(9)
    num=np.array([(factor(v)-factor(-v))/2e-6 for v in h]).T
    errors.append(abs(J-num).max())
assert max(errors)<1e-7
print('Jacobian max error',max(errors))
