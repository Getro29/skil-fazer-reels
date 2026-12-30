import cv2,numpy as np,json
r=cv2.imread('reta.png').astype(np.float32);H,W=r.shape[:2];C=np.load('C.npy');k=1.288
Y,X=np.mgrid[:H,:W].astype(np.float32)
# dedo na borda direita: usa a borda esquerda espelhada
fl=r[:,::-1];m=np.clip((X-1206)/14,0,1)*np.clip((Y-700)/40,0,1)*np.clip((1690-Y)/40,0,1)
m=m[...,None];aj=r[300:600,1215:1245].mean((0,1))/fl[300:600,1215:1245].mean((0,1))
r=r*(1-m)+np.clip(fl*aj,0,255)*m
r=np.clip(r+.45*(r-cv2.GaussianBlur(r,(0,0),2.2)),0,255)
def cantos(R):
    q=np.maximum(np.abs(X-W/2)-(W/2-R-5),0)**2+np.maximum(np.abs(Y-H/2)-(H/2-R-5),0)**2
    return np.clip(R-np.sqrt(q)+.5,0,1)
ac=cantos(58)
def salva(n,im,a): cv2.imwrite(n,np.dstack([np.clip(im,0,255),a*255]).astype(np.uint8))
salva('t_carta.png',r,ac)
u8=r.astype(np.uint8)
# gastly
E=np.zeros((H,W),np.uint8);cv2.ellipse(E,(630,566),(193,186),-8,0,360,255,-1)
cv2.ellipse(E,(491,508),(54,69),-8,0,360,255,-1)
g=cv2.GaussianBlur(E.astype(np.float32)/255,(0,0),1.6);bx=(410,346,850,786)
x0,y0,x1,y1=bx;cv2.imwrite('t_gastly.png',np.dstack([r,g*255])[y0:y1,x0:x1].astype(np.uint8))
# cenario sem o gastly: fumaca
gr=cv2.dilate(E,np.ones((25,25)));q=cv2.resize(u8,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);qm=cv2.resize(gr,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_NEAREST)
inp=cv2.resize(cv2.GaussianBlur(cv2.inpaint(q,qm,9,cv2.INPAINT_TELEA),(0,0),5),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
s=cv2.GaussianBlur(gr.astype(np.float32)/255,(0,0),9)[...,None];cen=r*(1-s)+inp*s;cen[196:214,296:356]=cen[196:214,360:420]
ax0,ay0,ax1,ay1=124,200,1136,928
cv2.imwrite('t_cena.png',np.clip(cen[ay0:ay1,ax0:ax1],0,255).astype(np.uint8))
# textos: o que e bem mais escuro (ou vermelho) que o fundo vizinho, fora do quadro
L=cv2.cvtColor(u8,cv2.COLOR_BGR2GRAY).astype(np.float32)
bgL=cv2.GaussianBlur(cv2.morphologyEx(L,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(45,45))),(0,0),8)
a=np.clip((bgL-L-38)/42,0,1)
hsv=cv2.cvtColor(u8,cv2.COLOR_BGR2HSV);red=((hsv[...,0]<9)|(hsv[...,0]>172))&(hsv[...,1]>95)
a=np.maximum(a,cv2.GaussianBlur((red&(X>840)&(X<1045)&(Y>125)&(Y<200)).astype(np.float32),(0,0),1))
for (cx,cy,rr) in[(1096,147,41),(165,1087,34),(121,1307,35),(206,1307,35),(618,1508,33)]: a=np.maximum(a,np.clip(rr-np.hypot(X-cx,Y-cy)+.5,0,1))
z=np.zeros((H,W),bool);z[85:200,75:1190]=1;z[940:995,1105:1160]=1;z[1030:1685,75:1195]=1;z[190:215,300:350]=1
a[~z]=0
faixa=np.zeros((H,W),np.float32);faixa[942:993,177:1081]=1;a=np.maximum(a,faixa)
salva('t_texto.png',r,a)
# base sem texto e sem quadro
mk=((cv2.dilate((a>.04).astype(np.uint8),np.ones((9,9))))>0).astype(np.uint8)*255;mk[ay0-6:ay1+22,ax0-6:ax1+45]=255;mk[1672:1690,60:1200]=0;u8=u8.copy();u8[1672:1690,60:1200]=u8[1040:1058,60:1200].mean((0,1)).astype(np.uint8)
q=cv2.resize(u8,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);qm=(cv2.resize(mk,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_AREA)>20).astype(np.uint8)*255
inp=cv2.resize(cv2.GaussianBlur(cv2.inpaint(q,qm,6,cv2.INPAINT_TELEA),(0,0),3),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
s=cv2.GaussianBlur(mk.astype(np.float32)/255,(0,0),3)[...,None];rb=r.copy();rb[1672:1688,60:1200]=u8[1672:1688,60:1200];salva('t_base.png',rb*(1-s)+inp*s,ac)
# foto e foto sem a carta
f=cv2.imread('foto.jpg');cv2.imwrite('foto1.jpg',cv2.resize(f,(1080,1920),interpolation=cv2.INTER_AREA),[1,95])
e=1080/1449;p=C*e;c=p.mean(0);hm=np.zeros((1920,1080),np.uint8);cv2.fillPoly(hm,[(c+(p-c)*1.07).astype(int)],255)
sm=cv2.resize(cv2.imread('foto1.jpg'),(270,480));i=cv2.inpaint(sm,cv2.resize(hm,(270,480)),5,cv2.INPAINT_TELEA);i=cv2.resize(cv2.GaussianBlur(i,(0,0),5),(1080,1920),interpolation=cv2.INTER_CUBIC)
s=cv2.GaussianBlur(hm.astype(np.float32)/255,(0,0),5)[...,None];cv2.imwrite('foto0.jpg',cv2.imread('foto1.jpg')*(1-s)+i*s,[1,93])
# pose da carta
O=np.float32([[-31.5,44,0],[31.5,44,0],[31.5,-44,0],[-31.5,-44,0]]);O2=O*[1,-1,-1];best=None
for F in range(1100,5000,50):
    K=np.float32([[F,0,540],[0,F,960],[0,0,1]]);ok,rv,tv=cv2.solvePnP(O2.astype(np.float32),p.astype(np.float32),K,None,flags=cv2.SOLVEPNP_ITERATIVE)
    er=np.abs(cv2.projectPoints(O2.astype(np.float32),rv,tv,K,None)[0][:,0]-p).max()
    if best is None or er<best[0]: best=(er,F,rv,tv)
er,F,rv,tv=best;R=cv2.Rodrigues(rv)[0];D=np.diag([1,-1,-1]);R3=D@R@D;t3=(D@tv).ravel()
json.dump(dict(f=F,R=R3.tolist(),t=t3.tolist()),open('pose.json','w'));print('erro px',er,'f',F,'t',t3)
def chk(n):
    t=cv2.imread(n,-1);
    if t.shape[2]==4: al=t[...,3:]/255;t=(t[...,:3]*al+np.array([60,200,60])*(1-al)).astype(np.uint8)
    return cv2.resize(t,(420,int(420*t.shape[0]/t.shape[1])))
ims=[chk(n) for n in('t_carta.png','t_base.png','t_texto.png','t_cena.png','t_gastly.png','foto0.jpg')];h=max(i.shape[0] for i in ims)
cv2.imwrite('chk.jpg',np.hstack([np.pad(i,((0,h-i.shape[0]),(0,8),(0,0))) for i in ims]))
