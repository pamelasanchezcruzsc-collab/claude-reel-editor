"""Extra card types for build_reel.py ("10 efectos"): polaroid, handwrite, highlight, notes, chat, moodboard,
magazine, planner, photos (behind the subject), index. Each is a {type, start, end, ...} card in edit.json.

  polaroid  {caption?}                                   the clip becomes a polaroid that drops onto a cream page
  handwrite {text, y?: 260, write?: 1.6}                 a paper note; the text writes itself in handwriting
  highlight {text, small?, small2?, y?: 1040, color?}    a marker stroke sweeps behind the key word
  notes     {text, title?, y?: 240, write?: 2.2}         an iPhone Notes card that types itself ("\\n" = new line)
  chat      {messages: [{from: "them"|"me", text, t}], style?: "imessage"|"whatsapp", y?: 260}
  moodboard {images: [..], query?: "mi moodboard", cutout?: true}   Pinterest-style board behind the speaker
  magazine  {title, issue?, lines?: [big, small, ...], y?: 40, cutout?: true}   magazine cover; set y so the masthead sits behind the head
  planner   {title?, tag?, items: [..], checks: [t, ..], y?: 220}    agenda that ticks off and strikes items
  photos    {images: [..], cutout?: true}                photos fanned out behind the speaker
  index     {items: [..], marks: [t, ..], y?: 60}        small list in a corner; the current item lights up

cutout: true cuts the speaker out of the master for that card's time (hyperframes remove-background, cached in
<reel>/cutouts/) and lays her on top of the graphic, so it sits BEHIND her. The camera is held at 1x meanwhile.
"""
import json, shutil, subprocess
from pathlib import Path

KINDS = {"polaroid", "handwrite", "highlight", "notes", "chat", "moodboard", "magazine", "planner", "photos", "index"}

HAND = "'Caveat-hand', 'Comic Sans MS', cursive"

def fonts_css(proj, home):
    out = []
    for wt, name in ((400, "caveat-latin-400-normal.woff2"), (700, "caveat-latin-700-normal.woff2")):
        src = next((p for p in (Path(home) / "fonts" / name, Path("~/reels/fonts").expanduser() / name) if p.exists()), None)
        if src:
            shutil.copy(src, Path(proj) / "fonts" / name)
            out.append(f'@font-face {{ font-family: "Caveat-hand"; src: url("fonts/{name}") format("woff2"); font-weight: {wt}; font-display: block; }}')
    return "\n".join(out)

