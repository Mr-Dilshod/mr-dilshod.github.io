import json, html
G="https://mr-dilshod.github.io/"
LANGS=[
 ("ru","Русский","Открыть",[
  ("soedinyaem-zvuki","Соединяем звуки","s – a – t → sat: сливаем звуки в слова."),
  ("bukvy-obmanshchiki","Буквы-обманщики","b или d? yes — не «уес», pen — не «рен»."),
  ("slushay-i-povtoryay","Слушай и повторяй","Нажмите на слово, послушайте, повторите."),
  ("bez-lishnikh-zvukov","Без лишних звуков","six — не «сикис», milk — не «милик»."),
  ("ne-pereputay","Не перепутай!","Читаем по-английски, а не по-русски."),
  ("teplyy-zvuk-h","Тёплый звук H","Английский h — это не русское «х»."),
  ("zvuk-th","Звук TH","Язык между зубами: think и this."),
  ("dlinnoe-o","Длинное «о»","aw, au, augh, al — долгое «о-о-о»."),
  ("na-odnom-dykhanii","На одном дыхании","an apple → «a-napple»: читаем слитно.")]),
 ("tg","Тоҷикӣ","Кушодан",[
  ("sadoho-payvast","Садоҳоро пайваст мекунем","s – a – t → sat: садоҳоро ба калима мепайвандем."),
  ("harfhoi-fireband","Ҳарфҳои фиребанда","b ё d? yes — «уес» не, pen — «рен» не."),
  ("shunav-va-takror-kun","Гӯш кун ва такрор кун","Калимаро ламс кунед, гӯш кунед, такрор кунед."),
  ("be-sadoi-ziyodati","Бе садоҳои зиёдатӣ","six — «сикис» не, milk — «милик» не."),
  ("omekhta-nakun","Омехта накун!","Англисиро ба тарзи англисӣ мехонем."),
  ("sadoi-garmi-h","Садои гарми H","h-и англисӣ — «ҳ»-и мо, на «х»."),
  ("sadoi-th","Садои TH","Забон байни дандонҳо: think ва this."),
  ("o-i-daroz","«О»-и дароз","aw, au, augh, al — «о-о-о»-и дароз."),
  ("bo-yak-nafas","Бо як нафас","an apple → «a-napple»: пайваста мехонем.")]),
 ("uz","Oʻzbekcha","Ochish",[
  ("tovushlarni-ulaymiz","Tovushlarni ulaymiz","s – a – t → sat: tovushlarni ulab oʻqiymiz."),
  ("aldamchi-harflar","Aldamchi harflar","b yoki d? yes — «ues» emas, pen — «ren» emas."),
  ("eshit-va-takrorla","Eshit va takrorla","Soʻzni bosing, tinglang, takrorlang."),
  ("ortiqcha-tovush-yoq","Ortiqcha tovush yoʻq","six — «sikis» emas, milk — «milik» emas."),
  ("chalkashtirma","Chalkashtirma!","Inglizchani inglizcha oʻqiymiz."),
  ("iliq-h-tovushi","Iliq H tovushi","Inglizcha h — «x» emas, «havo»dagi kabi."),
  ("th-tovushi","TH tovushi","Til tishlar orasida: think va this."),
  ("uzun-o","Uzun «o»","aw, au, augh, al — uzun «o-o-o»."),
  ("bir-nafasda","Bir nafasda oʻqiymiz","an apple → «a-napple»: ulab oʻqiymiz.")]),
]
css='''<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700;9..144,800&family=Manrope:wght@500;700;800&family=Bodoni+Moda:ital,opsz,wght@0,6..96,600;1,6..96,700&display=swap" rel="stylesheet">
<style>
.dE{color-scheme:light;--paper:#F7F3FC;--card:#FFFFFF;--ink:31,42,68;--line:rgba(var(--ink),.14);--soft:#5A6478;--text:#1F2A44;--p1:#8A4FC7;--p2:#6E36A8;--wm:#13213F;
  --serif:'Fraunces',Georgia,'Times New Roman',serif;--sans:'Manrope','Segoe UI',system-ui,sans-serif;--mark:'Bodoni Moda','Playfair Display',Georgia,serif;
  background:var(--paper);color:var(--text);font:500 16px/1.4 var(--sans);-webkit-font-smoothing:antialiased;max-width:820px;margin:0 auto;border-radius:18px;overflow:hidden;text-align:left}
.dE *{box-sizing:border-box}.dE p{margin:0}
.dE .top{display:flex;align-items:center;padding:12px 18px;border-bottom:3px solid rgba(var(--ink),.07)}
.dE .brand{display:inline-flex;align-items:center;gap:8px}
.dE .badge{width:30px;height:30px;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle at 35% 30%,#1D3461,#0F1F3D 70%);box-shadow:inset 0 0 0 1.5px #E7B95B;font:italic 700 17px/1 var(--mark);color:#E7B95B}
.dE .wm{font:600 21px/1 var(--mark);letter-spacing:.02em;color:var(--wm)}
.dE .main{padding:16px 16px 20px;display:grid;gap:14px}
.dE .hero{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:16px 18px;border-radius:16px;background:linear-gradient(135deg,#8A4FC7,#5E2A96);box-shadow:0 8px 20px rgba(94,42,150,.22)}
.dE .hero .eye{font:800 11px/1.3 var(--sans);letter-spacing:.16em;text-transform:uppercase;color:#E6D4FF;margin:0 0 4px}
.dE h1{font:800 clamp(26px,7vw,36px)/1.1 var(--serif);margin:0;letter-spacing:-.015em;color:#FFF}
.post-body .dE h1{color:#FFFFFF!important;font-family:var(--serif)!important;text-align:left!important;margin:0!important;line-height:1.1!important}
.post-body .dE h1::after{content:none!important;display:none!important}
.dE .hero .meta{color:#F1E8FF;font-size:13px;margin-top:4px}
.dE .hero .ab{flex:none;width:48px;height:48px;border-radius:13px;display:grid;place-items:center;background:rgba(255,255,255,.16);box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.35);color:#FFF;font:800 21px/1 var(--serif);transform:rotate(-4deg)}
.dE .tabs input{position:absolute;opacity:0;pointer-events:none}
.dE .tabbar{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:5px}
.dE .tabbar label{cursor:pointer;text-align:center;padding:9px 4px;border-radius:10px;font-weight:800;font-size:15px;color:var(--soft);user-select:none;white-space:nowrap}
.dE .pane{display:none;margin-top:12px;grid-template-columns:1fr;gap:8px}
.dE #lr-ru:checked~.tabbar label[for=lr-ru],.dE #lr-tg:checked~.tabbar label[for=lr-tg],.dE #lr-uz:checked~.tabbar label[for=lr-uz]{background:var(--p2);color:#FFF}
.dE #lr-ru:checked~.p-ru,.dE #lr-tg:checked~.p-tg,.dE #lr-uz:checked~.p-uz{display:grid}
.dE a.row{display:flex;align-items:center;gap:12px;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--p1);border-radius:12px;padding:10px 12px;text-decoration:none!important;color:var(--text)!important;transition:transform .15s,box-shadow .15s}
.dE a.row:hover{transform:translateY(-1px);box-shadow:0 4px 12px rgba(94,42,150,.12)}
.dE .n{flex:none;width:30px;height:30px;border-radius:50%;display:grid;place-items:center;background:rgba(110,54,168,.12);color:#5E2A96;font-weight:800;font-size:15px}
.dE .t{flex:1;min-width:0;display:grid;gap:2px}
.dE .t b{font:800 16px/1.25 var(--sans)!important;color:var(--text)!important}
.dE .t small{font-size:13px;line-height:1.3;color:var(--soft)}
.dE .go{flex:none;color:var(--p2);font-weight:800;font-size:18px}
.dE .tip{font-size:13px;color:var(--soft);text-align:center}
.dE .foot{padding:10px 18px 14px;font-size:13px;color:var(--soft);border-top:1px solid var(--line)}
.post-body .dE .foot b{font:600 15px var(--mark)!important;color:var(--wm)!important}
@media (min-width:640px){.dE .pane{grid-template-columns:1fr 1fr}}
</style>'''
out=[ "<!-- Ⓓ English — Learn to Read page for Blogger (compact: one language at a time). Paste into the page editor in HTML view. -->", css,
 '<div class="dE">','  <div class="top"><span class="brand" aria-label="Ⓓ English"><span class="badge" aria-hidden="true">D</span><span class="wm">English</span></span></div>',
 '  <div class="main">',
 '    <div class="hero"><div><p class="eye">Ⓓ English self-study</p><h1>Learn to Read</h1><p class="meta">Учимся читать / Хонданро меомӯзем / Oʻqishni oʻrganamiz</p></div><span class="ab" aria-hidden="true">Aa</span></div>',
 '    <div class="tabs">']
