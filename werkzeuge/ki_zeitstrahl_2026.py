# Zeitstrahl "KI-Jahr 2026" für Idee 23 (Nachfolger des Mermaid-Zeitstrahls aus Folge 13).
# Aufruf: python3 werkzeuge/ki_zeitstrahl_2026.py   -> schreibt ideen/23_ki_zeitstrahl_2026.svg
# Neues Ereignis: Zeile in LANES ergänzen. Überlappende Beschriftungen weichen automatisch aus.
# Art: m = geschlossenes Modell, o = offenes Modell, a = Agent/Harness, e = sonstiges Ereignis. "!" = Wendepunkt.
from datetime import date
from html import escape
from pathlib import Path

LANES = [
    ('OpenClaw', [
        ('01-29', 'a!', 'Name „OpenClaw“'), ('02-14', 'e', 'Gründer geht zu OpenAI'),
        ('07-08', 'e', 'Stiftung'), ('08-30', 'a', 'OpenClaw 2.0')]),
    ('OpenAI', [
        ('02-02', 'a', 'Codex-App'), ('03-24', 'e', 'Aus für Sora'), ('04-23', 'm', 'GPT-5.5'),
        ('07-21', 'e!', 'Hugging-Face-Vorfall'), ('09-03', 'm', 'GPT-6'), ('09-29', 'a!', 'Dots'),
        ('12-11', 'm', 'GPT-6.3'), ('12-14', 'a', 'Skydive')]),
    ('Anthropic', [
        ('01-12', 'a', 'Cowork'), ('02-05', 'm', 'Opus 4.6'), ('04-07', 'm!', 'Mythos (zurückgehalten)'),
        ('06-09', 'm', 'Fable 5'), ('06-12', 'e!', 'US-Sperre bis 1.7.'), ('09-22', 'm', 'Opus 5.5'),
        ('11-19', 'e', 'Börsengang'), ('12-10', 'a', 'Duet')]),
    ('Google', [
        ('02-19', 'm', 'Gemini 3.1 Pro'), ('04-02', 'o', 'Gemma 4'), ('05-19', 'a', 'Gemini Spark'),
        ('10-13', 'm', 'Gemini 4 Argon'), ('12-18', 'm', 'Gemini Helium')]),
    ('Meta · xAI', [
        ('02-02', 'e', 'SpaceX kauft xAI'), ('04-08', 'm', 'Muse Spark'), ('06-12', 'e', 'SpaceX-Börsengang'),
        ('08-10', 'o', 'Muse Glimmer'), ('09-21', 'm', 'Grok 4.7'), ('10-15', 'o', 'Muse Spark Open')]),
    ('Apple · Microsoft\nNvidia · Amazon', [
        ('01-12', 'e', 'Apple setzt auf Gemini'), ('06-02', 'm', 'Microsoft MAI'),
        ('09-02', 'e', 'Nvidia will Hugging Face'), ('09-14', 'a', 'Siri AI (Beta)'), ('12-01', 'o', 'Amazon Ergo')]),
    ('DeepSeek', [
        ('04-24', 'o!', 'DeepSeek V4'), ('08-13', 'a!', 'DeepSeek Harness'), ('09-10', 'o', 'V4.1 Flash'),
        ('12-14', 'o', 'V4.1-Update')]),
    ('Weitere aus China', [
        ('02-12', 'o', 'GLM-5'), ('07-27', 'o!', 'Kimi K3'), ('11-02', 'o', 'Kimi K3.1 Pro'), ('12-04', 'o', 'Qwen4')]),
    ('Europa', [
        ('03-16', 'o', 'Mistral Small 4'), ('04-24', 'e', 'Cohere will Aleph Alpha'),
        ('09-08', 'e', 'Mistral: 3 Mrd. €'), ('10-29', 'o', 'Mistral Large 4'), ('12-17', 'o!', 'Mistral 5')]),
    ('Regeln & Risiken', [
        ('02-05', 'e', 'Unsichere Agenten-Skills'), ('07-27', 'e!', 'EU verschiebt Hochrisiko-Regeln'),
        ('08-02', 'e', 'Kennzeichnungspflicht')]),
]
AKTE = [('01-01', '04-01', '1 · Agenten für alle'), ('04-01', '07-25', '2 · Zu mächtig?'),
        ('07-25', '09-25', '3 · Die offene Welle'), ('09-25', '12-31', '4 · Assistenten legen von selbst los')]
MONATE = 'Jan Feb Mär Apr Mai Jun Jul Aug Sep Okt Nov Dez'.split()

W, LEFT, RIGHT, TOP, ROW, PAD = 1920, 236, 150, 218, 27, 13
BG, GRID, INK, MUTED = '#1A1A1A', '#333333', '#FFFFFF', '#B8B8B8'
COLOR = {'m': '#3987e5', 'o': '#199e70', 'a': '#d95926', 'e': '#9A9A9A'}
LEGENDE = [('m', 'Modell, geschlossen'), ('o', 'Modell mit offenen Gewichten'),
           ('a', 'Agent oder Harness'), ('e', 'Sonstiges Ereignis')]
JAHR = date(2026, 1, 1)


def x(md):
    m, d = map(int, md.split('-'))
    return LEFT + (date(2026, m, d) - JAHR).days / 365 * (W - LEFT - RIGHT)