def css(MAIN, POP, LIGHT):
    return f"""
.fxbg {{ position: absolute; inset: 0; }}
.fx-cut {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
.fx-pol {{ position: absolute; left: 150px; top: 230px; width: 780px; background: #fff; padding: 36px 36px 200px; box-sizing: border-box; box-shadow: 0 34px 90px rgba(0,0,0,.32); }}
.fx-pol .v {{ width: 708px; height: 1080px; overflow: hidden; background: #000; }}
.fx-pol video {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.fx-pol .c {{ position: absolute; left: 0; right: 0; bottom: 52px; text-align: center; font-family: {HAND}; font-weight: 700; font-size: 86px; color: #3a2b2a; }}
.fx-note {{ position: absolute; left: 110px; width: 860px; padding: 46px 64px 54px; box-sizing: border-box; background-color: #FFFDF6;
  background-image: repeating-linear-gradient(transparent 0 76px, rgba(150,75,83,.16) 76px 78px); background-position: 0 44px;
  box-shadow: 0 22px 54px rgba(0,0,0,.28); transform: rotate(-2deg); }}
.fx-note:before, .fx-plan:before {{ content: ""; position: absolute; top: -18px; left: 50%; width: 170px; height: 44px; margin-left: -85px; background: rgba(243,227,166,.92); transform: rotate(-3deg); }}
.fx-note .t {{ font-family: {HAND}; font-weight: 700; font-size: 84px; line-height: 78px; color: #2B1A1C; white-space: pre-wrap; }}
.fx-note .t span, .fx-notes .nt span {{ opacity: 0; }}
.fx-hlw {{ position: absolute; left: 0; right: 0; text-align: center; }}
.fx-hs {{ font-family: {HAND}; font-weight: 700; font-size: 64px; color: #fff; text-shadow: 0 2px 14px rgba(0,0,0,.55); }}
.fx-hl {{ position: relative; display: inline-block; padding: 0 26px; margin: 6px 0; }}
.fx-hl i {{ position: absolute; left: 0; right: 0; top: 22%; bottom: 4%; border-radius: 14px; transform-origin: left center; }}
.fx-hl b {{ position: relative; letter-spacing: -.03em; }}
.fx-notes {{ position: absolute; left: 90px; width: 900px; background: #fff; border-radius: 36px; padding: 30px 46px 50px; box-sizing: border-box; box-shadow: 0 28px 64px rgba(0,0,0,.28); }}
.fx-notes .nh {{ display: flex; justify-content: space-between; color: #D9A000; font-size: 38px; }}
.fx-notes .nd {{ color: #9a9a9a; font-size: 26px; text-align: center; margin: 12px 0 20px; }}
.fx-notes .nt {{ font-size: 48px; line-height: 1.3; color: #1c1c1e; white-space: pre-wrap; }}
.fx-notes .caret {{ display: inline-block; width: 4px; height: 52px; background: #D9A000; vertical-align: -8px; margin-left: 2px; }}
.fx-chat {{ position: absolute; left: 60px; right: 60px; display: flex; flex-direction: column; gap: 20px; }}
.fx-chat .slot {{ position: relative; display: flex; flex-direction: column; }}
.fx-chat .m {{ max-width: 78%; padding: 22px 34px; border-radius: 42px; font-size: 44px; line-height: 1.25; box-shadow: 0 10px 24px rgba(0,0,0,.16); }}
.fx-chat .them {{ align-self: flex-start; background: #E9E9EB; color: #111; border-bottom-left-radius: 12px; }}
.fx-chat .me {{ align-self: flex-end; background: #0A84FF; color: #fff; border-bottom-right-radius: 12px; }}
.fx-chat.wa .them {{ background: #fff; }}
.fx-chat.wa .me {{ background: #D9FDD3; color: #111; }}
.fx-chat .dots {{ position: absolute; left: 0; top: 0; background: #E9E9EB; padding: 30px 34px; border-radius: 42px; display: flex; gap: 12px; box-shadow: 0 10px 24px rgba(0,0,0,.16); }}
.fx-chat.wa .dots {{ background: #fff; }}
.fx-chat .dots i {{ width: 18px; height: 18px; border-radius: 50%; background: #8e8e93; display: block; }}
.fx-mood {{ position: absolute; inset: 0; background: #fff; overflow: hidden; }}
.fx-mood .mbar {{ position: absolute; left: 50px; right: 50px; top: 64px; height: 100px; border-radius: 50px; background: #EFEFEF; color: #555; font-size: 40px; display: flex; align-items: center; padding: 0 44px; z-index: 2; box-shadow: 0 6px 18px rgba(0,0,0,.08); }}
.fx-mood .mcols {{ position: absolute; left: 24px; right: 24px; top: 200px; display: flex; gap: 16px; }}
.fx-mood .mcol {{ flex: 1; display: flex; flex-direction: column; gap: 16px; }}
.fx-mood .mcol img {{ width: 100%; border-radius: 28px; object-fit: cover; display: block; }}
.fx-mag .mt {{ position: absolute; left: 0; right: 0; top: 40px; text-align: center; line-height: .9; color: #fff; letter-spacing: -.02em; text-shadow: 0 6px 30px rgba(0,0,0,.25); white-space: nowrap; }}
.fx-mag .mi {{ position: absolute; left: 0; right: 0; top: 18px; text-align: center; color: #fff; font-size: 26px; letter-spacing: .3em; text-shadow: 0 2px 10px rgba(0,0,0,.5); }}
.fx-mag .ml {{ position: absolute; left: 60px; bottom: 300px; width: 520px; color: #fff; text-shadow: 0 3px 18px rgba(0,0,0,.55); }}
.fx-mag .ml .big {{ line-height: .9; letter-spacing: -.03em; }}
.fx-mag .ml .sm {{ font-size: 36px; margin-top: 14px; line-height: 1.2; }}
.fx-mag .bc {{ position: absolute; right: 60px; bottom: 300px; width: 210px; height: 130px; background: #fff; padding: 14px 16px 30px; box-sizing: border-box; }}
.fx-mag .bc div {{ height: 100%; background: repeating-linear-gradient(90deg, #111 0 3px, #fff 3px 5px, #111 5px 6px, #fff 6px 10px, #111 10px 14px, #fff 14px 16px); }}
.fx-mag .bc span {{ position: absolute; left: 0; right: 0; bottom: 4px; text-align: center; font: 18px monospace; color: #111; }}
.fx-mag .shade {{ position: absolute; inset: 0; background: linear-gradient(rgba(0,0,0,.28), rgba(0,0,0,0) 32%, rgba(0,0,0,0) 60%, rgba(0,0,0,.35)); }}
.fx-plan {{ position: absolute; left: 130px; width: 820px; padding: 40px 56px 46px; box-sizing: border-box; background: #FFFDF6; box-shadow: 0 22px 54px rgba(0,0,0,.28); transform: rotate(2deg); font-family: {HAND}; color: #2B1A1C; }}
.fx-plan .ptt {{ font-weight: 700; font-size: 78px; display: flex; justify-content: space-between; align-items: baseline; border-bottom: 3px solid rgba(150,75,83,.25); padding-bottom: 8px; margin-bottom: 18px; }}
.fx-plan .pp {{ font-size: 48px; color: {POP}; }}
.fx-plan .pi {{ display: flex; align-items: center; gap: 26px; font-size: 68px; height: 96px; }}
.fx-plan .box {{ position: relative; width: 52px; height: 52px; border: 5px solid #2B1A1C; border-radius: 8px; flex: none; }}
.fx-plan .ck {{ position: absolute; left: -2px; top: -36px; font-weight: 700; font-size: 96px; color: {POP}; }}
.fx-plan .tx {{ position: relative; }}
.fx-plan .st {{ position: absolute; left: -6px; right: -6px; top: 52%; height: 6px; background: {POP}; border-radius: 3px; transform-origin: left center; }}
.fx-ph img {{ position: absolute; width: 330px; height: 420px; object-fit: cover; border: 14px solid #fff; border-bottom-width: 54px; box-shadow: 0 24px 56px rgba(0,0,0,.3); }}
.fx-idx {{ position: absolute; left: 36px; width: 600px; padding: 18px 22px; box-sizing: border-box; border-radius: 26px; display: grid; grid-template-columns: 1fr 1fr; gap: 6px 10px;
  background: rgba(28,22,34,.30); backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px); border: 1.5px solid rgba(255,255,255,.45); }}
.fx-idx .ii {{ color: #fff; font-size: 24px; padding: 4px 12px; border-radius: 30px; white-space: nowrap; }}
"""

