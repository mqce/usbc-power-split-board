"""Parametric layout for usbc-power-split (global mm, board origin (100,100)).
usage: python3 layout.py  -> writes /workspace/ops_layout.json (Copper calls) and /workspace/zones.json
"""
import json
DY=-1.5          # shift everything up (board shrunk to 24.5 mm high)
W,H=41.5,24.5
def y(v): return round(v+DY,3)
def P(x,yy): return [x,y(yy)]
parts={ # ref: (x,y,rot)
 'J1':(103.65,113.0,270),'F1':(114.4,113.0,0),'R1':(110.0,111.75,0),'R2':(110.0,114.3,0),
 'D1':(119.2,109.5,90),'C1':(125.4,107.05,90),'J2':(136.7,110.5,90),'R3':(116.1,108.4,90),'D3':(116.1,105.8,270),
 'D2':(117.6,119.8,90),'C3':(120.6,120.85,90),'C2':(127.0,121.8,0),'J3':(135.4,121.6,0)}
ops=[{"op":"unlock","all":True}]
for r,(x,yy,rot) in parts.items(): ops.append({"op":"move","ref":r,"x":x,"y":y(yy),"rot":rot,"force":True})
def trk(pts,w,net,layer="F.Cu"): return {"op":"add_track","points":[P(*p) for p in pts],"width":w,"layer":layer,"net":net}
def via(x,yy,net,size=0.8,drill=0.4): return {"op":"add_via","at":P(x,yy),"net":net,"size":size,"drill":drill}
t=[trk([(107.695,111.75),(109.49,111.75)],0.25,"CC1"),
   trk([(107.695,114.75),(108.85,114.75),(109.49,114.3)],0.25,"CC2"),
   trk([(110.51,111.75),(110.9,111.75),(110.9,114.3),(110.51,114.3)],0.3,"GND"),
   trk([(116.1,107.89),(116.1,106.587)],0.25,"LED_A"),
   trk([(117.6,121.8),(120.6,121.8),(124.2,121.8)],1.0,"5V_ESP"),
   trk([(122.4,121.8),(122.4,117.2),(135.4,117.2),(135.4,121.6)],1.0,"5V_ESP")]
v=[via(110.9,113.0,"GND",0.6,0.3),via(109.3,108.9,"GND"),via(109.3,117.1,"GND"),via(121.2,106.8,"GND"),
   via(123.2,104.35,"GND"),via(127.6,104.35,"GND"),via(114.4,105.0,"GND"),via(132.1,121.8,"GND"),
   via(129.8,123.9,"GND"),via(120.6,118.0,"GND")]
v+=[via(x,113.8,"5V_SERVO") for x in (118.5,121.5,124.5,127.5,130.5,133.5)]
def text(s,x,yy,layer="B.SilkS",size=0.9): return {"op":"add_text","text":s,"at":P(x,yy),"layer":layer,"size":size,"rot":0}
tx=[text("J1 USB-C 5V IN",116.0,122.5,"B.SilkS"),
    text("+5V",132.6,113.0),text("GND",132.6,108.0),text("J2 SERVO",132.0,110.5),
    text("+5V",135.4,124.1),text("GND",137.9,124.1)]
call=[["pcb_setup",{"width":W,"height":H}],
 ["pcb_edit",{"render":False,"ops":[{"op":"delete","all_tracks":True},{"op":"delete","zone_nets":["GND"]}]+ops+t+v}],
 ["pcb_pour",{"net":"GND","pad_connection":"solid","clearance":0.3,"render":False}]]
json.dump(call,open('/workspace/ops_layout.json','w'))
X=138.0
Z=[{"net":"VBUS_RAW","layer":"F.Cu","name":"Z_VBUS","r":[P(107.7,109.55) if False else P(*p) for p in [(107.7,110.25),(108.7,110.25),(108.7,109.55),(112.85,109.55),(112.85,116.45),(108.7,116.45),(108.7,115.75),(107.7,115.75),(107.7,115.15),(111.7,115.15),(111.7,110.85),(107.7,110.85)]]},
 {"net":"5V_SERVO","layer":"F.Cu","name":"Z_SERVO","r":[P(*p) for p in [(115.7,108.7),(116.5,108.7),(116.5,110.5),(X,110.5),(X,115.5),(118.5,115.5),(118.5,117.6),(116.7,117.6),(116.7,115.5),(115.98,115.5),(115.98,110.6),(115.7,110.6)]]},
 {"net":"5V_SERVO","layer":"B.Cu","name":"Z_SERVO_B","r":[116.2,y(110.8),X,y(115.2)]}]
json.dump(Z,open('/workspace/zones.json','w'))
