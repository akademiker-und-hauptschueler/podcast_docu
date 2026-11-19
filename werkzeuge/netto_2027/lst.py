# Nachbau des BMF-PAP für Idee 21 (Netto 2027). Re-implementation of BMF PAP 2026 (final) / 2027 (Entwurf 8.10.2026), simplified:
# StKl I, gesetzlich versichert (KRV=0, ALV=0, PKV=0), keine Versorgungsbezüge, kein Freibetrag, keine Kirche, ZKF=0.
from decimal import Decimal as D, ROUND_DOWN, ROUND_UP
def fl(x, q='1'): return x.quantize(D(q), rounding=ROUND_DOWN)
def up(x, q='1'): return x.quantize(D(q), rounding=ROUND_UP)

P = {
 2026: dict(BBGRV=D(101400), BBGKV=D(69750), BBGPV=D(69750), PVZ=D('0.006'), GFB=12348, ANP=D(1230), SOLZFREI=D(20350)),
 2027: dict(BBGRV=D(106200), BBGKV=D(76500), BBGPV=D(76500), PVZ=D('0.009'), GFB=12564, ANP=D(1430), SOLZFREI=D(20350)),
}
def uptab(year, X):
    X = int(X)
    if year == 2026:
        if X < 12349: return D(0)
        if X < 17800: y=(D(X)-12348)/10000; st=(D('914.51')*y+1400)*y
        elif X < 69879: z=(D(X)-17799)/10000; st=(D('173.10')*z+2397)*z+D('1034.87')
        elif X < 277826: st=D(X)*D('0.42')-D('11135.63')
        else: st=D(X)*D('0.45')-D('19470.38')
    else:
        if X < 12565: return D(0)
        if X < 17800: y=(D(X)-12564)/10000; st=(D('952.24')*y+1400)*y
        elif X < 70601: z=(D(X)-17799)/10000; st=(D('170.74')*z+2397)*z+D('993.86')
        elif X < 250000: st=D(X)*D('0.42')-D('11241.73')
        elif X < 280000: st=D(X)*D('0.45')-D('18741.70')
        else: st=D(X)*D('0.47')-D('24341.68')
    return fl(st)

def jahr(year, zre4j, kvz=D('2.9'), childless=True):
    p = P[year]
    RVSATZAN=D('0.093'); AVSATZAN=D('0.013'); KVSATZAN=kvz/2/100+D('0.07')
    PVSATZAN=p.get('PVSATZAN', D('0.018') + (p['PVZ'] if childless else 0))
    ZRE4VP = zre4j
    # UPEVP
    VSPR = fl(min(ZRE4VP,p['BBGRV'])*RVSATZAN, '0.01')
    VSPKV = fl(min(ZRE4VP,p['BBGKV'])*KVSATZAN, '0.01')
    VSPPV = fl(min(ZRE4VP,p['BBGPV'])*PVSATZAN, '0.01')
    VSPKVPV = VSPKV+VSPPV
    VSP = up(VSPKVPV+VSPR)
    VSPALV = fl(AVSATZAN*min(ZRE4VP,p['BBGRV']),'0.01')
    VSPHB = min(VSPALV+VSPKVPV, D(1900))
    VSPN = up(VSPR+VSPHB)
    if VSPN > VSP: VSP = VSPN
    ZTABFB = p['ANP'] + 36
    ZVE = zre4j - ZTABFB - VSP
    if ZVE < 1: ZVE = D(0)
    X = fl(ZVE)
    ST = uptab(year, X)
    # Soli
    SOLZ = D(0)
    if ST > p['SOLZFREI']:
        solzj = fl(ST*D('5.5')/100,'0.01'); solzmin=(ST-p['SOLZFREI'])*D('11.9')/100
        SOLZ = min(solzj, solzmin)
    return ST, fl(SOLZ,'0.01'), VSP, ZVE

def monat(year, brutto_m, kvz=D('2.9'), childless=True):
    st, solz, vsp, zve = jahr(year, D(brutto_m)*12, kvz, childless)
    return fl(st/12,'0.01'), fl(solz/12,'0.01'), vsp, zve

if __name__ == '__main__':
    import sys
    # validate against Prüftabelle StKl I (annual)
    for year in (2026, 2027):
        print(year, [int(jahr(year, D(b))[0]) for b in (17500,20000,30000,50000,70000,100000,110000)])
