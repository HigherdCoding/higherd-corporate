"""Seven third-party photos have no documented right for public use (see r4/handover asset index).
Until written clearance exists the build shows Higherd's own concept pictures, or a CC0 photo, instead.
When a photo is cleared: remove its line in SWAP and its texts in TEXT, then build again."""
import re

CANOPY = ('canopy', '7b6c31ea082dab81.png', 'Gateway Gardens · conceptual overall view', 'Gateway Gardens · konzeptionelle Gesamtansicht')
CUTAWAY = ('gateway_cutaway', '621e3a6f6f6105fc.png', 'Gateway Gardens · conceptual section', 'Gateway Gardens · konzeptioneller Schnitt')
TUNNEL = ('gateway_tunnel_section', '5a1d6698b8008e05.png', 'Gateway Gardens · illustrative tunnel section', 'Gateway Gardens · illustrativer Tunnelschnitt')
CC0 = ('photo_gateway', '09e3222b628980ab.jpeg', 'Gateway Gardens · project context; Paul Sladen, 2019 · CC0', 'Gateway Gardens · Projektkontext; Paul Sladen, 2019 · CC0')
CONVERTER = ('converter', '6a4f98a864de7144.png', 'Unterweser · conceptual converter section', 'Unterweser · konzeptioneller Anlagenschnitt')
FUNKTURM = ('funkturm', '16907db5ebbac6c7.png', 'Funkturm · conceptual structural section', 'Funkturm · konzeptioneller Tragwerksschnitt')
# uncleared photo: (file, replacement, replacement on the home page)
SWAP = {
    'gateway_airport_aerial': ('70a2a806ab3c51a1.jpg', CC0),
    'gateway_canopy_photo_wide': ('cea583e148b4eb32.jpg', CANOPY),
    'gateway_canopy_photo_close': ('e51242794198734f.jpg', CUTAWAY),
    'gateway_canopy_photo_mid': ('bab8c0ccebd1f3f1.jpg', TUNNEL),
    'gateway_district_aerial': ('57701713e02e829e.jpg', CANOPY),
    'photo_unterweser': ('284361c3931d2bbe.jpg', CONVERTER),
    'photo_funkturm': ('97daff2e3e7d1ad3.jpg', FUNKTURM),
}
OLD = [  # captions and alt texts of the uncleared photos (credit part first)
    ('gateway_airport_aerial', 'Gateway Gardens and Frankfurt Airport · aerial view', 'Gateway Gardens und Flughafen Frankfurt · Luftbild', '; Fraport'),
    ('gateway_canopy_photo_close', 'Gateway Gardens · canopy assembly detail', 'Gateway Gardens · Dachmontage, Detail', '; Schmittchen / Deutsches Architekturforum · publiziert 29.10.2026'),
    ('gateway_canopy_photo_mid', 'Gateway Gardens · canopy assembly', 'Gateway Gardens · Dachmontage', '; Schmittchen / Deutsches Architekturforum · publiziert 29.10.2026'),
    ('gateway_canopy_photo_wide', 'Gateway Gardens · construction site overview', 'Gateway Gardens · Baustellenübersicht', '; Schmittchen / Deutsches Architekturforum · publiziert 29.10.2026'),
    ('gateway_district_aerial', 'Gateway Gardens · aerial view of the district', 'Gateway Gardens · Luftbild des Quartiers', '; Fraport'),
    ('photo_unterweser', 'Unterweser · construction field in April 2025', 'Unterweser · Baufeld im April 2025', '; TenneT / convis · 14.04.2025'),
    ('photo_funkturm', 'Funkturm interchange · real aerial photograph', 'Dreieck Funkturm · reales Luftbild', '; DEGES / Hajo Dietz'),
]
TEXT = [
    ('The aerial view locates Gateway Gardens beside Frankfurt Airport; the construction view then moves into the work area.', 'The photograph shows the Gateway Gardens station; the concept view then moves into the work area.'),
    ('The historical construction overview shows the Gateway work area; it introduces', 'The concept view shows the Gateway work area; it introduces'),
    ('The aerial and site views place the work in Gateway Gardens.', 'The views place the work in Gateway Gardens.'),
    ('The photographs explain the work;', 'The views explain the work;'),
    ('Read the assembly detail', 'Read the construction section'),
    ('The aerial view establishes Gateway Gardens;', 'The concept view introduces Gateway Gardens;'),
    ('The photograph shows the Unterweser construction field in April 2025; the following concept', 'The concept view shows the Unterweser converter station; the following concept'),
    ('Das Luftbild verortet Gateway Gardens am Flughafen Frankfurt; die Baustellenansicht führt', 'Das Foto zeigt die Station Gateway Gardens; die Konzeptansicht führt'),
    ('Luftbild und Baustellenansichten verorten die Arbeit', 'Die Ansichten verorten die Arbeit'),
    ('Die historische Baustellenübersicht zeigt', 'Die Konzeptansicht zeigt'),
    ('Die Fotos erklären', 'Die Ansichten erklären'),
    ('Montagedetail verstehen', 'Baulichen Schnitt verstehen'),
    ('Das Luftbild verortet Gateway Gardens;', 'Die Konzeptansicht zeigt Gateway Gardens;'),
    ('Das Foto zeigt das Baufeld Unterweser im April 2025; der', 'Die Konzeptansicht zeigt die Konverterstation Unterweser; der'),
]


def clear(s, slug, lang, size):
    """size(filename) -> (width, height) of a source picture"""
    i = 2 if lang == 'EN' else 3
    pick = lambda k: CANOPY if slug == 'home' and k == 'gateway_canopy_photo_mid' else SWAP[k][1]
    for k in SWAP:
        def tag(m):
            w, h = size(pick(k)[1])
            return re.sub(r'\bheight="\d+"', 'height="%d"' % h, re.sub(r'\bwidth="\d+"', 'width="%d"' % w, m.group(0)))
        s = re.sub(r'<img\b[^>]*%s[^>]*>' % re.escape(SWAP[k][0]), tag, s)
    for k, en, de, credit in OLD:  # with credit first, then alone
        new, old = pick(k)[i], en if lang == 'EN' else de
        s = s.replace(old + credit, new)
        s = re.sub(re.escape(old) + r'(?! detail|, Detail)', lambda m: new.split(';')[0], s)
    for k in SWAP:
        s = s.replace(SWAP[k][0], pick(k)[1]).replace('"%s"' % k, '"%s"' % pick(k)[0])
    for a, b in TEXT:
        s = s.replace(a, b)
    return s


def left(s):
    return [x for x in ('Fraport', 'Schmittchen', 'Hajo Dietz', 'TenneT / convis', 'aerial', 'Luftbild') + tuple(v[0].split('.')[0] for v in SWAP.values()) if x in s]
