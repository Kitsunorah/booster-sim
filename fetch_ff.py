"""Télécharge toutes les cartes FFTCG de la base officielle Square Enix et les écrit, dédoublonnées par code.
Usage : python3 fetch_ff.py SORTIE.json   (puis python3 gen_ff.py SORTIE.json)"""
import json,sys,time,urllib.request
U='https://fftcg.square-enix-games.com/na/get-cards';C={};s=0
while True:
    b=json.dumps({"language":"en","text":"","type":[],"element":[],"cost":[],"rarity":[],"power":[],"category":[],"multicard":False,"ex_burst":False,"search_start":s,"count":1000,"sort":[{"sort":"Serial","order":"asc"}]}).encode()
    d=json.loads(urllib.request.urlopen(urllib.request.Request(U,data=b,headers={'Content-Type':'application/json','User-Agent':'Mozilla/5.0'}),timeout=120).read())
    for c in d.get('cards',[]):C[c['code']]=c
    s+=1000;time.sleep(1)
    if s>=d.get('count',0) or not d.get('cards'):break
json.dump(list(C.values()),open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False);print(len(C),'cartes')
