NIGHT=.35
def P(w,sc=1,h=3.7,**k): return line(cam([400,332],17*sc,h+.9,h,34,yaw=k.pop('y',0)),giant(x=400,y=0,z=236),who(w,400,332,k.pop('t',0),**k))
L=[P('unni',face='smug',t=-14),P('appu',pose='point',face='shock',t=14),P('ammu',pose='wave',t=-10),P('first',.92,3,face='sad',t=8),P('head',1.45,5.2,pose='proud'),P('unni',t=150)]
