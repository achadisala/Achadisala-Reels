"""Build a reel spec (4 scenes: hook, problem, punch, CTA) from a topic JSON. Usage: make_spec.py topic.json spec.json"""
import json,sys
t=json.load(open(sys.argv[1],encoding='utf-8'))
L=lambda **k:k
spec={"title":t["title"],"scenes":[
 {"bg":"red","dur":4,"elements":[L(type="logo",w=460,alpha=0.55,y=330,at=0),
   L(text=t["hook"][0],size=84,color="white",y=900,at=0.2),L(text=t["hook"][1],size=96,color="gold",y=1080,at=1.4,anim="pop")]},
 {"bg":"cream","dur":4.5,"elements":[L(text=t["problem"][0],size=70,color="dark",y=700,at=0.1),L(text=t["problem"][1],size=76,color="red",y=830,at=0.8),
   L(text=t["problem"][2],size=70,color="dark",y=1150,at=2.0),L(text=t["problem"][3],size=104,color="red",y=1320,at=2.9,anim="pop")]},
 {"bg":"red","dur":4.5,"elements":[L(type="logo",w=460,alpha=0.55,y=330,at=0),L(text=t["punch"][0],size=100,color="white",y=800,at=0.1),
   L(text=t["punch"][1],size=130,color="gold",y=1000,at=1.0,anim="pop"),L(text=t["punch"][2],size=120,color="white",y=1180,at=1.8,anim="pop"),
   L(text=t["punch"][3],size=54,color="white",y=1420,at=2.8)]},
 {"bg":"cream","dur":10,"fade":False,"elements":[L(text=t["cta_title"],size=104,color="red",y=220,at=0.1,anim="pop"),
   L(text=t["cta_sub"],size=62,color="dark",y=350,at=0.6)]+
   [L(text=c,size=58,color="red",pill="outline",shadow=False,y=520+145*i,at=1.1+0.3*i) for i,c in enumerate(t["chips"][:3])]+
   [L(type="box",title="അച്ചടിശാല",sub="പാരിപ്പള്ളി",w=990,h=430,y=1150,at=2.4,anim="pop"),
    L(text="Follow ചെയ്താൽ 5% OFF",size=80,color="red",y=1500,at=3.4,anim="pop"),
    L(text="94464 45151",size=76,color="dark",pill="gold",shadow=False,y=1720,at=4.2,anim="pop")]}]}
json.dump(spec,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
