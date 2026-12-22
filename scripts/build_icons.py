"""Draws the item icons and the hotbar. Edit a grid below and run: python scripts/build_icons.py"""
import pathlib
import pixelfont as pf
A = pathlib.Path(__file__).resolve().parent.parent / 'assets'
C = dict(k='#2B2A33', w='#F4F1E6', g='#A9AFB8', G='#6E7580', b='#A8743F', B='#6B4526', y='#FFD24A', o='#F08A32', r='#D2493A', R='#8E2C27',
         l='#7CC653', L='#3F8A3A', c='#5CD3DB', C='#2A8A9B', p='#B68BE8', P='#6E4BA8', n='#E8C79A', s='#4B78C2')
ICONS = {
'java':    ['....w..w....','...w..w.....','....w..w....','............','.rrrrrrrr...','.rRRRRRRrrr.','.rrrrrrrr.r.','.rrrrrrrr.r.','.rrrrrrrrrr.','.rrrrrrrr...','..rrrrrr....','.gggggggggg.'],
'python': ['..LLLL......', '.LllllLL....', '.LkllklL....', '.LlllllL.r..', '..LLlllLr...', '....LllL.r..', '.....LllL...', '..LLLLlllL..', '.LllllllllL.', '.LlLLLLLLlL.', '.LllllllllL.', '..LLLLLLLL..'],
'c':       ['..gggggg....','.gGGGGGggB..','.G....GgbBg.','......Bbbgg.','.....BbB.Ggg','....BbB...Gg','...BbB....Gg','..BbB.....Gg','.BbB......Gg','BbB.......G.','BB..........','............'],
'sql':     ['............','.BBBBBBBBBB.','.BbbbbbbbbB.','.BbbbbbbbbB.','.BbbbggbbbB.','.BBBBgGBBBB.','.BbbbggbbbB.','.BbbbbbbbbB.','.BbbbbbbbbB.','.BbbbbbbbbB.','.BBBBBBBBBB.','............'],
'pytorch': ['.....y......','....yy.y....','....yyyy....','...yywwyo...','...yywwyo...','....oyyo....','....BbbB....','.....bB.....','.....bB.....','.....bB.....','.....bB.....','.....bB.....'],
'fastapi': ['......cccc..','.....cccC...','....cccC....','...cccC.....','..cccC......','.cccccccc...','.CCCCcccC...','....cccC....','...cccC.....','..cccC......','.ccC........','.C..........'],
'langchain': ['.GGG........', 'G...G.......', 'G...GsG.....', 'G..sG..s....', '.GGGs..s....', '...s..GGG...', '...s.Gs..G..', '....sG.s.G..', '.....G..GsG.', '.....G..G..s', '......GG...s', '........sss.'],
'docker':  ['.BBBBBBBBBB.','BbbbbbbbbbbB','BBbbbbbbbbBB','BbBbbbbbbBbB','BbbBbbbbBbbB','BbbbBbbBbbbB','BbbbbBBbbbbB','BbbbBbbBbbbB','BbbBbbbbBbbB','BbBbbbbbbBbB','BBbbbbbbbbBB','.BBBBBBBBBB.'],
'git':     ['.....ll.....','..lllLll....','.llLllllll..','.lllllLlll..','..LllllllL..','.....Bl.lll.','..ll.B.llLl.','.lLllB.B.l..','..l.BBB.....','.....B......','...bbBbb....','..bBbbbBb...'],
'mod': ['.....yy.....', '.....yy.....', '....ywwy....', '....ywwy....', 'oyyywwwwyyyo', '.oywwwwwwyo.', '..oywwwwyo..', '..yywwwwyy..', '..yywyywyy..', '.oyyo..oyyo.', '.oyo....oyo.', '.oo......oo.'],
'calendar':['..k.....k...','rrkrrrrrkrr.','rrkrrrrrkrr.','rrrrrrrrrrr.','wwwwwwwwwww.','wgwgwgwgwgw.','wwwwwwwwwww.','wgwLLLwgwgw.','wwwLLLwwwww.','wgwLLLwgwgw.','wwwwwwwwwww.','ggggggggggg.'],
'page': ['.kkkkkkkk...', '.kwwwwwkkk..', '.kwwwwwkwkk.', '.kwssswkkkk.', '.kwwwwwwwwk.', '.kwsssssswk.', '.kwwwwwwwwk.', '.kwrrrrrrwk.', '.kwrwrrwrwk.', '.kwrrrrrrwk.', '.kwwwwwwwwk.', '.kkkkkkkkkk.'],
'phone': ['..kkkkkkkk..', '.kkkkGGkkkk.', '.kccccccwck.', '.kcccccwwwk.', '.kcccccccck.', '.kccrrrcock.', '.kccrrroook.', '.kllllllllk.', '.kllllllllk.', '.kbbbbbbbbk.', '.kkkkGGkkkk.', '..kkkkkkkk..'],
'house':   ['.....rr.....','....rrrr.gg.','...rrRRrrgg.','..rrRRRRrrg.','.rrRRRRRRrr.','rrnnnnnnnnrr','..nccnnBBn..','..nccnnBBn..','..nnnnnByn..','..nnnnnBBn..','..nnnnnBBn..','.LLLLLLLLLL.'],
'robot': ['.....rr.....', '.....GG.....', '.gggggggggg.', '.gGGGGGGGGg.', '.gGccGGccGg.', '.gGccGGccGg.', '.gGGGGGGGGg.', '.gGwwwwwwGg.', '.gGGGGGGGGg.', '.gggggggggg.', '...GG..GG...', '..GGG..GGG..'],
'lens': ['...GGGG.....', '..GccccG....', '.GcwwcccG...', 'GcwwcccccG..', 'GcwccccccG..', 'GccccccccG..', 'GccccccccG..', '.GccccccG...', '..GccccGBB..', '...GGGGBbbB.', '........BbbB', '.........BB.'],
}
def grid(g, x0=0, y0=0, s=1):
    by = {}
    for y, row in enumerate(g):
        row = row.ljust(12, '.')[:12]; x = 0
        while x < 12:
            n = x
            while n < 12 and row[n] == row[x]: n += 1
            if row[x] != '.': by.setdefault(row[x], []).append(f'M{x0+x*s:g} {y0+y*s:g}h{(n-x)*s:g}v{s:g}h-{(n-x)*s:g}z')
            x = n
    return ''.join(f'<path fill="{C[c]}" d="{"".join(p)}"/>' for c, p in by.items())
