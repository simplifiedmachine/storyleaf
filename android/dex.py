"""Minimal DEX assembler: enough for a few small classes, no try/catch, no debug info."""
import struct, hashlib, zlib

def uleb(n):
    out = bytearray()
    while True:
        b = n & 0x7f; n >>= 7
        if n: out.append(b | 0x80)
        else: out.append(b); return bytes(out)

def mutf8(s):
    return uleb(len(s)) + s.encode('utf-8') + b'\0'   # ASCII only here

def shorty_char(t):
    return 'L' if t[0] in 'L[' else t

OPS = {
 'return-void':(0x0e,'10x'),'return':(0x0f,'11x'),'return-object':(0x11,'11x'),
 'move-result':(0x0a,'11x'),'move-result-wide':(0x0b,'11x'),'move-result-object':(0x0c,'11x'),
 'const/4':(0x12,'11n'),'const/16':(0x13,'21s'),'const':(0x14,'31i'),'const/high16':(0x15,'21h'),
 'const-string':(0x1a,'21c-s'),'const-class':(0x1c,'21c-t'),'check-cast':(0x1f,'21c-t'),'new-instance':(0x22,'21c-t'),
 'cmp-long':(0x31,'23x'),'if-ne':(0x33,'22t'),'and-int/lit8':(0xdd,'22b'),'if-eqz':(0x38,'21t'),'if-nez':(0x39,'21t'),'if-gtz':(0x3c,'21t'),
 'iget':(0x52,'22c'),'iput':(0x59,'22c'),'iget-object':(0x54,'22c'),'iput-object':(0x5b,'22c'),'sget-object':(0x62,'21c-f'),'sget':(0x60,'21c-f'),'if-le':(0x37,'22t'),'if-gt':(0x36,'22t'),'if-lt':(0x34,'22t'),'new-array':(0x23,'22c-t'),'aput-object':(0x4d,'23x'),
 'invoke-virtual':(0x6e,'35c'),'invoke-super':(0x6f,'35c'),'invoke-direct':(0x70,'35c'),
 'invoke-static':(0x71,'35c'),'invoke-interface':(0x72,'35c'),
 'add-int/2addr':(0xb0,'12x'),'mul-int/lit16':(0xd2,'22s'),'mul-int/lit8':(0xda,'22b'),
}
SIZE = {'10x':1,'11x':1,'11n':1,'12x':1,'21s':2,'21h':2,'21c-s':2,'21c-t':2,'21c-f':2,'21t':2,'22t':2,'22c':2,'22c-t':2,'23x':2,'22s':2,'22b':2,'31i':3,'35c':3}

def parse_method(ref):
    # "Lcls;->name(params)ret"
    cls, rest = ref.split('->')
    name, sig = rest.split('(', 1)
    params_s, ret = sig.split(')')
    params = []; i = 0
    while i < len(params_s):
        c = params_s[i]
        if c == 'L':
            j = params_s.index(';', i); params.append(params_s[i:j+1]); i = j+1
        elif c == '[':
            j = i
            while params_s[j] == '[': j += 1
            if params_s[j] == 'L': j = params_s.index(';', j)
            params.append(params_s[i:j+1]); i = j+1
        else:
            params.append(c); i += 1
    return cls, name, tuple(params), ret

def parse_field(ref):
    cls, rest = ref.split('->')
    name, typ = rest.split(':')
    return cls, name, typ

class Method:
    def __init__(self, ref, flags, locals_=0, code=None, annotated=False):
        self.ref = ref; self.flags = flags; self.locals = locals_; self.code = code; self.annotated = annotated
        self.cls, self.name, self.params, self.ret = parse_method(ref)
        static = bool(flags & 0x8)
        self.ins = (0 if static else 1) + sum(2 if p in 'JD' else 1 for p in self.params)

class ClassDef:
    def __init__(self, name, sup, interfaces=(), fields=(), methods=(), flags=0x1):
        self.name, self.sup, self.interfaces, self.fields, self.methods, self.flags = name, sup, tuple(interfaces), list(fields), list(methods), flags

ANNOT_TYPE = 'Landroid/webkit/JavascriptInterface;'

