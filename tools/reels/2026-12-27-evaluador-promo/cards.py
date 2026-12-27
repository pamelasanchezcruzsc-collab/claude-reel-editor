import json,re,sys
FIX={"Cloud":"Claude","Cloud.":"Claude.","borredor":"borrador","Axie":"ads","Aso":"ads","Axie,":"ads,"}
S=lambda f:f"stickers/{f}.png"
def end(D):  # brand close: evaluator badge on top + CTA
    return [{"type":"sticker","start":D-3.2,"end":D,"src":S("recurso"),"x":540,"y":400,"size":720,"rotate":-2,"sfx":{"name":"tada","db":-13}},
            {"type":"cta","start":D-3.0,"end":D,"text":"escribe COMUNIDAD","quiet":True}]
def build(p):
    e=json.load(open(f"{p}/edit.json")); D=json.load(open(f"{p}/master_transcript.json"))[-1]["end"]
    D=min(D+0.3, float(__import__('subprocess').run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{p}/master.mp4'],capture_output=True,text=True).stdout)-0.05)
    acc={"p1":["contestaba","100","agota","genérico","producto","tiempo","compensa"],
         "p2":["enlace","oportunidad","formato","portfolio","borrador","perfil","email"],
         "p3":["anuncios","presupuesto","tiempo","seguro","activos","cerrada","cero"],
         "p4":["sentido","tiempo","totalmente","días","peque"]}[p]
    seen=set();prev=""
    for c in e["captions"]:
        for x in c["words"]:
            t=x["text"]
            if t in FIX: x["text"]=FIX[t]
            if p=="p3" and t=="o" and prev=="nivel": x["text"]="le"
            if p=="p1" and t=="en" and prev=="que" and 38<x["t"]<39.2: x["text"]="es"
            if p=="p4" and t=="él" and 27<x["t"]<28.5: x["text"]="le"
            k=re.sub(r"[^\wáéíóúñ]","",x["text"].lower()); x["accent"]= k in acc and k not in seen
            if x["accent"]: seen.add(k)
            prev=t
    C={
     "p1":[{"type":"title","start":0,"end":3.4,"text":"contactas marcas / y nadie responde","y":120},
           {"type":"tag","start":7.0,"end":14.2,"text":"«contacta 100 marcas a la semana»","y":260,"color":"#8F6656"},
           {"type":"card","start":18.5,"end":32.4,"title":"el círculo que agota","rows":["horas mirando perfiles","el mismo email a todas","nadie responde (o pagan en producto)"],"row_times":[19.3,22.9,29.4],"y":1040,"quiet":True},
           {"type":"sticker","start":29.4,"end":32.4,"src":S("ghost"),"x":200,"y":330,"size":220,"rotate":-10},
           {"type":"highlight","start":38.0,"end":45.6,"text":"mi tiempo vale","small":"y mis materiales también","y":1080}],
     "p2":[{"type":"title","start":0,"end":3.4,"text":"le pasas el enlace / de una marca","y":120},
           {"type":"notes","start":3.6,"end":29.1,"text":"Evaluador de Perfiles UGC\n1. oportunidad: alta, media o baja\n2. el formato UGC que ofreces\n3. la pieza de tu portfolio que encaja\n4. borrador de email listo","date":"tu próxima marca","y":1000,"write":17.0,"quiet":True},
           {"type":"chat","start":29.2,"end":37.3,"style":"imessage","y":1020,"quiet":True,"messages":[{"from":"me","text":"evalúa esta marca 👇","t":29.5},{"from":"them","text":"revisado: vende skincare · pocas caras · sin creadoras","t":32.6},{"from":"them","text":"Oportunidad ALTA · demo de producto","t":35.6}]},
           {"type":"highlight","start":37.4,"end":43.9,"text":"email encontrado","small":"aunque esté escondido","y":1080},
           {"type":"tag","start":44.1,"end":D-3.2,"text":"tú revisas y decides","y":260}],
     "p3":[{"type":"title","start":0,"end":2.6,"text":"¿a qué marcas / escribir?","y":120},
           {"type":"tag","start":2.7,"end":9.2,"text":"biblioteca de anuncios de Meta","y":260},
           {"type":"sticker","start":2.7,"end":9.2,"src":S("lupa"),"x":200,"y":560,"size":230,"rotate":-8},
           {"type":"highlight","start":22.4,"end":29.0,"text":"perdiendo tiempo","small":"si no invierten en ads","y":1080},
           {"type":"tag","start":29.2,"end":31.8,"text":"ve a lo seguro ✓","y":260},
           {"type":"card","start":31.9,"end":36.7,"title":"la marca ideal","rows":["anuncios activos","poco UGC"],"row_times":[33.7,35.1],"y":1040,"quiet":True},
           {"type":"highlight","start":36.8,"end":D-3.3,"text":"plaza cerrada","small":"marcas que ya tienen sus creadoras","small2":"mejor, las que empiezan de cero","y":1060}],
     "p4":[{"type":"highlight","start":0.2,"end":4.4,"text":"las que tienen sentido","small":"no necesitas escribir a más marcas","y":1060},
           {"type":"handwrite","start":6.7,"end":11.2,"text":"biblioteca de Meta = horas","y":1060,"write":1.5,"quiet":True},
           {"type":"planner","start":11.4,"end":20.6,"title":"antes, a mano","tag":"cada marca","items":["buscar sus anuncios","contar los activos","filtrar por activos"],"checks":[12.5,14.1,15.8],"y":1000,"quiet":True},
           {"type":"tag","start":21.2,"end":26.5,"text":"mientras, tú editas o grabas","y":260},
           {"type":"notes","start":26.7,"end":D-3.3,"text":"lo que me han dicho 💬\n«me ayuda todos los días a contactar con marcas»\n«se lo dejo a Claude y me centro en editar o en estar con la peque»","date":"quienes ya lo usan","y":1000,"write":2.5,"quiet":True}]}[p]
    e["cards"]=C+end(D)
    json.dump(e,open(f"{p}/edit.json","w"),ensure_ascii=False,indent=1)
    print(p,round(D,2),len(e["punch"]),sorted(seen))
for p in sys.argv[1:] or ["p1","p2","p3","p4"]: build(p)