for i,(c,_,_,_) in enumerate(LANGS):
    out.append(f'      <input type="radio" name="lr" id="lr-{c}"{" checked" if i==0 else ""}>')
out.append('      <div class="tabbar">'+"".join(f'<label for="lr-{c}">{n}</label>' for c,n,_,_ in LANGS)+'</div>')
for c,n,open_,items in LANGS:
    out.append(f'      <div class="pane p-{c}">')
    for k,(f,t,d) in enumerate(items,1):
        out.append(f'        <a class="row" href="{G}{f}.html" target="_blank" rel="noopener" title="{html.escape(open_)}"><span class="n">{k}</span><span class="t"><b>{html.escape(t)}</b><small>{html.escape(d)}</small></span><span class="go">&#8594;</span></a>')
    out.append('      </div>')
out += ['    </div>',
 '    <p class="tip">Открывайте в <b>Google Chrome</b> / Дар <b>Google Chrome</b> кушоед / <b>Google Chrome</b>da oching</p>',
 '  </div>','  <div class="foot">Made by <b>Mr. Dilshod</b></div>','</div>',
 '<script>(function(){try{var k="dE-lr",v=localStorage.getItem(k),r=v&&document.getElementById("lr-"+v);if(r)r.checked=true;document.querySelectorAll(".dE .tabs input").forEach(function(i){i.addEventListener("change",function(){localStorage.setItem(k,i.id.slice(3))})})}catch(e){}})();</script>']
s="\n".join(out)+"\n"
open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"..","blog","reading.html"),"w",encoding="utf-8").write(s); print(len(s))
