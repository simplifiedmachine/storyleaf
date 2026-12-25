"""Independent read-back of the generated dex, manifest and arsc: decodes raw bytes and prints them."""
import struct, sys, zlib, hashlib

def uleb(b, i):
    r = s = 0
    while True:
        x = b[i]; i += 1; r |= (x & 0x7f) << s; s += 7
        if not x & 0x80: return r, i

def dex(path):
    b = open(path, 'rb').read()
    assert b[:8] == b'dex\n035\0'
    assert struct.unpack_from('<I', b, 8)[0] == zlib.adler32(b[12:]) & 0xffffffff, 'checksum'
    assert b[12:32] == hashlib.sha1(b[32:]).digest(), 'sha1'
    (fs, hs, endian, ls, lo, mo, sn, so, tn, to, pn, po, fn, fo, mn, moff, cn, co, dsz, doff) = struct.unpack_from('<20I', b, 32)
    assert fs == len(b) and hs == 0x70 and endian == 0x12345678
    assert dsz % 4 == 0 and doff + dsz == fs, (dsz, doff, fs)
    def string(i):
        o = struct.unpack_from('<I', b, so + 4 * i)[0]; n, o = uleb(b, o); return b[o:b.index(0, o)].decode()
    S = [string(i) for i in range(sn)]
    assert S == sorted(S), 'strings unsorted'
    T = [S[struct.unpack_from('<I', b, to + 4 * i)[0]] for i in range(tn)]
    tsi = [struct.unpack_from('<I', b, to + 4 * i)[0] for i in range(tn)]; assert tsi == sorted(tsi)
    def tl(o):
        if not o: return []
        n = struct.unpack_from('<I', b, o)[0]; return [T[x] for x in struct.unpack_from('<%dH' % n, b, o + 4)]
    P = []
    for i in range(pn):
        sh, rt, po_ = struct.unpack_from('<III', b, po + 12 * i); ps = tl(po_)
        P.append('(' + ''.join(ps) + ')' + T[rt])
        short = ''.join('L' if t[0] in 'L[' else t for t in [T[rt]] + ps)
        assert S[sh] == short, (S[sh], short)
    F = []
    for i in range(fn):
        c, t, n = struct.unpack_from('<HHI', b, fo + 8 * i); F.append('%s->%s:%s' % (T[c], S[n], T[t]))
    M = []; keys = []
    for i in range(mn):
        c, p, n = struct.unpack_from('<HHI', b, moff + 8 * i); M.append('%s->%s%s' % (T[c], S[n], P[p])); keys.append((c, n, p))
    assert keys == sorted(keys), 'methods unsorted'
    # map
    cnt = struct.unpack_from('<I', b, mo)[0]; last = -1
    for i in range(cnt):
        t, _, c, o = struct.unpack_from('<HHII', b, mo + 4 + 12 * i); assert o > last; last = o
    names = {0x0e:'return-void',0x0f:'return',0x11:'return-object',0x0a:'move-result',0x0b:'move-result-wide',0x0c:'move-result-object',
             0x12:'const/4',0x13:'const/16',0x14:'const',0x15:'const/high16',0x1a:'const-string',0x1c:'const-class',0x1f:'check-cast',
             0x22:'new-instance',0x31:'cmp-long',0x33:'if-ne',0xdd:'and-int/lit8',0x38:'if-eqz',0x39:'if-nez',0x3c:'if-gtz',0x52:'iget',0x59:'iput',0x54:'iget-object',0x5b:'iput-object',
             0x62:'sget-object',0x6e:'invoke-virtual',0x6f:'invoke-super',0x70:'invoke-direct',0x71:'invoke-static',0x72:'invoke-interface',
             0xb0:'add-int/2addr',0xd2:'mul-int/lit16',0xda:'mul-int/lit8',0x60:'sget',0x37:'if-le',0x36:'if-gt',0x34:'if-lt',0x23:'new-array',0x4d:'aput-object'}
    for ci in range(cn):
        cls, fl, sup, io, sf, ao, cdo, sv = struct.unpack_from('<8I', b, co + 32 * ci)
        print('.class %s extends %s implements %s' % (T[cls], T[sup], tl(io)))
        if ao:
            ca, fsz, msz, psz = struct.unpack_from('<4I', b, ao)
            for k in range(msz):
                mi, aso = struct.unpack_from('<II', b, ao + 16 + 8 * k)
                n = struct.unpack_from('<I', b, aso)[0]; aio = struct.unpack_from('<I', b, aso + 4)[0]
                vis = b[aio]; ty, _ = uleb(b, aio + 1)
                print('   @%s(vis=%d) on %s' % (T[ty], vis, M[mi].split('->')[1]))
        i = cdo
        sfc, i = uleb(b, i); ifc, i = uleb(b, i); dmc, i = uleb(b, i); vmc, i = uleb(b, i)
        idx = 0
        for k in range(sfc + ifc):
            d, i = uleb(b, i); f, i = uleb(b, i); idx = d if k == 0 else idx + d; print('  .field %s flags=%x' % (F[idx], f))
        for cnt_ in (dmc, vmc):
            idx = 0
            for k in range(cnt_):
                d, i = uleb(b, i); f, i = uleb(b, i); code, i = uleb(b, i); idx = d if k == 0 else idx + d
                regs, ins, outs, tries, dbg, isz = struct.unpack_from('<HHHHII', b, code)
                print('  .method %s flags=%x regs=%d ins=%d outs=%d' % (M[idx], f, regs, ins, outs))
                u = struct.unpack_from('<%dH' % isz, b, code + 16); pc = 0
                while pc < isz:
                    w = u[pc]; op = w & 0xff; n = names[op]; a = w >> 8
                    if op in (0x6e, 0x6f, 0x70, 0x71, 0x72):
                        A = a >> 4; G = a & 0xf; m = u[pc + 1]; r = u[pc + 2]
                        rr = [r & 0xf, (r >> 4) & 0xf, (r >> 8) & 0xf, r >> 12, G][:A]
                        print('    %3d %s {%s} %s' % (pc, n, ','.join('v%d' % x for x in rr), M[m])); pc += 3
                    elif op in (0x0e,): print('    %3d %s' % (pc, n)); pc += 1
                    elif op in (0x0f, 0x11, 0x0a, 0x0b, 0x0c): print('    %3d %s v%d' % (pc, n, a)); pc += 1
                    elif op == 0x12: v = a >> 4; v = v - 16 if v > 7 else v; print('    %3d %s v%d, %d' % (pc, n, a & 0xf, v)); pc += 1
                    elif op == 0xb0: print('    %3d %s v%d, v%d' % (pc, n, a & 0xf, a >> 4)); pc += 1
                    elif op == 0x13: v = u[pc+1]; v = v - 65536 if v > 32767 else v; print('    %3d %s v%d, %d' % (pc, n, a, v)); pc += 2
                    elif op == 0x15: print('    %3d %s v%d, 0x%x' % (pc, n, a, u[pc+1] << 16)); pc += 2
                    elif op == 0x14: print('    %3d %s v%d, 0x%x' % (pc, n, a, u[pc+1] | (u[pc+2] << 16))); pc += 3
                    elif op == 0x1a: print('    %3d %s v%d, "%s"' % (pc, n, a, S[u[pc+1]])); pc += 2
                    elif op in (0x1c, 0x1f, 0x22): print('    %3d %s v%d, %s' % (pc, n, a, T[u[pc+1]])); pc += 2
                    elif op == 0x60: print('    %3d %s v%d, %s' % (pc, n, a, F[u[pc+1]])); pc += 2
                    elif op == 0x23: print('    %3d %s v%d, v%d, %s' % (pc, n, a & 0xf, a >> 4, T[u[pc+1]])); pc += 2
                    elif op == 0x4d: print('    %3d %s v%d, v%d, v%d' % (pc, n, a, u[pc+1] & 0xff, u[pc+1] >> 8)); pc += 2
                    elif op in (0x34,0x36,0x37): o = u[pc+1]; o = o - 65536 if o > 32767 else o; print('    %3d %s v%d, v%d, ->%d' % (pc, n, a & 0xf, a >> 4, pc + o)); pc += 2
                    elif op == 0x62: print('    %3d %s v%d, %s' % (pc, n, a, F[u[pc+1]])); pc += 2
                    elif op in (0x54, 0x5b, 0x52, 0x59): print('    %3d %s v%d, v%d, %s' % (pc, n, a & 0xf, a >> 4, F[u[pc+1]])); pc += 2
                    elif op in (0x38, 0x39, 0x3c): o = u[pc+1]; o = o - 65536 if o > 32767 else o; print('    %3d %s v%d, ->%d' % (pc, n, a, pc + o)); pc += 2
                    elif op == 0x31: print('    %3d %s v%d, v%d, v%d' % (pc, n, a, u[pc+1] & 0xff, u[pc+1] >> 8)); pc += 2
                    elif op == 0xd2: print('    %3d %s v%d, v%d, %d' % (pc, n, a & 0xf, a >> 4, u[pc+1])); pc += 2
                    elif op == 0x33: o = u[pc+1]; o = o - 65536 if o > 32767 else o; print('    %3d %s v%d, v%d, ->%d' % (pc, n, a & 0xf, a >> 4, pc + o)); pc += 2
                    elif op in (0xda, 0xdd): print('    %3d %s v%d, v%d, %d' % (pc, n, a, u[pc+1] & 0xff, u[pc+1] >> 8)); pc += 2
                    else: raise Exception('op %x' % op)