def render(kind, c, i, a, b, X):
    """X: dict of build_reel helpers (front, mid, js, quiet, show, sfx, q, font, esc, case, img, MAIN, POP, LIGHT, reel, proj, cam_hold)."""
    front, mid, js, quiet, show, sfx, q, font, esc, img = (X[k] for k in ("front", "mid", "js", "quiet", "show", "sfx", "q", "font", "esc", "img"))
    MAIN, POP, LIGHT = X["MAIN"], X["POP"], X["LIGHT"]
    cid = f"k{i}"

    def chars(text):
        return "".join(f"<span>{esc(ch)}</span>" for ch in text)

    def cutout_video():
        X["cam_hold"](a, b)
        src = cutout(X["reel"], X["proj"], a, b)
        return (f'<video class="fx-cut" src="{src}" muted playsinline data-start="{q(a)}" data-duration="{q(b - a)}" '
                f'data-media-start="0" data-track-index="{40 + i}"></video>') if src else ""

    def enter_mid(fade=0.2):
        js.append(f'tl.set("#{cid}",{{autoAlpha:1}},{q(a)});tl.to("#{cid}",{{autoAlpha:0,duration:{fade}}},{q(b - fade)});')

    if kind == "polaroid":
        quiet.append((a, b))
        mid.append(f'<div id="{cid}" class="fxbg" style="background:{LIGHT}"><div class="fx-pol"><div class="v"><video src="master.mp4" muted playsinline '
                   f'data-start="{q(a)}" data-duration="{q(b - a)}" data-media-start="{q(a)}" data-track-index="{9 + i}"></video></div>'
                   + (f'<div class="c">{esc(c["caption"])}</div>' if c.get("caption") else "") + "</div></div>")
        js.append(f'tl.set("#{cid}",{{autoAlpha:1}},{q(a)});'
                  f'tl.fromTo("#{cid} .fx-pol",{{y:-1700,rotation:-16}},{{y:0,rotation:-4,duration:0.75,ease:"back.out(1.2)"}},{q(a)});'
                  f'tl.to("#{cid} .fx-pol",{{y:1900,rotation:6,duration:0.35,ease:"power3.in"}},{q(b - 0.35)});tl.set("#{cid}",{{autoAlpha:0}},{q(b)});')
        sfx("camara", a, -10); sfx("whoosh", a + 0.05, -14)
    elif kind == "handwrite":
        w = c.get("write", 1.6); n = max(len(c["text"]), 1)
        front.append(f'<div id="{cid}" class="fx-note" style="top:{c.get("y", 260)}px"><div class="t">{chars(c["text"])}</div></div>')
        show(f"#{cid}", a, b)
        js.append(f'tl.fromTo("#{cid}",{{scale:0.7,y:-60,rotation:-8}},{{scale:1,y:0,rotation:-2,duration:0.45,ease:"back.out(1.8)"}},{q(a)});'
                  f'tl.to("#{cid} .t span",{{opacity:1,duration:0.01,stagger:{w / n:.4f}}},{q(a + 0.35)});')
        sfx("swish", a, -14); sfx("typing", a + 0.35, -20, dur=w)
    elif kind == "highlight":
        col = c.get("color", "#F5C3CA")
        front.append(f'<div id="{cid}" class="fx-hlw" style="top:{c.get("y", 1040)}px">'
                     + (f'<div class="fx-hs">{esc(c["small"])}</div>' if c.get("small") else "")
                     + f'<span class="fx-hl"><i style="background:{col}"></i><b style="{font("head", min(112, int(880 / (max(len(c["text"]), 1) * 0.64))))};color:{MAIN}">{esc(c["text"])}</b></span>'
                     + (f'<div class="fx-hs">{esc(c["small2"])}</div>' if c.get("small2") else "") + "</div>")
        quiet.append((a, b)); show(f"#{cid}", a, b)
        js.append(f'tl.fromTo("#{cid} .fx-hl b",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.25}},{q(a)});'
                  f'tl.fromTo("#{cid} .fx-hl i",{{scaleX:0,skewX:-8,rotation:-1.5}},{{scaleX:1,skewX:-8,rotation:-1.5,duration:0.5,ease:"power2.out"}},{q(a + 0.2)});'
                  f'tl.fromTo("#{cid} .fx-hs",{{opacity:0}},{{opacity:1,duration:0.3,stagger:0.25}},{q(a + 0.35)});')
        sfx("swish", a + 0.2, -15)
    elif kind == "notes":
        w = c.get("write", 2.2); text = c["text"]; n = max(len(text), 1)
        title, _, body = text.partition("\n")
        front.append(f'<div id="{cid}" class="fx-notes" style="top:{c.get("y", 240)}px;{font("body", 48)}">'
                     f'<div class="nh"><span>‹ Notas</span><span>OK</span></div><div class="nd">{esc(c.get("date", "hoy"))}</div>'
                     f'<div class="nt"><b style="font-size:56px">{chars(title)}</b>' + (f"<span style='opacity:1'>\n</span>{chars(body)}" if body else "")
                     + '<i class="caret"></i></div></div>')
        show(f"#{cid}", a, b)
        js.append(f'tl.fromTo("#{cid}",{{y:120,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"power3.out"}},{q(a)});'
                  f'tl.to("#{cid} .nt span",{{opacity:1,duration:0.01,stagger:{w / n:.4f}}},{q(a + 0.35)});'
                  f'tl.fromTo("#{cid} .caret",{{opacity:1}},{{opacity:0,duration:0.4,repeat:{int((b - a) / 0.8)},yoyo:true}},{q(a)});')
        sfx("swish", a, -15); sfx("typing", a + 0.35, -18, dur=w)
    elif kind == "chat":
        wa = c.get("style") == "whatsapp"
        msgs = c["messages"]
        html_ = []
        for j, m in enumerate(msgs):
            who = "me" if m.get("from") == "me" else "them"
            dots = '<div class="dots"><i></i><i></i><i></i></div>' if who == "them" else ""
            html_.append(f'<div class="slot">{dots}<div class="m {who}" id="{cid}m{j}">{esc(m["text"])}</div></div>')
        front.append(f'<div id="{cid}" class="fx-chat{" wa" if wa else ""}" style="top:{c.get("y", 260)}px;{font("body", 44)}">{"".join(html_)}</div>')
        show(f"#{cid}", a, b)
        js.append(f'tl.set("#{cid} .m, #{cid} .dots",{{autoAlpha:0}},{q(a)});')
        for j, m in enumerate(msgs):
            t = m.get("t", a + 0.4 + 1.2 * j)
            if m.get("from") != "me":
                js.append(f'tl.set("#{cid} .slot:nth-child({j + 1}) .dots",{{autoAlpha:1}},{q(t - 0.7)});'
                          f'tl.fromTo("#{cid} .slot:nth-child({j + 1}) .dots i",{{y:0}},{{y:-10,duration:0.18,stagger:0.08,repeat:3,yoyo:true}},{q(t - 0.7)});'
                          f'tl.set("#{cid} .slot:nth-child({j + 1}) .dots",{{autoAlpha:0}},{q(t)});')
            js.append(f'tl.fromTo("#{cid}m{j}",{{autoAlpha:0,scale:0.6,y:30}},{{autoAlpha:1,scale:1,y:0,duration:0.32,ease:"back.out(2.2)",transformOrigin:"{"100% 100%" if m.get("from") == "me" else "0% 100%"}"}},{q(t)});')
            sfx("pop", t, -14)
    elif kind == "moodboard":
        ims = [img(s) for s in c["images"]]
        cols = [[], [], []]
        hs = [520, 380, 460, 600, 420, 500, 360, 560, 440]
        for k, s in enumerate(ims * (1 if len(ims) >= 9 else (9 // max(len(ims), 1) + 1))):
            if k >= 9: break
            cols[k % 3].append(f'<img src="{s}" style="height:{hs[k]}px" />')
        mid.append(f'<div id="{cid}" class="fx-mood"><div class="mbar" style="{font("body", 40)}">🔍&nbsp;&nbsp;{esc(c.get("query", "mi moodboard aesthetic"))}</div>'
                   f'<div class="mcols">' + "".join(f'<div class="mcol">{"".join(col)}</div>' for col in cols) + "</div>"
                   + (cutout_video() if c.get("cutout", True) else "") + "</div>")
        enter_mid()
        js.append(f'tl.fromTo("#{cid} .mcol img",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(1.6)",stagger:0.06}},{q(a)});'
                  f'tl.fromTo("#{cid} .mcol:nth-child(2)",{{y:-80}},{{y:-260,duration:{b - a:.2f},ease:"none"}},{q(a)});'
                  f'tl.fromTo("#{cid} .mcol:nth-child(odd)",{{y:0}},{{y:-140,duration:{b - a:.2f},ease:"none"}},{q(a)});')
        sfx("swish", a, -12)
    elif kind == "magazine":
        quiet.append((a, b))
        title = c.get("title", "PAMELA")
        lines = c.get("lines", ["10 efectos", "para editar con Claude"])
        size = min(330, int(1000 / max(len(title), 1) / 0.80))
        mid.append(f'<div id="{cid}" class="fxbg fx-mag"><div class="shade"></div>'
                   f'<div class="mi" style="{font("body", 26)}">{esc(c.get("issue", "EDICIÓN ESPECIAL · Nº 12"))}</div>'
                   f'<div class="mt" style="{font("accent", size)};font-style:normal;top:{c.get("y", 40)}px">{esc(title)}</div>'
                   + (cutout_video() if c.get("cutout", True) else "")
                   + f'<div class="ml"><div class="big" style="{font("head", 92)}">{esc(lines[0])}</div>'
                   + "".join(f'<div class="sm" style="{font("body", 36)}">{esc(x)}</div>' for x in lines[1:]) + "</div>"
                   f'<div class="bc"><div></div><span>8 412345 001226</span></div></div>')
        enter_mid()
        js.append(f'tl.fromTo("#{cid} .mt",{{y:-120,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"power3.out"}},{q(a)});'
                  f'tl.fromTo("#{cid} .ml > div, #{cid} .bc, #{cid} .mi",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.35,stagger:0.12}},{q(a + 0.3)});')
        sfx("camara", a, -11); sfx("whoosh", a + 0.05, -15)
    elif kind == "planner":
        items, checks = c["items"], c.get("checks", [])
        front.append(f'<div id="{cid}" class="fx-plan" style="top:{c.get("y", 220)}px"><div class="ptt"><span>{esc(c.get("title", "mi agenda"))}</span>'
                     f'<span class="pp">{esc(c.get("tag", "pendientes"))}</span></div>'
                     + "".join(f'<div class="pi"><span class="box"><span class="ck" id="{cid}c{j}">✓</span></span><span class="tx" id="{cid}t{j}">{esc(x)}<i class="st" id="{cid}s{j}"></i></span></div>'
                               for j, x in enumerate(items)) + "</div>")
        show(f"#{cid}", a, b)
        js.append(f'tl.fromTo("#{cid}",{{scale:0.7,y:-60,rotation:-6}},{{scale:1,y:0,rotation:2,duration:0.45,ease:"back.out(1.8)"}},{q(a)});'
                  f'tl.set("#{cid} .ck",{{autoAlpha:0}},{q(a)});tl.set("#{cid} .st",{{scaleX:0}},{q(a)});')
        for j, t in enumerate(checks):
            js.append(f'tl.fromTo("#{cid}c{j}",{{autoAlpha:0,scale:0.2}},{{autoAlpha:1,scale:1,duration:0.25,ease:"back.out(3)"}},{q(t)});'
                      f'tl.to("#{cid}s{j}",{{scaleX:1,duration:0.3,ease:"power2.out"}},{q(t + 0.1)});tl.to("#{cid}t{j}",{{opacity:0.55,duration:0.3}},{q(t + 0.1)});')
            sfx("click", t, -12)
        sfx("swish", a, -14)
    elif kind == "photos":
        ims = [img(s) for s in c["images"]][:6]
        spots = c.get("spots") or [(40, 300, -10), (710, 260, 9), (20, 820, 7), (730, 780, -8), (380, 120, 3), (380, 1180, -4)]
        mid.append(f'<div id="{cid}" class="fxbg fx-ph">' + "".join(
            f'<img src="{s}" style="left:{x}px;top:{y}px;transform:rotate({r}deg)" />' for s, (x, y, r) in zip(ims, spots))
            + (cutout_video() if c.get("cutout", True) else "") + "</div>")
        enter_mid()
        js.append(f'tl.fromTo("#{cid} img",{{scale:0.5,opacity:0,y:120}},{{scale:1,opacity:1,y:0,duration:0.5,ease:"back.out(1.7)",stagger:0.1}},{q(a)});')
        sfx("swish", a, -12)
    elif kind == "index":
        items, marks = c["items"], c.get("marks", [])
        front.append(f'<div id="{cid}" class="fx-idx" style="top:{c.get("y", 60)}px;{font("body", 24)}">'
                     + "".join(f'<div class="ii" id="{cid}i{j}">{j + 1}. {esc(x)}</div>' for j, x in enumerate(items)) + "</div>")
        show(f"#{cid}", a, b)
        for j, t in enumerate(marks):
            js.append(f'tl.set("#{cid}i{j}",{{backgroundColor:"{POP}"}},{q(t)});')
            if j + 1 < len(marks):
                js.append(f'tl.set("#{cid}i{j}",{{backgroundColor:"rgba(0,0,0,0)",opacity:0.6}},{q(marks[j + 1])});')

def cutout(reel, proj, a, b):
    """Speaker cut out of master.mp4 between a and b, as a transparent webm (cached)."""
    d = Path(reel).resolve() / "cutouts"; d.mkdir(exist_ok=True)
    out = d / f"{a:.2f}_{b:.2f}.webm"
    if not out.exists():
        seg = d / f"{a:.2f}_{b:.2f}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", f"{b - a:.3f}", "-i", str(Path(reel) / "master.mp4"),
                        "-an", "-c:v", "libx264", "-crf", "14", str(seg)], check=True)
        r = subprocess.run(["npx", "-y", "hyperframes@0.8.145", "remove-background", str(seg), "-o", str(out), "--quality", "best", "--json"],
                           cwd="/tmp", capture_output=True, text=True)
        if r.returncode or not out.exists():
            print(f"warning: cutout failed for {a}-{b}: {(r.stdout + r.stderr)[-400:]}"); return ""
    (Path(proj) / "cut").mkdir(exist_ok=True)
    shutil.copy(out, Path(proj) / "cut" / out.name)
    return f"cut/{out.name}"
