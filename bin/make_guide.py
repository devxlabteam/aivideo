#!/usr/bin/env python3
"""make_guide.py <content.json> <out.html>
Emits the companion-guide HTML in the series house style, colored by content['color'].
content: color, eyebrow, title, accent (word in title to color), sub, source, lede(html),
 chips[], chip_pale, sections:[{num,heading,intro(html)?,bullets[]?,note:{kicker,text}?,quote:{text,cite}?,subs:[{h3,text}]?}],
 frases[], qa:[{q,a}], video_footer"""
import json, sys, html as _h
PAL={
 "carmesi":("#E6383B","#A01B1E","#F29FA0","#FBDEDE","#FCEFEF","#2A1C1C","#6A5555","#EFD9D9"),
 "vino":("#8C1D2F","#6B1120","#BE5C68","#EBD4D8","#F8EEF0","#241419","#6F565C","#E6D5D9"),
 "navy":("#1F4E79","#163A5E","#86AFD6","#D6E3F2","#EDF2F8","#18212E","#56616F","#DCE3EC"),
 "anaranjado":("#E8590C","#9A4507","#F6A96B","#FBE4D1","#FCF3EC","#2A211C","#6A5E55","#EADFD6"),
 "menta":("#17A177","#0F7052","#7ED0B4","#CFEDE1","#EAF4EF","#1E2A25","#54615A","#D7E8E0"),
 "consola":("#1F8A3B","#146329","#8FD4A0","#D6F0DD","#EEF8F1","#15231A","#55635A","#D7E8DC"),
 "emporio":("#D9A520","#6E5200","#E6C56A","#F6E6BE","#FBF4E4","#241F14","#6A6253","#ECE2CC"),
}
def esc(s): return s  # content already HTML-safe/intentional
def main(cj, out):
    c=json.load(open(cj)); b,ia,mid,pale,panel,ink,soft,rule=PAL[c.get("color","carmesi")]
    title=c["title"]
    if c.get("accent"): title=title.replace(c["accent"], f'<span class="accent">{c["accent"]}</span>',1)
    S=[]
    S.append(f'''<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{c["eyebrow"]} — guía</title><style>
 :root{{ --brand:{b}; --ink-accent:{ia}; --mid:{mid}; --pale:{pale}; --panel:{panel}; --ink:{ink}; --ink-soft:{soft}; --rule:{rule}; --paper:#fff; }}
 html{{ -webkit-print-color-adjust:exact; print-color-adjust:exact; }} *{{ box-sizing:border-box; }}
 body{{ margin:0; background:var(--panel); color:var(--ink); font-family:Georgia,"Times New Roman",serif; font-size:18px; line-height:1.62; }}
 .wrap{{ max-width:76ch; margin:0 auto; background:var(--paper); padding:66px 72px 80px; box-shadow:0 1px 40px rgba(40,28,28,.07); }}
 h1,h2,h3,.eyebrow,.num,.tac b,th,.chip,cite,.kicker,.qa .q{{ font-family:"Helvetica Neue",Helvetica,Arial,sans-serif; }}
 .eyebrow{{ text-transform:uppercase; letter-spacing:.22em; font-size:12.5px; font-weight:700; color:var(--ink-accent); }}
 header.masthead{{ border-bottom:3px solid var(--brand); padding-bottom:26px; margin-bottom:34px; }}
 h1{{ font-size:40px; line-height:1.08; margin:14px 0 10px; letter-spacing:-.5px; font-weight:800; }} h1 .accent{{ color:var(--brand); }}
 .sub{{ font-size:19px; color:var(--ink-soft); margin:0 0 14px; font-style:italic; }}
 .source{{ font-family:"Helvetica Neue",Helvetica,Arial,sans-serif; font-size:12.5px; letter-spacing:.04em; color:var(--ink-soft); text-transform:uppercase; }}
 .lede{{ font-size:20px; line-height:1.56; margin:0 0 30px; }} .lede b{{ color:var(--ink-accent); }}
 section{{ margin:0 0 30px; }} h2{{ font-size:25px; font-weight:800; margin:40px 0 6px; display:flex; align-items:baseline; gap:16px; letter-spacing:-.3px; }}
 h2 .num{{ color:var(--brand); font-size:32px; font-weight:800; line-height:1; min-width:44px; }} h3{{ font-size:18px; font-weight:700; margin:22px 0 4px; }} p{{ margin:12px 0; }}
 ul.tac{{ list-style:none; padding:0; margin:14px 0; }} ul.tac li{{ position:relative; padding-left:26px; margin:9px 0; }}
 ul.tac li::before{{ content:""; position:absolute; left:4px; top:.62em; width:9px; height:9px; background:var(--brand); border-radius:2px; }} ul.tac b{{ color:var(--ink-accent); font-weight:700; }}
 .note{{ background:var(--panel); border-left:4px solid var(--brand); padding:14px 20px; margin:18px 0; border-radius:0 6px 6px 0; }}
 .note .kicker{{ text-transform:uppercase; letter-spacing:.18em; font-size:11.5px; font-weight:700; color:var(--ink-accent); margin:0 0 4px; }} .note p{{ margin:4px 0; }}
 blockquote{{ margin:22px 0; padding:4px 0 4px 24px; border-left:3px solid var(--mid); font-size:22px; line-height:1.4; font-style:italic; }}
 blockquote cite{{ display:block; font-style:normal; font-size:12.5px; letter-spacing:.06em; text-transform:uppercase; color:var(--ink-soft); margin-top:8px; }}
 .chips{{ margin:18px 0 2px; }} .chip{{ display:inline-block; background:var(--ink-accent); color:#fff; font-size:12.5px; font-weight:700; letter-spacing:.04em; padding:6px 14px; border-radius:40px; margin:0 8px 8px 0; }} .chip.pale{{ background:var(--pale); color:var(--ink-accent); }}
 .qa .q{{ font-weight:700; color:var(--ink-accent); margin:16px 0 2px; }} .qa .a{{ margin:2px 0 0; }}
 footer{{ margin-top:40px; padding-top:18px; border-top:1px solid var(--rule); font-size:13px; color:var(--ink-soft); }}
 @media print{{ @page{{ margin:18mm 20mm; }} body{{ background:#fff; font-size:11.5pt; }} .wrap{{ box-shadow:none; max-width:none; padding:0; }} h1{{ font-size:26pt; }} h2{{ font-size:17pt; }} h2 .num{{ font-size:21pt; }} blockquote{{ font-size:14pt; }} .lede{{ font-size:13pt; }} .note,blockquote,section,h2{{ break-inside:avoid; }} h2,h3{{ break-after:avoid; }} }}
</style></head><body><div class="wrap">''')
    S.append(f'<header class="masthead"><div class="eyebrow">{c["eyebrow"]}</div><h1>{title}</h1><p class="sub">{c["sub"]}</p><div class="source">{c["source"]}</div></header>')
    S.append(f'<p class="lede">{c["lede"]}</p>')
    if c.get("chips"):
        ch="".join(f'<span class="chip">{x}</span>' for x in c["chips"])
        if c.get("chip_pale"): ch+=f'<span class="chip pale">{c["chip_pale"]}</span>'
        S.append(f'<div class="chips">{ch}</div>')
    for s in c["sections"]:
        S.append(f'<section><h2><span class="num">{s["num"]}</span> {s["heading"]}</h2>')
        if s.get("intro"): S.append(f'<p>{s["intro"]}</p>')
        for sub in s.get("subs",[]): S.append(f'<h3>{sub["h3"]}</h3><p>{sub["text"]}</p>')
        if s.get("bullets"): S.append('<ul class="tac">'+''.join(f'<li>{x}</li>' for x in s["bullets"])+'</ul>')
        if s.get("note"): S.append(f'<div class="note"><div class="kicker">{s["note"]["kicker"]}</div><p>{s["note"]["text"]}</p></div>')
        if s.get("quote"): S.append(f'<blockquote>{s["quote"]["text"]}<cite>{s["quote"]["cite"]}</cite></blockquote>')
        S.append('</section>')
    if c.get("frases"):
        S.append('<section><h2><span class="num">“</span> Frases que se quedan</h2><ul class="tac">'+''.join(f'<li>{x}</li>' for x in c["frases"])+'</ul></section>')
    if c.get("qa"):
        S.append('<section><h2><span class="num">?</span> Para reflexionar</h2><div class="qa">'+''.join(f'<p class="q">{x["q"]}</p><p class="a">{x["a"]}</p>' for x in c["qa"])+'</div></section>')
    S.append(f'<footer>{c["video_footer"]}</footer></div></body></html>')
    open(out,"w").write("".join(S))
    print("wrote",out)
if __name__=="__main__": main(sys.argv[1],sys.argv[2])
