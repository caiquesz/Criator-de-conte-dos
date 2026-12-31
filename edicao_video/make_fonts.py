"""Gera as fontes estaticas usadas nas legendas a partir da Manrope variavel (Google Fonts).
Cria fonts/ManropeExtraBold.ttf e fonts/ManropeSemiBold.ttf (familias "Manrope ExtraBold" / "Manrope SemiBold")
e, da Lora variavel, fonts/LoraSemiBold.ttf ("Lora SemiBold": linha pequena serifada do destaque).
uso: python3 -I make_fonts.py   (depois de baixar fonts/Manrope[wght].ttf e fonts/Lora[wght].ttf - ver setup.sh)"""
import os
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
for src, w, name in [("Manrope", 800, "Manrope ExtraBold"), ("Manrope", 600, "Manrope SemiBold"), ("Lora", 600, "Lora SemiBold")]:
    if not os.path.exists(os.path.join(D, src + "[wght].ttf")):
        continue
    f = instancer.instantiateVariableFont(TTFont(os.path.join(D, src + "[wght].ttf")), {"wght": w})
    nt = f["name"]
    for rec in list(nt.names):
        if rec.nameID in (1, 2, 3, 4, 6, 16, 17):
            nt.removeNames(nameID=rec.nameID)
    for pid, eid, lid in [(3, 1, 0x409), (1, 0, 0)]:
        nt.setName(name, 1, pid, eid, lid); nt.setName("Regular", 2, pid, eid, lid); nt.setName(name, 4, pid, eid, lid)
        nt.setName(name.replace(" ", "-"), 6, pid, eid, lid); nt.setName(name + " static", 3, pid, eid, lid)
    f["OS/2"].usWeightClass = 400
    f["OS/2"].fsSelection = (f["OS/2"].fsSelection & ~0b100001) | 0b1000000
    f["head"].macStyle = 0
    f.save(os.path.join(D, name.replace(" ", "") + ".ttf"))
print("fontes ok:", sorted(os.listdir(D)))
