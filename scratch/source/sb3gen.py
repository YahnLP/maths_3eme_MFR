import json, zipfile, shutil, os
SRC='/tmp/sg/scratch-gui/src/lib/default-project/'
ROBOT=open('/tmp/robot.svg','rb').read(); CAT=__import__('hashlib').md5(ROBOT).hexdigest(); BACK='cd21514d0531fdffb22204e0ec5ed84a'
class B:
    def __init__(s): s.b={}; s.n=0
    def new(s,op,inputs=None,fields=None,top=False,x=0,y=0):
        s.n+=1; i='b%d'%s.n
        s.b[i]={'opcode':op,'next':None,'parent':None,'inputs':inputs or {},'fields':fields or {},'shadow':False,'topLevel':top}
        if top: s.b[i]['x']=x; s.b[i]['y']=y
        return i
    def chain(s,items,x=0,y=0):
        """items: list of (op,inputs,fields,sub) ; sub = list of items for SUBSTACK"""
        prev=None; first=None
        for k,it in enumerate(items):
            op,inp,fld=it[0],dict(it[1] or {}),it[2] or {}
            sub=it[3] if len(it)>3 else None
            i=s.new(op,inp,fld,top=(k==0),x=x,y=y)
            if sub:
                f=s.chain(sub); inp['SUBSTACK']=[2,f]; s.b[i]['inputs']=inp; s.b[f]['parent']=i; s.b[f].pop('x',None); s.b[f].pop('y',None); s.b[f]['topLevel']=False
            if prev: s.b[prev]['next']=i; s.b[i]['parent']=prev
            if k==0: first=i
            prev=i
        return first
def num(v): return [1,[4,str(v)]]
def txt(v): return [1,[10,str(v)]]
def hat(): return ('event_whenflagclicked',None,None)
def move(n): return ('motion_movesteps',{'STEPS':num(n)},None)
def tr(n): return ('motion_turnright',{'DEGREES':num(n)},None)
def tl(n): return ('motion_turnleft',{'DEGREES':num(n)},None)
def goto(x,y): return ('motion_gotoxy',{'X':num(x),'Y':num(y)},None)
def point(d): return ('motion_pointindirection',{'DIRECTION':[1,[8,str(d)]]},None)
def say(t,secs=None):
    return ('looks_sayforsecs',{'MESSAGE':txt(t),'SECS':num(secs)},None) if secs else ('looks_say',{'MESSAGE':txt(t)},None)
def rep(n,sub): return ('control_repeat',{'TIMES':num(n)},None,sub)
def pend(): return ('pen_penDown',None,None)
def pclear(): return ('pen_clear',None,None)
def key(k): return ('event_whenkeypressed',None,{'KEY_OPTION':[k,None]})
VID='v1'
def setv(v): return ('data_setvariableto',{'VALUE':txt(v)},{'VARIABLE':['score',VID]})
def chg(v): return ('data_changevariableby',{'VALUE':num(v)},{'VARIABLE':['score',VID]})
def wait(n): return ('control_wait',{'DURATION':num(n)},None)
def cond(sub): return ('control_if','COND',None,sub)
def project(name,scripts,pen=False,var=False,sol=False):
    b=B()
    for sc in scripts:
        items,x,y=sc
        if items and items[0][0]=='control_if': pass
        b.chain(items,x,y)
    return b