def build(classes):
    strings, types, protos, fields, methods = set(), set(), set(), set(), set()
    def add_type(t): types.add(t); strings.add(t)
    def add_proto(params, ret):
        sh = shorty_char(ret) + ''.join(shorty_char(p) for p in params)
        strings.add(sh); add_type(ret); [add_type(p) for p in params]
        protos.add((sh, ret, params))
    def add_method(ref):
        c, n, p, r = parse_method(ref); add_type(c); strings.add(n); add_proto(p, r); methods.add((c, n, p, r))
    def add_field(ref):
        c, n, t = parse_field(ref); add_type(c); add_type(t); strings.add(n); fields.add((c, n, t))
    for cd in classes:
        add_type(cd.name); add_type(cd.sup); [add_type(i) for i in cd.interfaces]
        for f in cd.fields: add_field(f[0])
        for m in cd.methods:
            add_method(m.ref)
            if m.annotated: add_type(ANNOT_TYPE)
            for ins in m.code or []:
                op = ins[0]
                if op.startswith(':'): continue
                fmt = OPS[op][1]
                if fmt == '35c': add_method(ins[2])
                elif fmt == '21c-s': strings.add(ins[2])
                elif fmt == '21c-t': add_type(ins[2])
                elif fmt in ('21c-f',): add_field(ins[2])
                elif fmt == '22c': add_field(ins[3])
                elif fmt == '22c-t': add_type(ins[3])
    S = sorted(strings); sidx = {s: i for i, s in enumerate(S)}
    T = sorted(types, key=lambda t: sidx[t]); tidx = {t: i for i, t in enumerate(T)}
    P = sorted(protos, key=lambda p: (tidx[p[1]], [tidx[x] for x in p[2]])); pidx = {(p[1], p[2]): i for i, p in enumerate(P)}
    F = sorted(fields, key=lambda f: (tidx[f[0]], sidx[f[1]], tidx[f[2]])); fidx = {f: i for i, f in enumerate(F)}
    M = sorted(methods, key=lambda m: (tidx[m[0]], sidx[m[1]], pidx[(m[3], m[2])])); midx = {m: i for i, m in enumerate(M)}
    def mi(ref): c, n, p, r = parse_method(ref); return midx[(c, n, p, r)]
    def fi(ref): return fidx[parse_field(ref)]

    def reg(r, m):
        if r[0] == 'p': return m.locals + int(r[1:])
        assert r[0] == 'v'; v = int(r[1:]); assert v < m.locals, (m.ref, r); return v

    def assemble(m):
        pos = {}; pc = 0
        for ins in m.code:
            if ins[0].startswith(':'): pos[ins[0]] = pc; continue
            pc += SIZE[OPS[ins[0]][1]]
        out = []; pc = 0; outs = 0
        for ins in m.code:
            if ins[0].startswith(':'): continue
            op, fmt = OPS[ins[0]]
            if fmt == '10x': out += [op]
            elif fmt == '11x': out += [(reg(ins[1], m) << 8) | op]
            elif fmt == '11n':
                a = reg(ins[1], m); b = ins[2]; assert -8 <= b <= 7 and a < 16
                out += [((b & 0xf) << 12) | (a << 8) | op]
            elif fmt == '12x':
                a, b = reg(ins[1], m), reg(ins[2], m); assert a < 16 and b < 16
                out += [(b << 12) | (a << 8) | op]
            elif fmt == '21s':
                assert -32768 <= ins[2] <= 32767; out += [(reg(ins[1], m) << 8) | op, ins[2] & 0xffff]
            elif fmt == '21h':
                v = ins[2] & 0xffffffff; assert v & 0xffff == 0; out += [(reg(ins[1], m) << 8) | op, v >> 16]
            elif fmt == '21c-s': out += [(reg(ins[1], m) << 8) | op, sidx[ins[2]]]
            elif fmt == '21c-t': out += [(reg(ins[1], m) << 8) | op, tidx[ins[2]]]
            elif fmt == '21c-f': out += [(reg(ins[1], m) << 8) | op, fi(ins[2])]
            elif fmt == '31i':
                v = ins[2] & 0xffffffff; out += [(reg(ins[1], m) << 8) | op, v & 0xffff, v >> 16]
            elif fmt == '21t':
                off = pos[ins[2]] - pc; assert -32768 <= off <= 32767 and off != 0
                out += [(reg(ins[1], m) << 8) | op, off & 0xffff]
            elif fmt == '22t':
                a, b = reg(ins[1], m), reg(ins[2], m); off = pos[ins[3]] - pc; assert a < 16 and b < 16 and -32768 <= off <= 32767 and off != 0
                out += [(b << 12) | (a << 8) | op, off & 0xffff]
            elif fmt == '22c':
                a, b = reg(ins[1], m), reg(ins[2], m); assert a < 16 and b < 16
                out += [(b << 12) | (a << 8) | op, fi(ins[3])]
            elif fmt == '22c-t':
                a, b = reg(ins[1], m), reg(ins[2], m); assert a < 16 and b < 16
                out += [(b << 12) | (a << 8) | op, tidx[ins[3]]]
            elif fmt == '23x':
                out += [(reg(ins[1], m) << 8) | op, (reg(ins[3], m) << 8) | reg(ins[2], m)]
            elif fmt == '22s':
                a, b = reg(ins[1], m), reg(ins[2], m); assert a < 16 and b < 16
                out += [(b << 12) | (a << 8) | op, ins[3] & 0xffff]
            elif fmt == '22b':
                assert -128 <= ins[3] <= 127
                out += [(reg(ins[1], m) << 8) | op, ((ins[3] & 0xff) << 8) | reg(ins[2], m)]
            elif fmt == '35c':
                regs = [reg(r, m) for r in ins[1]]; assert len(regs) <= 5 and all(r < 16 for r in regs)
                # arg word count must match the method's signature
                c, n, p, r = parse_method(ins[2])
                need = (0 if op == 0x71 else 1) + sum(2 if x in 'JD' else 1 for x in p)
                assert need == len(regs), (m.ref, ins)
                outs = max(outs, len(regs))
                rr = regs + [0] * (5 - len(regs))
                out += [(len(regs) << 12) | ((rr[4] if len(regs) == 5 else 0) << 8) | op, mi(ins[2]),
                        (rr[3] << 12) | (rr[2] << 8) | (rr[1] << 4) | rr[0]]
            pc += SIZE[fmt]
        assert len(out) == pc
        return out, outs

    # ---- layout ----
    n = lambda x: len(x)
    off = 0x70
    string_ids_off = off; off += 4 * n(S)
    type_ids_off = off; off += 4 * n(T)
    proto_ids_off = off; off += 12 * n(P)
    field_ids_off = off; off += 8 * n(F)
    method_ids_off = off; off += 8 * n(M)
    class_defs_off = off; off += 32 * n(classes)
    data_off = off
    data = bytearray()
    def here(): return data_off + len(data)
    def align(a):
        while here() % a: data.append(0)
    sections = []  # (type, count, offset)

    # code items
    align(4); code_start = here(); code_off = {}; ncode = 0
    for cd in classes:
        for m in cd.methods:
            if m.code is None: continue
            align(4); insns, outs = assemble(m)
            code_off[m.ref] = here()
            data += struct.pack('<HHHHII', m.locals + m.ins, m.ins, outs, 0, 0, len(insns))
            data += struct.pack('<%dH' % len(insns), *insns); ncode += 1
    sections.append((0x2001, ncode, code_start))

    # type lists
    tlists = []
    for p in P:
        if p[2] and p[2] not in tlists: tlists.append(p[2])
    for cd in classes:
        if cd.interfaces and cd.interfaces not in tlists: tlists.append(cd.interfaces)
    align(4); tl_start = here(); tl_off = {}
    for tl in tlists:
        align(4); tl_off[tl] = here()
        data += struct.pack('<I', len(tl)) + struct.pack('<%dH' % len(tl), *[tidx[t] for t in tl])
    if tlists: sections.append((0x1001, len(tlists), tl_start))

    # string data
    sd_start = here(); sd_off = []
    for s in S: sd_off.append(here()); data += mutf8(s)
    sections.append((0x2002, n(S), sd_start))

    # annotations
    any_ann = any(m.annotated for cd in classes for m in cd.methods)
    if any_ann:
        ai_off = here(); data += bytes([1]) + uleb(tidx[ANNOT_TYPE]) + uleb(0)
        sections.append((0x2004, 1, ai_off))
        align(4); as_off = here(); data += struct.pack('<II', 1, ai_off)
        sections.append((0x1003, 1, as_off))
        align(4); ad_start = here(); ad_off = {}; nad = 0
        for cd in classes:
            ms = sorted([mi(m.ref) for m in cd.methods if m.annotated])
            if not ms: continue
            align(4); ad_off[cd.name] = here(); nad += 1
            data += struct.pack('<IIII', 0, 0, len(ms), 0)
            for x in ms: data += struct.pack('<II', x, as_off)
        sections.append((0x2006, nad, ad_start))
    else:
        ad_off = {}

    # class data
    cdata_start = here(); cdata_off = {}
    for cd in classes:
        cdata_off[cd.name] = here()
        inst = sorted([(fi(f[0]), f[1]) for f in cd.fields])
        direct = sorted([(mi(m.ref), m) for m in cd.methods if (m.flags & 0x8) or (m.flags & 0x10000) or (m.flags & 0x2)], key=lambda x: x[0])
        virt = sorted([(mi(m.ref), m) for m in cd.methods if not ((m.flags & 0x8) or (m.flags & 0x10000) or (m.flags & 0x2))], key=lambda x: x[0])
        data += uleb(0) + uleb(len(inst)) + uleb(len(direct)) + uleb(len(virt))
        prev = 0
        for i, (idx, fl) in enumerate(inst):
            data += uleb(idx - prev if i else idx) + uleb(fl); prev = idx
        for lst in (direct, virt):
            prev = 0
            for i, (idx, m) in enumerate(lst):
                data += uleb(idx - prev if i else idx) + uleb(m.flags) + uleb(code_off.get(m.ref, 0)); prev = idx
    sections.append((0x2000, n(classes), cdata_start))

    # map list
    align(4); map_off = here()
    allsec = [(0x0000, 1, 0), (0x0001, n(S), string_ids_off), (0x0002, n(T), type_ids_off), (0x0003, n(P), proto_ids_off)]
    if F: allsec.append((0x0004, n(F), field_ids_off))
    allsec += [(0x0005, n(M), method_ids_off), (0x0006, n(classes), class_defs_off)] + sections + [(0x1000, 1, map_off)]
    allsec.sort(key=lambda x: x[2])
    data += struct.pack('<I', len(allsec))
    for t, c, o in allsec: data += struct.pack('<HHII', t, 0, c, o)
    align(4)

    # ---- id sections ----
    ids = bytearray()
    for i in range(n(S)): ids += struct.pack('<I', sd_off[i])
    for t in T: ids += struct.pack('<I', sidx[t])
    for p in P: ids += struct.pack('<III', sidx[p[0]], tidx[p[1]], tl_off[p[2]] if p[2] else 0)
    for f in F: ids += struct.pack('<HHI', tidx[f[0]], tidx[f[2]], sidx[f[1]])
    for m in M: ids += struct.pack('<HHI', tidx[m[0]], pidx[(m[3], m[2])], sidx[m[1]])
    for cd in classes:
        ids += struct.pack('<IIIIIIII', tidx[cd.name], cd.flags, tidx[cd.sup],
                           tl_off[cd.interfaces] if cd.interfaces else 0, 0xffffffff,
                           ad_off.get(cd.name, 0), cdata_off[cd.name], 0)
    assert 0x70 + len(ids) == data_off
    file_size = data_off + len(data)
    hdr = bytearray(b'dex\n035\0') + bytes(24)
    hdr += struct.pack('<IIIIII', file_size, 0x70, 0x12345678, 0, 0, map_off)
    hdr += struct.pack('<II', n(S), string_ids_off) + struct.pack('<II', n(T), type_ids_off)
    hdr += struct.pack('<II', n(P), proto_ids_off) + struct.pack('<II', n(F), field_ids_off if F else 0)
    hdr += struct.pack('<II', n(M), method_ids_off) + struct.pack('<II', n(classes), class_defs_off)
    hdr += struct.pack('<II', len(data), data_off)
    assert len(hdr) == 0x70
    dex = bytearray(hdr + ids + data)
    dex[12:32] = hashlib.sha1(dex[32:]).digest()
    dex[8:12] = struct.pack('<I', zlib.adler32(bytes(dex[12:])) & 0xffffffff)
    return bytes(dex), dict(strings=S, types=T, protos=P, fields=F, methods=M)
