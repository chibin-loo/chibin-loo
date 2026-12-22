"""A 5x7 bitmap font drawn as SVG paths, so text looks the same everywhere (SVGs in a README can't load web fonts)."""
_G = {
' ':'0000000000','%':'2313086462','(':'001C224100',')':'0041221C00','+':'08083E0808',',':'0050300000','-':'0808080808','.':'0060600000','/':'2010080402',
'0':'3E5149453E','1':'00427F4000','2':'4261514946','3':'2141454B31','4':'1814127F10','5':'2745454539','6':'3C4A494930','7':'0171090503','8':'3649494936','9':'064949291E',
':':'0036360000','A':'7E1111117E','B':'7F49494936','C':'3E41414122','D':'7F4141221C','E':'7F49494941','F':'7F09090901','G':'3E4149497A','H':'7F0808087F',
'I':'00417F4100','J':'2040413F01','K':'7F08142241','L':'7F40404040','M':'7F020C027F','N':'7F0408107F','O':'3E4141413E','P':'7F09090906','Q':'3E4151215E','R':'7F09192946',
'S':'4649494931','T':'01017F0101','U':'3F4040403F','V':'1F2040201F','W':'3F4038403F','X':'6314081463','Y':'0708700807','Z':'6151494543',
'a':'2054545478','b':'7F48444438','c':'3844444420','d':'384444487F','e':'3854545418','f':'087E090102','g':'0C5252523E','h':'7F08040478','i':'00447D4000','j':'2040443D00',
'k':'7F10284400','l':'00417F4000','m':'7C04180478','n':'7C08040478','o':'3844444438','p':'7C14141408','q':'081414187C','r':'7C08040408','s':'4854545420','t':'043F444020',
'u':'3C4040207C','v':'1C2040201C','w':'3C4030403C','x':'4428102844','y':'0C5050503C','z':'4464544C44'}

def _cols(ch):
    h = _G[ch]
    c = [int(h[i:i+2], 16) for i in range(0, 10, 2)]
    if ch == ' ':
        return [0, 0, 0]
    while c and c[0] == 0: c.pop(0)
    while c and c[-1] == 0: c.pop()
    return c

def width(text, s):
    return (sum(len(_cols(c)) + 1 for c in text) - 1) * s

def path(text, x, y, s):
    """Path data for `text` with its top-left corner at x, y; one font pixel is s units."""
    out = []
    for ch in text:
        cols = _cols(ch)
        for i, col in enumerate(cols):
            r = 0
            while r < 8:
                if col >> r & 1:
                    n = r
                    while n < 8 and col >> n & 1: n += 1
                    out.append(f'M{x+i*s:g} {y+r*s:g}h{s:g}v{(n-r)*s:g}h-{s:g}z')
                    r = n
                else: r += 1
        x += (len(cols) + 1) * s
    return ''.join(out)

def text(t, x, y, s, fill, anchor='start'):
    if anchor == 'end': x -= width(t, s)
    if anchor == 'middle': x -= width(t, s) / 2
    return f'<path fill="{fill}" d="{path(t, x, y, s)}"/>'
