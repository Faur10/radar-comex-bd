from pathlib import Path
import json, hashlib, re
from PIL import Image, ImageDraw, ImageFont
root = Path(__file__).resolve().parents[1]
base = root / "bd-ig-live"
data = json.loads((base / "input" / "post.json").read_text(encoding="utf-8"))
fields = {"title": 95, "date": 10, "category": 35, "lead": 130, "heading1": 40, "body1": 180, "heading2": 40, "body2": 180, "source": 55, "source_url": 180, "caption": 1500}
for key, limit in fields.items():
    assert isinstance(data[key], str) and 0 < len(data[key]) <= limit
    assert all(c.isprintable() or (key=="caption" and c=="\n") for c in data[key])
assert re.fullmatch(r"\d{4}-\d{2}-\d{2}",data["date"])
assert data["source_url"].startswith("https://www.argentina.gob.ar/")
w,h=1080,1350
im=Image.new("RGB",(w,h),"#07192b")
d=ImageDraw.Draw(im)
font_dir=Path("/usr/share/fonts/truetype/dejavu")
def f(size,bold=False):
    return ImageFont.truetype(str(font_dir/("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")),size)
def multiline(txt,x,y,size,bold,color,maxwidth,spacing):
    font=f(size,bold)
    lines=[]
    line=""
    for word in txt.split():
        nxt=(line+" "+word).strip()
        if d.textlength(nxt,font=font)>maxwidth and line:
            lines.append(line);line=word
        else:line=nxt
    if line:lines.append(line)
    assert all(d.textlength(line,font=font)<=maxwidth for line in lines)
    d.multiline_text((x,y),"\n".join(lines),font=font,fill=color,spacing=spacing)
    return y+len(lines)*(size+spacing+8)
d.rectangle((0,0,w,16),fill="#d7a33c")
d.rounded_rectangle((58,48,1022,248),radius=26,fill="#f1f5f7")
logo=Image.open(root/"public"/"logo-bd.webp").convert("RGBA")
logo.thumbnail((390,170),Image.Resampling.LANCZOS)
im.paste(logo,(82,63+(170-logo.height)//2),logo)
d.text((515,89),"RADAR COMEX",font=f(38,True),fill="#0b2a43")
d.text((515,145),"30 DIC 2026",font=f(27,True),fill="#315c72")
d.text((68,288),data["category"],font=f(30,True),fill="#e5bc68")
y=multiline(data["title"],68,350,62,True,"#ffffff",944,10)
y=multiline(data["lead"],68,y+12,36,False,"#b8d4e0",944,12)
y+=20
for head,body in [(data["heading1"],data["body1"]),(data["heading2"],data["body2"])]:
    font=f(36,True)
    body_y=y+64
    # Compute wrapped line count using same layout before drawing card.
    words=body.split(); lines=[];line=""
    for word in words:
        nxt=(line+" "+word).strip()
        if d.textlength(nxt,font=f(34))>880 and line:
            lines.append(line);line=word
        else:line=nxt
    if line:lines.append(line)
    bottom=body_y+len(lines)*(34+11+8)+12
    d.rounded_rectangle((60,y,1020,bottom),radius=22,fill="#15334a")
    d.text((92,y+17),head,font=font,fill="#e5bc68")
    multiline(body,92,body_y,34,False,"#ffffff",880,11)
    y=bottom+18
assert y<=1165, f"Layout overflow: {y}"
d.line((68,1180,1012,1180),fill="#62cde0",width=3)
d.text((68,1207),data["source"],font=f(25),fill="#b8d4e0")
d.text((68,1252),"bdtradingsrl.com.ar",font=f(36,True),fill="#ffffff")
out=base/"output";out.mkdir(exist_ok=True)
png=out/"flyer.png";im.save(png,format="PNG",optimize=True)
with Image.open(png) as check:
    assert check.format=="PNG" and check.size==(1080,1350)
    check.verify()
evidence={"width":w,"height":h,"mime":"image/png","bytes":png.stat().st_size,"sha256":hashlib.sha256(png.read_bytes()).hexdigest(),"source_url":data["source_url"],"date":data["date"]}
(out/"evidence.json").write_text(json.dumps(evidence,indent=2)+"\n",encoding="utf-8")
print(json.dumps(evidence))