def marke(art, cx, cy, gross=False):
    c, r = COLOR[art], 8 if gross else 6.5
    if art == 'm':
        s = f'<circle cx="{cx:.1f}" cy="{cy}" r="{r}" fill="{c}"/>'
    elif art == 'o':
        s = f'<rect x="{cx - r:.1f}" y="{cy - r}" width="{2 * r}" height="{2 * r}" rx="2" fill="{c}"/>'
    elif art == 'a':
        q = r + 2
        s = f'<path d="M{cx:.1f} {cy - q}L{cx + q:.1f} {cy}L{cx:.1f} {cy + q}L{cx - q:.1f} {cy}Z" fill="{c}"/>'
    else:
        s = f'<path d="M{cx:.1f} {cy - r - 1}L{cx + r + 1:.1f} {cy + r}L{cx - r - 1:.1f} {cy + r}Z" fill="{c}"/>'
    if gross:
        s += f'<circle cx="{cx:.1f}" cy="{cy}" r="14" fill="none" stroke="{INK}" stroke-width="2"/>'
    return s


def text(tx, ty, s, size=17, fill=INK, weight=400, anchor='start'):
    return (f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{escape(s)}</text>')


def main():
    body, y = [], TOP
    for name, events in LANES:
        enden, gesetzt = [], []
        for md, art, label in sorted(events):
            gross, cx = art.endswith('!'), x(md)
            breite = 24 + len(label) * (9.6 if gross else 8.7)
            stufe = next((i for i, ende in enumerate(enden) if cx - 16 > ende), len(enden))
            enden[stufe:stufe + 1] = [cx + breite]
            gesetzt.append((cx, stufe, art[0], gross, label))
        hoehe = max(2, len(enden)) * ROW + 2 * PAD
        body.append(f'<line x1="24" x2="{W - 24}" y1="{y + hoehe}" y2="{y + hoehe}" stroke="{GRID}"/>')
        zeilen = name.split('\n')
        for i, z in enumerate(zeilen):
            body.append(text(24, y + hoehe / 2 + 6 + (i - (len(zeilen) - 1) / 2) * 22, z, 18 if len(zeilen) > 1 else 20, weight=700))
        versatz = (hoehe - len(enden) * ROW) / 2
        for cx, stufe, art, gross, label in gesetzt:
            cy = y + versatz + stufe * ROW + ROW / 2
            body.append(marke(art, cx, cy, gross))
            body.append(text(cx + (20 if gross else 14), cy + 6, label, weight=700 if gross else 400))
        y += hoehe
    H = y + 62

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           f'aria-labelledby="t d" font-family="Inter, Helvetica, Arial, sans-serif">',
           '<title id="t">Das KI-Jahr 2026 nach Anbietern</title>',
           '<desc id="d">Zeitstrahl Januar bis Dezember 2026. ' + escape(' '.join(
               f'{n.replace(chr(10), " · ")}: ' + ', '.join(f'{l} ({md[3:]}.{md[:2]}.)' for md, _, l in e) + '.'
               for n, e in LANES)) + '</desc>',
           f'<rect width="{W}" height="{H}" fill="{BG}"/>',
           text(24, 50, 'Das KI-Jahr 2026', 36, weight=700)]
    lx = 24
    for art, label in LEGENDE:
        out += [marke(art, lx + 9, 84), text(lx + 26, 90, label, 18, MUTED)]
        lx += 26 + len(label) * 9.3 + 34
    out.append(f'<circle cx="{lx + 12}" cy="84" r="12" fill="none" stroke="{INK}" stroke-width="2"/>')
    out.append(text(lx + 34, 90, 'Wendepunkt des Jahres', 18, MUTED))
    ende = W - RIGHT
    for i, (a, b, label) in enumerate(AKTE):
        xa, xb = x(a), ende if i == len(AKTE) - 1 else x(b)
        out.append(f'<rect x="{xa + 2:.1f}" y="118" width="{xb - xa - 4:.1f}" height="44" rx="4" fill="#2B2B2B"/>')
        out.append(text((xa + xb) / 2, 147, label, 19, weight=700, anchor='middle'))
    for i, m in enumerate(MONATE):
        mx = x(f'{i + 1:02d}-01')
        out.append(f'<line x1="{mx:.1f}" x2="{mx:.1f}" y1="172" y2="{y}" stroke="{GRID}"/>')
        out.append(text(mx + 8, 198, m, 18, MUTED))
    out.append(f'<line x1="24" x2="{W - 24}" y1="{TOP}" y2="{TOP}" stroke="{GRID}"/>')
    out += body
    out.append(text(24, y + 26, 'Auswahl der Redaktion, nicht vollständig. Datum = Ankündigung oder Start beim Anbieter; '
                    'viele Produkte kamen in Deutschland später oder noch gar nicht.', 16, MUTED))
    out.append(text(24, y + 48, 'Der Akademiker und der Hauptschüler · Stand 20. Dezember 2026 · Quellen in den Shownotes', 16, MUTED))
    out.append('</svg>')
    ziel = Path(__file__).resolve().parent.parent / 'ideen' / '23_ki_zeitstrahl_2026.svg'
    ziel.write_text('\n'.join(out) + '\n', encoding='utf8')
    print(ziel.name, W, 'x', round(H), sum(len(e) for _, e in LANES), 'Ereignisse')


main()