def build(fn,scripts,pen=False,var=False,extra=None):
    b=B()
    for items,x,y in scripts:
        # handle 'if score > 10' manually
        proc=[]
        for it in items: proc.append(it)
        # build chain with special cond handling
        prev=None
        def mk(items,top,x,y):
            prev=None; first=None
            for k,it in enumerate(items):
                op,inp,fld=it[0],dict(it[1] or {}) if it[1]!='COND' else {},it[2] or {}
                sub=it[3] if len(it)>3 else None
                i=b.new(op,inp,fld,top=(top and k==0),x=x,y=y)
                if op=='control_if':
                    g=b.new('operator_gt',{'OPERAND1':[3,[12,'score',VID],[10,'']],'OPERAND2':[1,[10,'10']]})
                    b.b[g]['parent']=i; b.b[i]['inputs']['CONDITION']=[2,g]
                if sub:
                    f=mk(sub,False,0,0); b.b[i]['inputs']['SUBSTACK']=[2,f]; b.b[f]['parent']=i
                if prev: b.b[prev]['next']=i; b.b[i]['parent']=prev
                if k==0: first=i
                prev=i
            return first
        mk(items,True,x,y)
    stage={'isStage':True,'name':'Stage','variables':{},'lists':{},'broadcasts':{},'blocks':{},'comments':{},'currentCostume':0,'costumes':[{'assetId':BACK,'name':'fond','md5ext':BACK+'.svg','dataFormat':'svg','rotationCenterX':1,'rotationCenterY':1}],'sounds':[],'volume':100,'layerOrder':0,'tempo':60,'videoTransparency':50,'videoState':'on','textToSpeechLanguage':None}
    sprite={'isStage':False,'name':'Robot','variables':({VID:['score',0]} if var else {}),'lists':{},'broadcasts':{},'blocks':b.b,'comments':{},'currentCostume':0,'costumes':[{'assetId':CAT,'name':'robot','bitmapResolution':1,'md5ext':CAT+'.svg','dataFormat':'svg','rotationCenterX':32,'rotationCenterY':38}],'sounds':[],'volume':100,'layerOrder':1,'visible':True,'x':(extra or {}).get('x',0),'y':(extra or {}).get('y',0),'size':100 if not (extra or {}).get('size') else extra['size'],'direction':(extra or {}).get('dir',90),'draggable':False,'rotationStyle':'all around'}
    pj={'targets':[stage,sprite],'monitors':[],'extensions':['pen'] if pen else [],'meta':{'semver':'3.0.0','vm':'0.2.0','agent':''}}
    z=zipfile.ZipFile('/tmp/sb3/%s.sb3'%fn,'w',zipfile.ZIP_DEFLATED)
    z.writestr('project.json',json.dumps(pj))
    z.writestr(CAT+'.svg',ROBOT); z.write(SRC+BACK+'.svg',BACK+'.svg')
    z.close()
SQ=lambda c: [pclear(),pend()]
build('ex0',[],extra={'size':100})
build('ex1',[([hat(),move(10)],40,40)])
build('ex2',[([hat(),pclear(),pend(),move(50),tr(90)],40,40)],pen=True,extra={'x':-60,'y':-60})
build('ex3',[([hat(),pclear(),pend(),rep(4,[move(60),tr(90)])],40,40)],pen=True,extra={'x':-30,'y':-40,'size':40})
build('ex4',[([hat(),setv(0)],40,40),([key('space'),chg(5)],40,200)],var=True)
build('ex5',[([hat(),pclear(),pend(),rep(36,[move(10),tr(10)])],40,40)],pen=True,extra={'x':-40,'y':-80,'size':40})
build('ex6',[([hat(),pclear(),pend(),rep(4,[move(60),tl(90)])],40,40)],pen=True,extra={'x':-30,'y':-70,'size':40})
# solutions (non diffusées) pour vérification
build('sol1',[([hat(),move(10),move(90),say('Bonjour',2)],40,40)])
build('sol2',[([hat(),pclear(),pend(),rep(4,[move(50),tr(90)])],40,40)],pen=True,extra={'x':-60,'y':-60})
build('sol3',[([hat(),pclear(),pend(),rep(3,[move(60),tr(120)])],40,40)],pen=True,extra={'x':-30,'y':-40,'size':40})
build('sol4',[([hat(),setv(0)],40,40),([key('space'),chg(5),cond([say('Gagné !')])],40,200)],var=True)
build('sol6',[([hat(),pclear(),pend(),rep(4,[move(60),tl(90)]),tl(90),move(60),tr(90),tl(60),rep(3,[move(60),tr(120)])],40,40)],pen=True,extra={'x':-30,'y':-70,'size':40})
print(os.listdir('/tmp/sb3'))
