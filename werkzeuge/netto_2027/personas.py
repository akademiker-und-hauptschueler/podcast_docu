# Beispielrechnungen für Idee 21 (Netto 2027): Aylin, Lea, Jens.
# Aufruf: python3 personas.py
# Szenarien 2027: A = Steuerreform + Kinderlosenzuschlag 0,9 %, B = nur Steuerreform, C = keins von beiden.
from decimal import Decimal as D, ROUND_HALF_UP
import lst
from lst import fl

r = lambda x: x.quantize(D('0.01'), rounding=ROUND_HALF_UP)  # kaufmännisch runden
BBG = {2026: (D('5812.50'), D(8450)), 2027: (D(6375), D(8850))}  # KV/PV, RV/AV pro Monat


def netto(year, brutto, pv_zuschlag, kinderabschlaege=0, steuerreform=True):
    b = D(brutto)
    kvbbg, rvbbg = BBG[year]
    pv_an = D('0.018') + pv_zuschlag - D('0.0025') * kinderabschlaege
    sv = (r(min(b, rvbbg) * D('0.093')) + r(min(b, rvbbg) * D('0.013'))
          + r(min(b, kvbbg) * D('0.0875')) + r(min(b, kvbbg) * pv_an))
    tarif = year if (year == 2026 or steuerreform) else 2026
    saved = dict(lst.P[tarif])
    lst.P[tarif].update(BBGRV=rvbbg * 12, BBGKV=kvbbg * 12, BBGPV=kvbbg * 12, PVSATZAN=pv_an)
    st, solz, _, _ = lst.jahr(tarif, b * 12)
    lst.P[tarif].clear()
    lst.P[tarif].update(saved)
    lohnsteuer, soli = fl(st / 12, '0.01'), fl(solz / 12, '0.01')
    return b - lohnsteuer - soli - sv, lohnsteuer, sv


mindestlohn = {2026: r(D('13.90') * 38 * 52 / 12), 2027: r(D('14.60') * 38 * 52 / 12)}
faelle = [
    ('Aylin, Mindestlohn 38 h', mindestlohn[2026], mindestlohn[2027], 0, True),
    ('Lea, 4.200 €', 4200, 4200, 0, True),
    ('Lea, 4.200 € + 3 %', 4200, r(D(4200) * D('1.03')), 0, True),
    ('Jens, 7.000 €, zwei Kinder', 7000, 7000, 1, False),
]
for name, b26, b27, abschlaege, kinderlos in faelle:
    z26, z27 = (D('0.006'), D('0.009')) if kinderlos else (D(0), D(0))
    basis = netto(2026, b26, z26, abschlaege)
    print(f'{name}: 2026 brutto {b26} netto {basis[0]} (LSt {basis[1]}, SV {basis[2]})')
    for label, zuschlag, reform in (('A', z27, True), ('B', z26, True), ('C', z26, False)):
        n = netto(2027, b27, zuschlag, abschlaege, reform)
        print(f'  2027 {label}: brutto {b27} netto {n[0]} (LSt {n[1]}, SV {n[2]}) Differenz {n[0] - basis[0]}')
