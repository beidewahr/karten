"""Beide wahr – Reel und Story im Format «Warum» (v11, entschieden von Timo am 20.11.2026, im Tageslauf ab 30.11.2026).

Beide Schlagzeilen offen, darunter je eine Warum-Frage mit Taste G (gut, gelb) bzw. S (schlecht, blau),
Rubrik «Nr. N · Beide wahr», Schluss «Welches Warum interessiert dich?», Abstimmung vom Vortag (ab 30 Stimmen).

  python3 pipeline/reel_v11.py pair.json out/ [--audio out/musik.wav]
  -> out/reel.mp4 (10 s), out/cover.jpg, out/story.png

pair.json: nr, gut{headline, bild, bild_pos}, schlecht{...}, warum_gut, warum_schlecht,
           teilen (Zeilenumbruch mit <br>), gestern (optional, z. B. «Gestern: 58 % wollten das schlechte Warum.»)
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import reel as R
from reel import DARK, LIGHT, ACCENT, MUTED_D, MUTED_L, W, H, sun, rain, img_uri, esc
from playwright.sync_api import sync_playwright

DUR = 10.0
T_Q, T_CTA = 3.4, 7.0
GOLD = "#E3A73B"   # Taste G (gute Nachricht)
SLATE = "#3D6FB6"  # Taste S (schlechte Nachricht)


def key(b, farbe, size=64):
    return (f'<span class="key" style="background:{farbe};width:{size}px;height:{size}px;font-size:{round(size*.6)}px">{b}</span>')


def css_basis():
    return f"""
    *{{box-sizing:border-box;margin:0;padding:0}} body{{width:{W}px;height:{H}px;overflow:hidden;background:{DARK};
      font-family:'Inter';-webkit-font-smoothing:antialiased}}
    .disp{{font-family:'Inter Display';font-weight:800}}
    .lay{{position:absolute;inset:0}}
    .half{{position:absolute;left:0;width:{W}px;height:{H//2}px;overflow:hidden}}
    .ph{{position:absolute;inset:0;background-size:cover}}
    .row{{display:flex;align-items:center;gap:14px;font-weight:700;letter-spacing:.18em;text-transform:uppercase;font-size:28px}}
    .hl{{font-family:'Inter Display';font-weight:800;font-size:64px;line-height:1.03;letter-spacing:-1.8px}}
    .panel{{position:absolute;left:50px;right:150px;border-radius:30px;padding:28px 38px 34px;display:flex;flex-direction:column;gap:14px}}
    #gP{{bottom:36px;background:{LIGHT};color:{DARK}}}
    #sP{{top:36px;background:{DARK};color:{LIGHT};box-shadow:0 0 0 2px #ffffff22}}
    .warum{{display:flex;align-items:center;gap:18px;font-size:38px;font-weight:600;line-height:1.2;letter-spacing:-.3px;
      border-top:2px solid currentColor;padding-top:18px;margin-top:6px}}
    #gP .warum{{border-color:#15171E22}} #sP .warum{{border-color:#F3EEE433}}
    .warum .q{{flex:1}}
    .key{{flex:none;border-radius:50%;box-shadow:0 0 0 3px #ffffff55;display:inline-flex;align-items:center;justify-content:center;color:#fff;
      font-family:'Inter Display';font-weight:800;line-height:1}}
    #kopf{{position:absolute;left:0;right:150px;top:255px;display:flex;justify-content:center}}
    #kopf span{{background:{DARK}cc;color:{LIGHT};font-weight:700;font-size:30px;letter-spacing:.14em;text-transform:uppercase;
      border-radius:999px;padding:12px 30px}}
    """


def oben_unten(p, gi, si, gp, sp):
    g, s = p["gut"], p["schlecht"]
    return f"""
    <div class="half" style="top:0;background:{LIGHT}"><div class="ph" id="gPh" style="background-image:url({gi});background-position:{gp}"></div>
      <div class="panel" id="gP"><div class="row" style="color:{MUTED_L}">{sun(46, DARK)}Gute Nachricht</div>
        <div class="hl">{esc(g['headline'])}</div>
        <div class="warum" id="gW"><span class="q">{esc(p['warum_gut'])}</span>{key('G', GOLD, 84)}</div></div></div>
    <div class="half" style="top:{H//2}px;background:{DARK}"><div class="ph" id="sPh" style="background-image:url({si});background-position:{sp};filter:saturate(.45) brightness(.62)"></div>
      <div class="panel" id="sP"><div class="row" style="color:{MUTED_D}">{rain(48, LIGHT)}Schlechte Nachricht</div>
        <div class="hl">{esc(s['headline'])}</div>
        <div class="warum" id="sW"><span class="q">{esc(p['warum_schlecht'])}</span>{key('S', SLATE, 84)}</div></div></div>
    <div id="kopf"><span>Nr. {p['nr']} · Beide wahr</span></div>"""


def reel_html(p, base):
    g, s = p["gut"], p["schlecht"]
    gi, si = img_uri(base / g["bild"]), img_uri(base / s["bild"])
    gp, sp = g.get("bild_pos", "50% 50%"), s.get("bild_pos", "50% 50%")
    unten = p.get("gestern") or "Was wählst du?"
    css = css_basis() + f"""
    #cta{{opacity:0}} .vs{{position:absolute;top:0;bottom:0;width:{W//2}px}}
    #ctaQ{{position:absolute;left:0;right:0;top:330px;text-align:center;font-size:92px;letter-spacing:-3px;line-height:1.05}}
    #bubble{{position:absolute;left:50%;top:620px;transform:translateX(-50%);display:flex;gap:26px;align-items:center;
      background:{ACCENT};border-radius:70px;padding:34px 60px 40px;white-space:nowrap}}
    #bubble:after{{content:'';position:absolute;left:96px;bottom:-46px;border-width:50px 0 0 58px;border-style:solid;
      border-color:{ACCENT} transparent transparent transparent}}
    #bubble .sl{{font-family:'Inter Display';font-weight:800;font-size:150px;color:{LIGHT};line-height:1}}
    #ctaVia{{position:absolute;left:0;right:0;top:960px;text-align:center;font-size:50px;font-weight:600;line-height:1.3}}
    #stat{{position:absolute;left:0;right:0;top:1120px;text-align:center;font-size:42px;font-weight:700}}
    #ctaT{{position:absolute;left:0;right:0;top:1200px;text-align:center;font-size:34px;font-weight:500;line-height:1.4}}
    """
    teilen = esc(p.get("teilen", "")).replace("&lt;br&gt;", "<br>")
    body = f"""
    <div class="lay" id="s1">{oben_unten(p, gi, si, gp, sp)}</div>
    <div class="lay" id="cta">
      <div class="vs" style="left:0;background:{LIGHT}"></div><div class="vs" style="left:{W//2}px;background:{DARK}"></div>
      <div id="ctaQ" class="disp"><div class="ml">Welches Warum</div><div class="ml">interessiert dich?</div></div>
      <div id="bubble">{key('G', GOLD, 150)}<span class="sl">/</span>{key('S', SLATE, 150)}</div>
      <div id="ctaVia"><div class="ml">Kommentiere G oder S –</div><div class="ml">die Erklärung kommt per DM.</div></div>
      <div id="stat" class="ml">{esc(unten)}</div>
      <div id="ctaT">{"".join(f'<div class="ml">{z}</div>' for z in teilen.split("<br>"))}</div>
    </div>"""
    js = """
    const C=540, DARKC='%s', LIGHTC='%s';
    document.querySelectorAll('.ml').forEach(el=>{const text=el.textContent; el.textContent='';
      const sp=[...text].map(ch=>{const s=document.createElement('span');s.textContent=ch;el.appendChild(s);return s;});
      let r=sp.map(s=>s.getBoundingClientRect());
      const cross=sp.some((s,i)=>s.textContent.trim()&&r[i].left<C-1&&r[i].right>C+1);
      const gross=el.closest('#ctaQ');
      if(gross){let bi=-1,bd=1e9; sp.forEach((s,i)=>{if(s.textContent===' '){const d=Math.abs((r[i].left+r[i].right)/2-C); if(d<bd){bd=d;bi=i;}}});
        if(bi>=0){sp[bi].style.display='inline-block'; sp[bi].style.width='56px'; r=sp.map(s=>s.getBoundingClientRect());
          el.style.transform='translateX('+(C-(r[bi].left+r[bi].right)/2)+'px)'; r=sp.map(s=>s.getBoundingClientRect());}}
      else if(cross){let best=null;for(let i=0;i<sp.length-1;i++){const g=(r[i].right+r[i+1].left)/2,dx=C-g;
        if(best===null||Math.abs(dx)<Math.abs(best))best=dx;} el.style.transform='translateX('+best+'px)'; r=sp.map(s=>s.getBoundingClientRect());}
      sp.forEach((s,i)=>{s.style.color=((r[i].left+r[i].right)/2<C)?DARKC:LIGHTC;});});
    const clamp=x=>Math.max(0,Math.min(1,x)), ease=x=>{x=clamp(x);return 1-Math.pow(1-x,3);};
    const pop=x=>{x=clamp(x);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2);};
    const $=id=>document.getElementById(id);
    const hW={}; ['gW','sW'].forEach(i=>{hW[i]=$(i).getBoundingClientRect().height;$(i).style.overflow='hidden';});
    window.render=function(t){
      const TQ=%f, TC=%f, D=%f;
      $('gPh').style.transform='scale('+(1.04+0.08*t/D)+')';
      $('sPh').style.transform='scale('+(1.12-0.08*t/D)+')';
      [['gW',0],['sW',0.5]].forEach(([i,dl])=>{const k=(t>=TC)?1:ease((t-TQ-dl)/0.45);
        const e=$(i); e.style.height=(hW[i]*k)+'px'; e.style.opacity=k; e.style.paddingTop=(18*k)+'px'; e.style.marginTop=(6*k)+'px';
        e.style.borderTopWidth=(k>0.02?2:0)+'px';
        const kk=e.querySelector('.key'); const pp=pop((t-TQ-dl-0.3)/0.4); kk.style.transform='scale('+Math.max(0.01,pp)*(t>TQ+dl+1?1+0.06*Math.sin((t-TQ)*5):1)+')';});
      const c=ease((t-TC)/0.4), lo=ease((t-(D-0.5))/0.5); $('cta').style.opacity=c*(1-lo);
      if(t>=TC+0.5){['gW','sW'].forEach(i=>{const e=$(i);e.style.height='0px';e.style.opacity=0;e.style.paddingTop='0px';e.style.marginTop='0px';e.style.borderTopWidth='0px';});}
      const bb=pop((t-TC-0.3)/0.45); $('bubble').style.transform='translateX(-50%%) scale('+Math.max(0.01,bb)+')';
      $('ctaVia').style.opacity=ease((t-TC-0.8)/0.4); $('stat').style.opacity=ease((t-TC-1.2)/0.4); $('ctaT').style.opacity=ease((t-TC-1.5)/0.4);
    };""" % (DARK, LIGHT, T_Q, T_CTA, DUR)
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}<script>{js}</script></body></html>'


def story_html(p, base):
    """Story: beide Schlagzeilen mit Warum-Fragen, in der Mitte heller Knopf «Antworte (G) oder (S)» (Variante 1)."""
    g, s = p["gut"], p["schlecht"]
    gi, si = img_uri(base / g["bild"]), img_uri(base / s["bild"])
    unten = p.get("gestern") or "Was wählst du?"
    kg, ks = key("G", GOLD, 78), key("S", SLATE, 78)
    css = css_basis() + f"""
    #mitte{{position:absolute;left:0;right:0;top:{H//2 - 62}px;display:flex;justify-content:center;z-index:5}}
    .kn{{font-family:'Inter Display';font-weight:800;font-size:52px;letter-spacing:-.5px;white-space:nowrap;
      display:flex;align-items:center;gap:16px;box-shadow:0 8px 30px #0006}}
    #fuss{{position:absolute;left:0;right:0;bottom:240px;display:flex;flex-direction:column;align-items:center;gap:12px;
      color:{LIGHT};font-size:34px;font-weight:600}}
    #fuss span{{background:#15171Ecc;border-radius:999px;padding:12px 28px;white-space:nowrap}}
    #gP{{bottom:110px}} #sP{{top:110px}}
    """
    knopf = (f'<div class="kn" style="background:{LIGHT};color:{DARK};border-radius:999px;padding:16px 22px 16px 46px">'
             f'Antworte {kg} oder {ks}</div>')
    body = (f'<div class="lay">{oben_unten(p, gi, si, g.get("bild_pos", "50% 50%"), s.get("bild_pos", "50% 50%"))}</div>'
            f'<div id="mitte">{knopf}</div>'
            f'<div id="fuss"><span>Das Warum kommt per DM.</span><span>{esc(unten)}</span></div>')
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{body}</body></html>'


def main(a):
    pair = pathlib.Path(a[0]); out = pathlib.Path(a[1]); out.mkdir(parents=True, exist_ok=True)
    p = json.loads(pair.read_text(encoding="utf-8"))
    for f in ("nr", "warum_gut", "warum_schlecht"):
        if not p.get(f):
            sys.exit(f"pair.json: Feld «{f}» fehlt")
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(story_html(p, pair.parent)); pg.wait_for_timeout(400)
        pg.screenshot(path=str(out / "story.png"))
        b.close()
    R.build_html, R.DUR = reel_html, DUR
    R.render_video(pair, out / "reel.mp4", a[a.index("--audio") + 1] if "--audio" in a else None)
    print("ok", out / "reel.mp4", out / "cover.jpg", out / "story.png")


if __name__ == "__main__":
    main(sys.argv[1:])
