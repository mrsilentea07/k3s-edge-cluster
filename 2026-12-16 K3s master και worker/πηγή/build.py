# Φτιάχνει το PDF από το guide.md. Χρήση: python build.py guide.md out.pdf
import re, sys, html
import markdown, weasyprint
F='font-family="DejaVu Sans"'
BLUE,GREEN,PURP,GREY,AMB='#17406d','#1f6f43','#6b3fa0','#5b6673','#c77700'
def t(x,y,s,size=10.5,c='#1d2733',b=0,a='middle',mono=0):
    fam='font-family="DejaVu Sans Mono"' if mono else F
    return f'<text x="{x}" y="{y}" {fam} font-size="{size}" fill="{c}" font-weight="{"bold" if b else "normal"}" text-anchor="{a}">{html.escape(s)}</text>'
def box(x,y,w,h,title,lines=(),c=BLUE,fill='#f3f6fa',dash=0):
    o=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{c}" stroke-width="1.6" {"stroke-dasharray=\'5 4\'" if dash else ""}/>'
    o+=t(x+w/2,y+19,title,11.5,c,1)
    for i,l in enumerate(lines): o+=t(x+w/2,y+37+i*15,l,9.5)
    return o
def arr(x1,y1,x2,y2,label='',c=GREY,dash=0,lx=None,ly=None,both=0):
    import math
    an=math.atan2(y2-y1,x2-x1)
    def head(x,y,an):
        p=[(x,y)]+[(x-9*math.cos(an+d),y-9*math.sin(an+d)) for d in(.42,-.42)]
        return '<polygon points="'+' '.join(f'{a:.1f},{b:.1f}' for a,b in p)+f'" fill="{c}"/>'
    o=f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="1.7" {"stroke-dasharray=\'5 4\'" if dash else ""}/>'+head(x2,y2,an)
    if both: o+=head(x1,y1,an+math.pi)
    if label: o+=t(lx if lx is not None else (x1+x2)/2, ly if ly is not None else (y1+y2)/2-6,label,9.5,c,1)
    return o
def svg(h,*p,w=680): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%">{"".join(p)}</svg>'
D={}
D['network']=svg(335,
 box(10,10,200,58,'Δίκτυο πανεπιστημίου',['internet'],GREY,'#f5f5f5'),
 box(10,130,200,88,'Laptop',['192.168.1.100','από εδώ δίνουμε εντολές','και μοιράζουμε αρχεία'],AMB,'#fff8ec'),
 box(285,130,130,88,'Router',['192.168.1.1','TP-Link VR400','χωρίς internet'],GREY,'#f5f5f5'),
 box(480,60,190,104,'Mini PC · MASTER',['edge-srv1','192.168.1.11','Intel NUC, 8 GB RAM','K3s server'],BLUE),
 box(480,215,190,104,'RPi 3B · WORKER',['edge-ag1','192.168.1.12','ARM, 1 GB RAM','K3s agent (τελευταίο βήμα)'],GREEN,'#eff8f2'),
 arr(110,130,110,70,'Wi-Fi',AMB,1,145,104,1),
 arr(212,174,283,174,'καλώδιο',GREY,0,248,164,1),
 arr(417,158,478,118,'καλώδιο',GREY,0,437,118,1),
 arr(417,192,478,258,'Wi-Fi',GREY,1,425,240,1),
 t(350,325,'Συνεχής γραμμή: καλώδιο   ·   Διακεκομμένη: Wi-Fi',9,GREY))
D['roles']=svg(162,
 t(165,18,'Αρχικό σχέδιο (15/12)',11.5,GREY,1), t(515,18,'Νέο σχέδιο (16/12)',11.5,BLUE,1),
 box(15,32,140,70,'RPi 3B+',['master','1 GB RAM'],GREY,'#f5f5f5'), box(175,32,140,70,'RPi 3B',['worker','1 GB RAM'],GREY,'#f5f5f5'),
 arr(325,67,355,67),
 box(365,32,145,70,'Mini PC (NUC)',['master','8 GB RAM, SSD'],BLUE), box(525,32,145,70,'RPi 3B',['worker','1 GB RAM, microSD'],GREEN,'#eff8f2'),
 t(340,135,'Ο master κρατάει την κατάσταση όλου του cluster και γράφει συχνά στον δίσκο.',10),
 t(340,153,'Θέλει λοιπόν μνήμη και SSD. Ο worker μπορεί να είναι μικρός.',10))
D['k3s']=svg(330,
 '<rect x="10" y="10" width="345" height="250" rx="9" fill="#f3f6fa" stroke="#17406d" stroke-width="1.6"/>',
 t(182,30,'edge-srv1 · K3s server (master)',12,BLUE,1),
 box(25,45,150,58,'API server',['η «πόρτα», θύρα 6443'],BLUE,'#fff'),
 box(190,45,150,58,'Scheduler',['ποιο node τρέχει τι'],BLUE,'#fff'),
 box(25,115,150,58,'Controllers',['διορθώνουν ό,τι χαλάει'],BLUE,'#fff'),
 box(190,115,150,58,'SQLite',['η μνήμη του cluster'],BLUE,'#fff'),
 box(25,188,315,60,'kubelet + containerd',['τρέχει και ο master pods: coredns, metrics-server…'],GREY,'#fff'),
 '<rect x="445" y="10" width="225" height="250" rx="9" fill="#eff8f2" stroke="#1f6f43" stroke-width="1.6"/>',
 t(557,30,'edge-ag1 · K3s agent (worker)',11,GREEN,1),
 box(460,45,195,58,'kubelet',['εκτελεί τις εντολές του master'],GREEN,'#fff'),
 box(460,115,195,58,'containerd',['ανοίγει και κλείνει containers'],GREEN,'#fff'),
 box(460,188,195,60,'pods',['οι εφαρμογές μας'],GREEN,'#fff'),
 arr(443,74,357,74,'6443',BLUE,0,400,66), arr(357,218,443,218,'flannel',GREY,1,400,209,1),
 box(25,282,150,40,'kubectl (εσύ)',[],AMB,'#fff8ec'), '<polyline points="25,302 17,302 17,74" fill="none" stroke="#c77700" stroke-width="1.7"/>',arr(16,74,25,74,'',AMB),
 t(190,306,'Εσύ μιλάς μόνο στον API server. Εκείνος τα κανονίζει με τους υπόλοιπους.',9.5,GREY,0,'start'))
