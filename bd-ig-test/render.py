from pathlib import Path
import json, hashlib, textwrap, re
from PIL import Image, ImageDraw, ImageFont, ImageOps
root = Path(__file__).resolve().parents[1]
base = root / "bd-ig-test"
data = json.loads((base / "input" / "test.json").read_text(encoding="utf-8"))
assert data["mode"] == "PRUEBA / NO PUBLICAR"
fields = {"title": 90, "body": 220, "date": 10}
for key, limit in fields.items():
    assert isinstance(data[key], str) and 0 < len(data[key]) <= limit
    assert all(c.isprintable() for c in data[key])
assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", data["date"])
w, h = 1080, 1350
im = Image.new("RGB", (w,h), "#07192b")
d = ImageDraw.Draw(im)
font_dir = Path("/usr/share/fonts/truetype/dejavu")
def f(size, bold=False):
    return ImageFont.truetype(str(font_dir / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)
d.rectangle((0,0,w,17), fill="#62cde0")
d.rounded_rectangle((60,55,1020,270), radius=30, fill="#f1f5f7")
logo = Image.open(root / "public" / "logo-bd.webp").convert("RGBA")
logo.thumbnail((390, 185), Image.Resampling.LANCZOS)
im.paste(logo, (85, 70 + (185-logo.height)//2), logo)
d.text((510,105),"RADAR COMEX",font=f(39,True),fill="#0b2a43")
d.text((510,165),data["date"],font=f(26),fill="#315c72")
d.rounded_rectangle((60,315,1020,405),radius=18,fill="#d7a33c")
d.text((85,338),data["mode"],font=f(37,True),fill="#07192b")
def multiline(txt,y,size,bold,color,maxwidth,spacing):
    font=f(size,bold)
    lines=[]
    line=""
    for word in txt.split():
        nxt=(line+" "+word).strip()
        if d.textlength(nxt,font=font)>maxwidth and line:
            lines.append(line); line=word
        else: line=nxt
    if line: lines.append(line)
    d.multiline_text((80,y),"\n".join(lines),font=font,fill=color,spacing=spacing)
    return y + len(lines)*(size+spacing+10)
y=multiline(data["title"],465,65,True,"#ffffff",920,14)
y=multiline(data["body"],y+50,40,False,"#b8d4e0",920,18)
assert y<1130
d.line((80,1170,1000,1170),fill="#62cde0",width=4)
d.text((80,1200),"Ensayo técnico · Sin valor editorial",font=f(29),fill="#ffffff")
d.text((80,1255),"NO PUBLICAR",font=f(36,True),fill="#d7a33c")
out=base / "output"
out.mkdir(exist_ok=True)
png=out / "test.png"
im.save(png,format="PNG",optimize=True)
with Image.open(png) as check:
    assert check.format=="PNG" and check.size==(1080,1350)
    check.verify()
evidence={"mode":data["mode"],"width":w,"height":h,"mime":"image/png","bytes":png.stat().st_size,"sha256":hashlib.sha256(png.read_bytes()).hexdigest()}
(out/"evidence.json").write_text(json.dumps(evidence,indent=2)+"\n",encoding="utf-8")
print(json.dumps(evidence))
