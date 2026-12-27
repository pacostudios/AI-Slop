def car(**k): return {"at":0,"dur":.01,"car":k}
NIGHT=1
L=[line(cam([700,318],29,3.4,7.6,54,yaw=18),car(x=700,z=318,cover=0,lamps=1,smoke=1,ride=1,roll=5,turn=-4,write=0),who('santa',700,318,0,pose='sit',face='laugh'),who('deer',700,318,0,pose='sit',face='smug'))]