D['files']=svg(220,
 box(10,70,125,76,'Internet',['github.com','get.k3s.io'],GREY,'#f5f5f5'),
 box(225,60,175,98,'Laptop',['Desktop/k3s-offline/','master/  (amd64)','worker/  (arm64)'],AMB,'#fff8ec'),
 box(500,10,170,80,'Mini PC',['~/k3s','θέλει τα amd64'],BLUE), box(500,135,170,80,'RPi 3B',['~/k3s','θέλει τα arm64'],GREEN,'#eff8f2'),
 arr(137,108,223,108,'curl',GREY), arr(402,90,498,50,'wget (HTTP)',BLUE,0,440,48), arr(402,128,498,175,'scp (SSH)',GREEN,0,428,172),
 t(312,185,'+ έλεγχος sha256sum',9.5,GREY))
D['keys']=svg(165,
 box(10,20,220,100,'Laptop',['ιδιωτικό κλειδί: id_ed25519','= το κλειδί','δεν φεύγει ποτέ από εδώ'],AMB,'#fff8ec'),
 box(450,20,220,100,'RPi και mini PC',['δημόσιο κλειδί στο','~/.ssh/authorized_keys','= η κλειδαριά'],BLUE),
 arr(232,70,448,70,'ssh χρήστης@IP',BLUE,0,340,60), t(340,92,'κρυπτογραφημένη σύνδεση',9.5,GREY),
 t(340,148,'Μπαίνει μόνο όποιος έχει το κλειδί που ταιριάζει στην κλειδαριά. Δεν ταξιδεύει κωδικός.',10))
D['token']=svg(222,
 box(10,10,190,62,'1. Master',['φτιάχνει το token'],BLUE), box(245,10,190,62,'2. Laptop',['το μεταφέρει με δύο ssh'],AMB,'#fff8ec'), box(480,10,190,62,'3. RPi',['το φυλάει σε αρχείο'],GREEN,'#eff8f2'),
 arr(202,41,243,41), arr(437,41,478,41),
 box(480,120,190,62,'4. RPi: install.sh agent',['URL + token'],GREEN,'#eff8f2'), arr(575,74,575,118),
 box(245,120,190,62,'5. Master: έλεγχος',['είναι σωστό το token;'],BLUE), arr(478,151,437,151),
 box(10,120,190,62,'6. Ready',['kubectl get nodes: 2'],BLUE), arr(243,151,202,151,),
 t(340,215,'Τα βήματα 1 έως 3 έγιναν. Τα 4 έως 6 είναι το τελευταίο στάδιο.',10,GREY))
D['install']=svg(202,
 box(10,10,205,66,'export …',['K3S_URL: πού είναι ο master','K3S_TOKEN: το κλειδί'],AMB,'#fff8ec'),
 box(10,100,205,66,'agent --node-ip …',['ο ρόλος και','το δίκτυο'],AMB,'#fff8ec'),
 box(265,48,150,80,'install.sh',['διαβάζει, ελέγχει,','φτιάχνει υπηρεσία'],GREY,'#f5f5f5'),
 box(470,48,200,80,'υπηρεσία k3s-agent',['ξεκινά τώρα και','σε κάθε άνοιγμα'],GREEN,'#eff8f2'),
 arr(217,43,263,72), arr(217,133,263,104), arr(417,88,468,88), arr(570,130,570,175), t(570,195,'σύνδεση στον master, 192.168.1.11:6443',9.5,GREEN,1))
D['disk']=''
CSS=open('style.css',encoding='utf8').read()
src=open(sys.argv[1],encoding='utf8').read()
TAG={'laptop':('LAPTOP','lap'),'rpi':('RPI','rpi'),'minipc':('MINI PC','nuc'),'recovery':('MINI PC · RECOVERY','nuc')}
def where(m):
    n,c=TAG[m[1]]; return f'<p class="where"><span class="tag {c}">{n}</span> {markdown.markdown(m[2])[3:-4] if m[2] else ""}</p>\n'
src=re.sub(r'^@(laptop|rpi|minipc|recovery) ?(.*)$',where,src,flags=re.M)
src=re.sub(r'^%%(\w+) (.*)$',lambda m:f'<figure>{D[m[1]]}<figcaption>{m[2]}</figcaption></figure>\n',src,flags=re.M)
src=src.replace('✓',' <span class="ok">Έγινε</span>').replace('◌',' <span class="todo">Μένει</span>')
md=markdown.Markdown(extensions=['tables','fenced_code','admonition','toc','sane_lists','md_in_html'],extension_configs={'toc':{'toc_depth':'1-2','slugify':lambda v,s:'s'+str(abs(hash(v)))}})
body=md.convert(src)
body=re.sub(r'<pre><code class="language-(\w+)">',lambda m:f'<pre class="{m[1]}"><code>',body)
body=body.replace('[TOC2]',md.toc)
weasyprint.HTML(string=f'<html lang="el"><head><meta charset="utf8"><title>Από το μηδέν σε K3s cluster</title><style>{CSS}</style></head><body>{body}</body></html>',base_url='.').write_pdf(sys.argv[2])
