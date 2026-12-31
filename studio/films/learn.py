"""Real numbers for the two AI films.

python learn.py digits   train a small network on 60,000 handwritten digits and save every weight
python learn.py words    ask GPT-2 what comes next, one word at a time, and save what it really answered
"""
import gzip, json, os, re, sys
import numpy as np
ML = os.path.join(os.environ.get('FB_WORK', os.path.expanduser('~/.cache/framebreak')), 'ml')

def digits():
    rd = lambda f, o: np.frombuffer(gzip.open(f'{ML}/{f}.gz').read(), np.uint8, offset=o)
    X, Y, x, y = rd('train-images-idx3', 16).reshape(-1, 784)/255., rd('train-labels-idx1', 8), rd('t10k-images-idx3', 16).reshape(-1, 784)/255., rd('t10k-labels-idx1', 8)
    r = np.random.default_rng(3); S = [784, 16, 16, 10]; W = [r.normal(size=(a, b))*np.sqrt(2/a) for a, b in zip(S, S[1:])]; B = [np.zeros(b) for b in S[1:]]; m = [np.zeros_like(p) for p in W+B]; v = [np.zeros_like(p) for p in W+B]; n = 0
    def fwd(q):
        A = [q]
        for i in range(3): z = A[-1]@W[i]+B[i]; A.append(np.maximum(z, 0) if i < 2 else np.exp(z-z.max(1, keepdims=True)))
        A[-1] /= A[-1].sum(1, keepdims=True); return A
    hist = []
    for ep in range(14):
        for b in np.array_split(r.permutation(60000), 600):
            A = fwd(X[b]); d = A[3].copy(); d[np.arange(len(b)), Y[b]] -= 1; d /= len(b); gw, gb = [0]*3, [0]*3
            for i in (2, 1, 0): gw[i] = A[i].T@d+1e-5*W[i]; gb[i] = d.sum(0); d = (d@W[i].T)*(A[i] > 0) if i else d
            n += 1; lr = .003*(1-n/8400)+1e-4
            for k, (p, g) in enumerate(zip(W+B, gw+gb)): m[k] = .9*m[k]+.1*g; v[k] = .999*v[k]+.001*g*g; p -= lr*m[k]/(1-.9**n)/(np.sqrt(v[k]/(1-.999**n))+1e-8)
        hist.append(float((fwd(x)[3].argmax(1) == y).mean()))
    print('right on unseen digits:', hist[-1]); np.savez(f'{ML}/net.npz', **{f'W{i}': w for i, w in enumerate(W)}, **{f'B{i}': b for i, b in enumerate(B)}, acc=hist[-1], x=x[:400], y=y[:400], p=np.concatenate([fwd(x[:400])[3]]))

def words(prompts, steps=9):
    raw = open(f'{ML}/gpt2.safetensors', 'rb'); h = int.from_bytes(raw.read(8), 'little'); head = json.loads(raw.read(h)); mm = np.memmap(f'{ML}/gpt2.safetensors', np.uint8, 'r', 8+h)
    def T(k): e = head[k]; a, b = e['data_offsets']; return np.frombuffer(mm[a:b].tobytes(), np.float32).reshape(e['shape'])
    P = {k: T(k) for k in head if k != '__metadata__' and not k.endswith('.attn.bias')}
    vocab = json.load(open(f'{ML}/vocab.json')); rev = {i: s for s, i in vocab.items()}
    bs = [*range(33, 127), *range(161, 173), *range(174, 256)]; cs = bs[:]; k = 0
    for b in range(256):
        if b not in bs: bs.append(b); cs.append(256+k); k += 1
    dec = {chr(c): b for b, c in zip(bs, cs)}; word = lambda i: bytes(dec[c] for c in rev[i]).decode('utf8', 'replace')
    enc = lambda s: [vocab[('Ġ' if w[0] == ' ' else '')+w.strip()] for w in re.findall(r" ?[\w']+|[.,!?]", s)]    # whole-word tokens only
    ln = lambda x, k: (x-x.mean(-1, keepdims=True))/np.sqrt(x.var(-1, keepdims=True)+1e-5)*P[k+'.weight']+P[k+'.bias']
    def run(ids):
        n = len(ids); x = P['wte.weight'][ids]+P['wpe.weight'][:n]; att = []
        for l in range(12):
            q = f'h.{l}.'; y = ln(x, q+'ln_1')@P[q+'attn.c_attn.weight']+P[q+'attn.c_attn.bias']; Q, K, V = (a.reshape(n, 12, 64).transpose(1, 0, 2) for a in np.split(y, 3, -1)); s = Q@K.transpose(0, 2, 1)/8; s[:, np.triu_indices(n, 1)[0], np.triu_indices(n, 1)[1]] = -1e9; s = np.exp(s-s.max(-1, keepdims=True)); s /= s.sum(-1, keepdims=True); att.append(s[:, -1]); x = x+(s@V).transpose(1, 0, 2).reshape(n, 768)@P[q+'attn.c_proj.weight']+P[q+'attn.c_proj.bias']
            y = ln(x, q+'ln_2')@P[q+'mlp.c_fc.weight']+P[q+'mlp.c_fc.bias']; y = .5*y*(1+np.tanh(np.sqrt(2/np.pi)*(y+.044715*y**3))); x = x+y@P[q+'mlp.c_proj.weight']+P[q+'mlp.c_proj.bias']
        z = ln(x, 'ln_f')[-1]@P['wte.weight'].T; p = np.exp(z-z.max()); return p/p.sum(), np.array(att)
    res = []
    for s in prompts:
        ids = enc(s); st = []
        for _ in range(steps):
            p, a = run(ids); o = np.argsort(-p)[:6]; w = a[4:, :, 1:].mean((0, 1)) if len(ids) > 1 else np.ones(1); st.append(dict(context=[word(i) for i in ids], next=[[word(i), round(float(p[i]), 4)] for i in o], look=[0]+[round(float(q/w.sum()), 3) for q in w])); ids.append(int(o[0]))
        res.append(dict(prompt=s, steps=st)); print(s, '=>', ''.join(word(i) for i in ids)); print('   ', [[(w, round(p, 2)) for w, p in q['next'][:4]] for q in st[:4]])
    return res

if __name__ == '__main__':
    if sys.argv[1] == 'digits': digits()
    else: json.dump(words(sys.argv[2:]), open(f'{ML}/words.json', 'w'))
