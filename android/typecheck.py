"""Static register-type checker for build.py's hand-written DEX code.
Catches primitive/reference mix-ups, uninitialized registers and wrong arg types — the errors
that make ART reject a class with VerifyError at launch."""
import sys, os, re
sys.argv = ['x']
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import importlib.util
spec = importlib.util.spec_from_file_location('b', os.path.join(here, 'build.py')); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
from dex import parse_method, parse_field, OPS
PRIM = set('ZBSCIJFD')
def cat(t): return 'P' if t in PRIM else 'R'
errors = []
def check(cls, m):
    if not m.code: return
    nloc = m.locals; regs = {}
    static = bool(m.flags & 0x8)
    pi = 0
    if not static: regs[f'p{pi}'] = ('R', cls.name); pi += 1
    for p in m.params:
        regs[f'p{pi}'] = (cat(p), p)
        if p in 'JD': regs[f'p{pi+1}'] = ('P', p + '-hi')
        pi += 1 + (1 if p in 'JD' else 0)
    labels = {}; code = m.code
    for i, ins in enumerate(code):
        if ins[0].startswith(':'): labels[ins[0]] = i
    def key(r):
        if r.startswith('p'): return r
        return r
    # worklist dataflow over instruction indices
    states = {0: dict(regs)}; work = [0]; seen = {}
    def merge(i, st):
        if i not in states: states[i] = dict(st); work.append(i); return
        old = states[i]; new = {}
        for r in set(old) | set(st):
            a, b = old.get(r), st.get(r)
            if a is None or b is None: new[r] = None
            elif a == b: new[r] = a
            elif a[0] == b[0]: new[r] = (a[0], 'merged')
            elif 'Z0' in (a[0], b[0]): new[r] = a if b[0] == 'Z0' else b
            else: new[r] = ('X', 'conflict')
        new = {k: v for k, v in new.items() if v is not None}
        if new != old: states[i] = new; work.append(i)
    def need(st, r, c, where):
        v = st.get(r)
        if v is None: errors.append(f'{m.ref} {where}: {r} uninitialized'); return
        if v[0] == 'Z0': return
        if v[0] != c: errors.append(f'{m.ref} {where}: {r} is {v} but needs {"primitive" if c=="P" else "reference"}')
    while work:
        i = work.pop(); st = dict(states[i]); last_ret = None
        while i < len(code):
            ins = code[i]; op = ins[0]; where = f'#{i} {op}'
            if op.startswith(':'):
                i += 1
                if i < len(code) and i not in states: pass
                continue
            if op == 'return-void': break
            if op == 'return': need(st, ins[1], 'P', where); break
            if op == 'return-object': need(st, ins[1], 'R', where); break
            if op in ('const/4', 'const/16', 'const', 'const/high16'):
                st[ins[1]] = ('Z0', 0) if ins[2] == 0 else ('P', 'I')
            elif op == 'const-string': st[ins[1]] = ('R', 'Ljava/lang/String;')
            elif op == 'const-class': st[ins[1]] = ('R', 'Ljava/lang/Class;')
            elif op == 'new-instance': st[ins[1]] = ('R', ins[2])
            elif op == 'check-cast': need(st, ins[1], 'R', where); st[ins[1]] = ('R', ins[2])
            elif op == 'new-array': need(st, ins[2], 'P', where); st[ins[1]] = ('R', ins[3])
            elif op == 'aput-object': need(st, ins[1], 'R', where); need(st, ins[2], 'R', where); need(st, ins[3], 'P', where)
            elif op in ('iget', 'iget-object'):
                need(st, ins[2], 'R', where); _, _, t = parse_field(ins[3]); st[ins[1]] = (cat(t), t)
            elif op in ('iput', 'iput-object'):
                need(st, ins[2], 'R', where); _, _, t = parse_field(ins[3]); need(st, ins[1], cat(t), where)
            elif op in ('sget', 'sget-object'):
                _, _, t = parse_field(ins[2]); st[ins[1]] = (cat(t), t)
            elif op.startswith('invoke-'):
                c, n, params, ret = parse_method(ins[2]); args = list(ins[1])
                exp = [] if op == 'invoke-static' else ['R']
                for p in params: exp += [cat(p)] + (['P'] if p in 'JD' else [])
                if len(args) != len(exp): errors.append(f'{m.ref} {where}: {len(args)} args, expected {len(exp)} for {ins[2]}')
                for r, e in zip(args, exp): need(st, r, e, where + ' ' + ins[2].split('->')[1])
                last_ret = ret
            elif op in ('move-result', 'move-result-wide'):
                if last_ret is None or cat(last_ret) != 'P' or last_ret == 'V': errors.append(f'{m.ref} {where}: move-result after {last_ret}')
                st[ins[1]] = ('P', last_ret)
                if op == 'move-result-wide': st['v%d' % (int(ins[1][1:]) + 1)] = ('P', 'hi')
            elif op == 'move-result-object':
                if last_ret is None or cat(last_ret) != 'R': errors.append(f'{m.ref} {where}: move-result-object after {last_ret}')
                st[ins[1]] = ('R', last_ret)
            elif op in ('add-int/2addr',): need(st, ins[1], 'P', where); need(st, ins[2], 'P', where)
            elif op in ('mul-int/lit8', 'mul-int/lit16', 'and-int/lit8'): need(st, ins[2], 'P', where); st[ins[1]] = ('P', 'I')
            elif op == 'cmp-long': need(st, ins[2], 'P', where); need(st, ins[3], 'P', where); st[ins[1]] = ('P', 'I')
            elif op in ('if-eqz', 'if-nez', 'if-gtz'):
                v = st.get(ins[1]); 
                if v is None: errors.append(f'{m.ref} {where}: {ins[1]} uninitialized')
                merge(labels[ins[2]], st)
            elif op in ('if-ne', 'if-lt', 'if-le', 'if-gt'):
                need(st, ins[1], 'P', where); need(st, ins[2], 'P', where); merge(labels[ins[3]], st)
            else: errors.append(f'{m.ref}: unhandled op {op}')
            i += 1
            if i < len(code) and code[i][0].startswith(':'):
                merge(i, st); break
for cd in [B.main, B.bridge, B.alarm, B.ui, B.aw, B.pr, B.bk]:
    for m in cd.methods: check(cd, m)
print('\n'.join(sorted(set(errors))) or 'typecheck OK: no register type errors')