def pool(b, o):
    t, hs, sz, n, sc, fl, ss, st = struct.unpack_from('<HHIIIIII', b, o); assert t == 1
    out = []
    for i in range(n):
        so = struct.unpack_from('<I', b, o + hs + 4 * i)[0] + o + ss
        if fl & 0x100:
            raise Exception('utf8')
        ln = struct.unpack_from('<H', b, so)[0]; out.append(b[so + 2: so + 2 + 2 * ln].decode('utf-16-le'))
    return out, sz

def axml(path):
    b = open(path, 'rb').read()
    t, hs, sz = struct.unpack_from('<HHI', b, 0); assert t == 3 and sz == len(b)
    S, psz = pool(b, 8); o = 8 + psz
    t, hs, sz = struct.unpack_from('<HHI', b, o); assert t == 0x180
    ids = struct.unpack_from('<%dI' % ((sz - 8) // 4), b, o + 8); o += sz
    depth = 0
    while o < len(b):
        t, hs, sz = struct.unpack_from('<HHI', b, o)
        if t == 0x102:
            ns, nm, ast, asz, ac = struct.unpack_from('<IIHHH', b, o + 16)
            attrs = []
            for k in range(ac):
                ans, an, raw, vs, r0, dt, data = struct.unpack_from('<IIIHBBI', b, o + 16 + ast + asz * k)
                rid = ids[an] if an < len(ids) else 0
                v = S[data] if dt == 3 else ('@0x%08x' % data if dt == 1 else ('true' if dt == 0x12 and data else ('false' if dt == 0x12 else hex(data) if dt == 0x11 else data)))
                attrs.append('%s%s[%x]=%s' % ('android:' if ans != 0xffffffff else '', S[an], rid, v))
            print('  ' * depth + '<' + S[nm] + ' ' + ' '.join(attrs) + '>'); depth += 1
        elif t == 0x103: depth -= 1
        o += sz

def arsc(path):
    b = open(path, 'rb').read()
    t, hs, sz, pc = struct.unpack_from('<HHII', b, 0); assert t == 2 and sz == len(b)
    g, gsz = pool(b, 12); o = 12 + gsz
    t, hs, sz, pid = struct.unpack_from('<HHII', b, o); assert t == 0x200
    name = b[o + 12:o + 268].decode('utf-16-le').rstrip('\0')
    ts, lpt, ks, lpk, tio = struct.unpack_from('<5I', b, o + 268)
    types, _ = pool(b, o + ts); keys, _ = pool(b, o + ks)
    p = o + hs
    while p < o + sz:
        t, h, csz = struct.unpack_from('<HHI', b, p)
        if t == 0x201:
            tid, fl, rs, ec, es = struct.unpack_from('<BBHII', b, p + 8)
            cfgsz, = struct.unpack_from('<I', b, p + 20); dens, = struct.unpack_from('<H', b, p + 20 + 14)
            eo = struct.unpack_from('<I', b, p + h)[0]
            esz, efl, key = struct.unpack_from('<HHI', b, p + es + eo)
            vsz, r0, dt, data = struct.unpack_from('<HBBI', b, p + es + eo + esz)
            print('res 0x%02x%02x%04x %s/%s density=0x%x -> %s' % (pid, tid, 0, types[tid - 1], keys[key], dens, g[data]))
        p += csz
    print('package', name)

if __name__ == '__main__':
    dex('/tmp/classes.dex'); axml('/tmp/AndroidManifest.xml'); arsc('/tmp/resources.arsc')