HOTBAR = [('java','Java'),('python','Python'),('c','C / C++'),('sql','SQL'),('pytorch','PyTorch'),('fastapi','FastAPI'),('langchain','LangChain'),('docker','Docker'),('git','Git')]
def hotbar(dark):
    line, ink = ('#3D444D', '#9198A1') if dark else ('#D1D9E0', '#59636E')
    n, S = len(HOTBAR), 72
    W, H = n*S + 2, S + 24
    lines = "".join(f"M{1+i*S} 1v{S}" for i in range(1, n))
    o = [f'<path fill="none" stroke="{line}" stroke-width="2" d="M1 1h{n*S}v{S}h-{n*S}z{lines}"/>']
    for i, (k, label) in enumerate(HOTBAR):
        x = 1 + i*S
        o.append(grid(ICONS[k], x+12, 13, 4))
        o.append(pf.text(label, x+S/2, S+10, min(1.5, (S-6)/pf.width(label, 1)), ink, 'middle'))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Main tools: {", ".join(l for _, l in HOTBAR)}">{"".join(o)}</svg>\n'
if __name__ == '__main__':
    (A/'icons').mkdir(parents=True, exist_ok=True)
    for k, g in ICONS.items():
        assert len(g) == 12, k
        (A/'icons'/f'{k}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 12 12" width="48" height="48" shape-rendering="crispEdges">{grid(g)}</svg>\n')
    for t in ('light', 'dark'): (A/f'hotbar-{t}.svg').write_text(hotbar(t == 'dark'))
