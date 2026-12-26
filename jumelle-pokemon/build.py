"""Construit le PROTOTYPE de l'appli jumelle Pokémon à partir de ../template.html (moteur commun), sans toucher à booster-sim.
Usage : python3 build.py DOSSIER_SORTIE   (pk.json doit exister : gen_pk.py)
Chaque modification du moteur est un remplacement vérifié : si template.html change à cet endroit, le script s'arrête au lieu de mal faire.
Rien n'est publié. Le décor et l'hôte sont encore ceux de la boutique : ils attendent les choix de Norah."""
import json, os, re, shutil, sys

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
t = open(os.path.join(R, 'template.html'), encoding='utf-8').read()


def rep(a, b, n=1):
    global t
    assert t.count(a) == n, f'{t.count(a)} fois au lieu de {n} : {a[:70]}'
    t = t.replace(a, b)


# 1. tirage : poids propres à chaque emplacement (types[].w = probabilité par rareté) et emplacement reverse (types[].rev)
rep("const pickRar=(k,opts)=>{\n    if(opts.length===1)return opts[0];\n    const w=wOpts(k,opts),",
    "const pickRar=(k,opts,sw)=>{\n    if(opts.length===1)return opts[0];\n    const w=wSlot(k,opts,sw),")
rep("  const pickRar=(k,opts,sw)=>{", """  const wSlot=(k,opts,sw)=>{if(!sw)return wOpts(k,opts);const mi=Math.min(...opts.map(r=>TIERS.indexOf(tierKC(r))));return opts.map(r=>(byRar[k+'|'+r]||[]).length?(sw[r]||0)*effM(k,r,mi):0)};
  const REVERSE=new Set(['C','U','R','H']);
  const pickRar=(k,opts,sw)=>{""")
rep("""    t.slots.forEach(opts=>{
      const pool=byRar[k+'|'+pickRar(k,opts)]||[];if(!pool.length)return;
      let c,tries=0;do{c=rnd(pool);tries++}while(used.has(c.id)&&tries<15);
      used.add(c.id);out.push(c);""", """    t.slots.forEach((opts,si)=>{
      const r=pickRar(k,opts,t.w&&t.w[si]),pool=byRar[k+'|'+r]||[];if(!pool.length)return;
      let c,tries=0;do{c=rnd(pool);tries++}while(used.has(c.id)&&tries<15);
      used.add(c.id);out.push(c);if(si===t.rev&&REVERSE.has(r))out.rev=c.id;""")
rep("const items=drawRaw(k).map(card=>({card,bonus:false}));\n      if(wantBonus){const alt=drawRaw(k)",
    "const raw=drawRaw(k),items=raw.map(card=>({card,bonus:false,...(raw.rev===card.id?{variant:'reverse'}:{})}));\n      if(wantBonus){const alt=drawRaw(k)")
rep("t.slots.forEach(opts=>{const w=wOpts(k,opts),tot=w.reduce((a,b)=>a+b,0)||1;opts.forEach((r,i)=>{exp[r]",
    "t.slots.forEach((opts,si)=>{const w=wSlot(k,opts,t.w&&t.w[si]),tot=w.reduce((a,b)=>a+b,0)||1;opts.forEach((r,i)=>{exp[r]")
rep("""      t.slots.forEach(opts=>{
        const w=wOpts(k,opts),tot=""", """      t.slots.forEach((opts,si)=>{
        const w=wSlot(k,opts,t.w&&t.w[si]),tot=""")
rep("variant:pickVariantForCard(it.card,{scale:scaleFor(i)})}))", "variant:it.variant||pickVariantForCard(it.card,{scale:scaleFor(i)})}))")
rep("const VARIANTS=[\n", "const VARIANTS=[\n  ['reverse','Reverse','#9fd8ff',1.5,2],\n")
rep("[data-variant=holo]{--vc:#7fe3ff}", "[data-variant=reverse]{--vc:#9fd8ff}[data-variant=holo]{--vc:#7fe3ff}")
rep("[data-variant=holo] .vfx{mix-blend-mode", """[data-variant=reverse] .vfx{mix-blend-mode:screen;opacity:.55;background:linear-gradient(115deg,rgba(255,120,160,.35),rgba(255,230,120,.35) 25%,rgba(120,255,190,.35) 50%,rgba(120,190,255,.4) 75%,rgba(210,140,255,.35))}
[data-variant=holo] .vfx{mix-blend-mode""")
# 2. aucune clé, base ni code de sauvegarde en commun avec booster-sim (même adresse = même stockage)
t = t.replace('booster_sim_', 'pokemon_sim_').replace('BSIM1:', 'PSIM1:').replace('BSIM0:', 'PSIM0:')
# 3. données : Pokémon seul
pk = json.load(open(os.path.join(H, 'pk.json'), encoding='utf-8'))
art = os.path.join(H, 'packs', 'pk')
data = {'ws': {}, 'kc': None, 'mlp': None, 'games': {'pk': pk}, 'packArt': {'pk': sorted(f[:-5] for f in os.listdir(art) if f.endswith('.webp'))}}
rep('/*DATA*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
t = re.sub(r'<title>.*?</title>', '<title>Booster Sim — Pokémon</title>', t, count=1)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(t)
# 4. service worker : caches à son nom, et il n'efface que les siens
s = open(os.path.join(R, 'sw.js'), encoding='utf-8').read()
s = re.sub(r"booster-sim-v\d+", 'pokemon-sim-v1', s).replace("'booster-sim-", "'pokemon-sim-")
a = 'ks.filter(k => !GARDES.includes(k))'; assert s.count(a) == 2
s = s.replace(a, "ks.filter(k => k.startsWith('pokemon-sim-') && !GARDES.includes(k))")
s, n = re.subn(r"const IMG_HOSTS = \[.*?\];", "const IMG_HOSTS = ['assets.tcgdex.net', 'tcgplayer-cdn.tcgplayer.com'];", s); assert n == 1
open(os.path.join(OUT, 'sw.js'), 'w', encoding='utf-8').write(s)
m = json.load(open(os.path.join(R, 'manifest.webmanifest'), encoding='utf-8')); m.update(name='Booster Sim Pokémon', short_name='Pokémon', id='pokemon-sim')
json.dump(m, open(os.path.join(OUT, 'manifest.webmanifest'), 'w', encoding='utf-8'), ensure_ascii=False)
for f in ('repliques.js', 'reflets.js', 'croupier-192.png', 'croupier-512.png', 'croupier-maskable-512.png', 'apple-touch-icon.png'): shutil.copy(os.path.join(R, f), OUT)
for d in ('images', 'musique'): shutil.copytree(os.path.join(R, d), os.path.join(OUT, d), dirs_exist_ok=True)
shutil.copytree(os.path.join(H, 'packs'), os.path.join(OUT, 'packs'), dirs_exist_ok=True)
print('prototype construit dans', OUT, os.path.getsize(os.path.join(OUT, 'index.html')) // 1024, 'Ko')
