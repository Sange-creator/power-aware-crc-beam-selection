from search import *
rng=np.random.default_rng(160)
for case in range(8):
    p=rng.exponential(1,(40,256))
    if case==0: p[:]=1;p[:,2]=10
    if case==1: p[:]=np.arange(1,257)
    if case==2: p[:]=1
    if case==3: p[:]=rng.integers(1,5,p.shape)
    o=order(rng.normal(size=p.shape))
    tab=outcomes(p,o,climb(p))
    for w in (64,256):
        q,r,l=evaluate(p,o,tab,w)
        if case==0 and w==64: assert np.isinf(q) and (r==256).all()
        for j,x in enumerate(p[19:]):
            seen=[]
            def read(i):
                assert i not in seen
                seen.append(i)
                return x[i]
            best,count=execute(read,o[j+19],q)
            assert count==r[j]
            np.testing.assert_allclose(10*np.log10(x.max()/x[best]),l[j])
print('336 paired sequential checks passed')
