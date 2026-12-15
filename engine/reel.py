"""Achadisala kinetic-text reel renderer. Usage: python3 reel.py spec.json out.mp4"""
import json, sys, math, subprocess, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
FONT='/usr/share/fonts/opentype/malayalam/Manjari-Bold.otf'
LOGO=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','logo.png')
RED=(170,38,30); RED2=(205,70,55); CREAM=(245,236,224); GOLD=(244,196,64); DARK=(40,30,28); WHITE=(255,250,240)
C={'red':RED,'cream':CREAM,'gold':GOLD,'dark':DARK,'white':WHITE}
_fc={}
def font(s):
    if s not in _fc: _fc[s]=ImageFont.truetype(FONT,s,layout_engine=ImageFont.Layout.RAQM)
    return _fc[s]
def bg(kind):
    if kind=='shop': return cartoon.shop_bg(W,H)
    if kind=='room': return cartoon.room_bg(W,H)
    if kind=='campus': return cartoon.campus_bg(W,H)
    if kind=='pop': return cartoon.pop_bg(W,H)
    if kind=='dubai': return cartoon.dubai_bg(W,H)
    if kind=='home': return cartoon.home_bg(W,H)
    if kind=='build_dull': return cartoon.building_bg(W,H)
    if kind=='build_done': return cartoon.building_bg(W,H,True)
    if kind=='street_dark': return cartoon.street_bg(W,H)
    if kind=='street_glow': return cartoon.street_bg(W,H,True)
    if kind=='inside_dim': return cartoon.inside_bg(W,H)
    if kind=='inside_lit': return cartoon.inside_bg(W,H,True)
    if kind=='play_dull': return cartoon.playground_bg(W,H)
    if kind=='play_lit': return cartoon.playground_bg(W,H,True)
    if kind=='studio_dull': return cartoon.studio_bg(W,H)
    if kind=='studio_lit': return cartoon.studio_bg(W,H,True)
    if kind=='pop_blue': return cartoon.pop_bg(W,H,(30,100,230),(110,220,255))
    if kind=='pop_violet': return cartoon.pop_bg(W,H,(120,50,200),(255,90,160))
    if kind=='pop_teal': return cartoon.pop_bg(W,H,(20,150,170),(110,60,200))
    if kind=='pop_green': return cartoon.pop_bg(W,H,(250,170,30),(30,160,120))
    if kind=='night_shop': return cartoon.night_shop_bg(W,H)
    if kind=='glow_shop': return cartoon.night_shop_bg(W,H,lit=True)
    y,x=np.mgrid[0:H,0:W]; d=np.sqrt(((x-W/2)/W)**2+((y-H*0.42)/H)**2)
    if kind=='red': a,b=np.array(RED2),np.array((120,22,18))
    else: a,b=np.array((250,244,234)),np.array((232,220,204))
    t=np.clip(d*1.6,0,1)[...,None]; img=(a*(1-t)+b*t)
    img+=np.random.default_rng(1).normal(0,2.5,img.shape)
    return Image.fromarray(np.clip(img,0,255).astype('uint8'))
import cartoon
logo=Image.open(LOGO).convert('RGBA')
def ease(t): t=max(0,min(1,t)); return 1-(1-t)**3
def text_layer(txt,size,color,shadow=True,pill=None,box=None):
    maxw=880 if (pill or box) else 1010
    while True:
        f=font(size); bb=f.getbbox(txt); tw,th=bb[2]-bb[0],bb[3]-bb[1]
        if tw<=maxw or size<30: break
        size-=4
    px,py=(55,26) if (pill or box) else (20,20)
    w,h=tw+px*2+20,th+py*2+30
    L=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(L)
    if pill:
        fill,out=pill; d.rounded_rectangle([8,8,w-8,h-8],radius=h//2,fill=fill,outline=out,width=5)
    ox,oy=(w-tw)//2-bb[0],(h-th)//2-bb[1]
    if shadow:
        S=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(S).text((ox+5,oy+7),txt,font=f,fill=(0,0,0,110))
        L=Image.alpha_composite(L,S.filter(ImageFilter.GaussianBlur(4))); d=ImageDraw.Draw(L)
    d.text((ox,oy),txt,font=f,fill=color)
    return L
CLIPS=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','clips')
def clip_frames(name,cw=960,ch=800):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',os.path.join(CLIPS,name+'.mp4'),'-vf',f'scale={cw}:{ch}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    n=len(raw)//(cw*ch*3); fr=[]
    m=Image.new('L',(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle([0,0,cw-1,ch-1],radius=44,fill=255)
    for i in range(n):
        im=Image.frombytes('RGB',(cw,ch),raw[i*cw*ch*3:(i+1)*cw*ch*3]).convert('RGBA'); im.putalpha(m)
        L=Image.new('RGBA',(cw+40,ch+40),(0,0,0,0)); d=ImageDraw.Draw(L)
        d.rounded_rectangle([4,10,cw+36,ch+38],radius=54,fill=(0,0,0,70))
        d.rounded_rectangle([8,8,cw+31,ch+31],radius=52,fill=GOLD+(255,))
        L.alpha_composite(im,(20,20)); fr.append(L)
    return fr
def element(e):
    k=e.get('type','text')
    if k=='clip': return clip_frames(e['clip'])
    if k=='char': return lambda t,e=e: cartoon.draw(e['who'],e.get('expr','happy'),e.get('pose','down'),t,(e.get('talk_from',0)<=t<=e.get('talk_to',0)),tuple(e.get('props',())))
    if k=='counter': return cartoon.counter(W)
    if k=='marquee': return lambda t,e=e: cartoon.marquee(e['text'],max(0,t),e.get('w',900),e.get('h',190),e.get('speed',260))
    if k=='bubble':
        lines=[text_layer(x,e.get('size',66),DARK,shadow=False) for x in e['lines']]
        bw=max(l.width for l in lines)+40; bh=sum(l.height for l in lines)+40
        L=Image.new('RGBA',(bw,bh+50),(0,0,0,0)); d=ImageDraw.Draw(L)
        tx=int(bw*e.get('tail',0.3)); d.polygon([(tx-30,bh-6),(tx+30,bh-6),(tx-10,bh+46)],fill=WHITE,outline=DARK)
        d.rounded_rectangle([3,3,bw-3,bh-3],radius=40,fill=WHITE,outline=DARK,width=5); d.polygon([(tx-27,bh-9),(tx+27,bh-9),(tx-9,bh+40)],fill=WHITE)
        y=20
        for l in lines: L.alpha_composite(l,((bw-l.width)//2,y)); y+=l.height
        return L
    if k=='photo':  # a real product photo (e.g. a framed print), gold border + soft shadow
        w=e.get('w',820); im=Image.open(e['src']).convert('RGBA'); h=int(im.height*w/im.width)
        if e.get('maxh') and h>e['maxh']: h=e['maxh']; w=int(im.width*h/im.height)
        im=im.resize((w,h),Image.LANCZOS)
        L=Image.new('RGBA',(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(L)
        d.rounded_rectangle([6,14,w+36,h+38],radius=26,fill=(0,0,0,80))
        d.rounded_rectangle([4,4,w+33,h+33],radius=24,fill=GOLD+(255,))
        m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],radius=16,fill=255); im.putalpha(m)
        L.alpha_composite(im,(18,18)); return L
    if k=='logo':
        w=e.get('w',520); im=logo.resize((w,int(logo.height*w/logo.width)),Image.LANCZOS)
        if e.get('alpha',1)<1: a=im.split()[3].point(lambda v:int(v*e['alpha'])); im.putalpha(a)
        return im
    if k=='box':
        bw,bh=e.get('w',990),e.get('h',460); L=Image.new('RGBA',(bw,bh),(0,0,0,0)); d=ImageDraw.Draw(L)
        d.rounded_rectangle([0,0,bw-1,bh-1],radius=30,fill=RED); d.rounded_rectangle([22,22,bw-23,bh-23],radius=20,outline=GOLD,width=3)
        t1=text_layer(e['title'],e.get('size',150),GOLD); L.alpha_composite(t1,((bw-t1.width)//2,int(bh*0.12)))
        t2=text_layer(e['sub'],80,WHITE); L.alpha_composite(t2,((bw-t2.width)//2,int(bh*0.55)))
        return L
    col=C.get(e.get('color','dark'),DARK)
    pill=None
    if e.get('pill')=='outline': pill=(WHITE+(255,),RED+(255,))
    if e.get('pill')=='gold': pill=(GOLD+(255,),None)
    if e.get('pill')=='band': pill=((20,14,12,175),None)
    return text_layer(e['text'],e.get('size',80),col,shadow=e.get('shadow',True),pill=pill)
def render(spec,out):
    tmp=out+'.frames.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',tmp],stdin=subprocess.PIPE)
    total=0
    for sc in spec['scenes']:
        kb=None
        if sc.get('img'):  # 3D still with a slow Ken Burns zoom (z0 -> z1), cover-cropped to 9:16
            src=Image.open(sc['img']).convert('RGB'); s0=max(W/src.width,H/src.height)*1.0
            src=src.resize((int(src.width*s0*1.15)+2,int(src.height*s0*1.15)+2),Image.LANCZOS); kb=(src,sc.get('z0',1.0),sc.get('z1',1.08))
        base=None if kb else bg(sc.get('bg','cream')).convert('RGBA'); els=[(e,element(e)) for e in sc['elements']]
        n=int(sc['dur']*FPS)
        for i in range(n):
            t=i/FPS
            if kb:
                src,z0,z1=kb; z=z0+(z1-z0)*i/max(1,n-1); cw,ch=int(W*1.15/z),int(H*1.15/z)
                cw,ch=min(cw,src.width),min(ch,src.height); x0,y0=(src.width-cw)//2,int((src.height-ch)*sc.get('fy',0.5))
                fr=src.crop((x0,y0,x0+cw,y0+ch)).resize((W,H),Image.BILINEAR).convert('RGBA')
            else: fr=base.copy()
            for e,im in els:
                st=e.get('at',0)
                if isinstance(im,list): im=im[min(len(im)-1,max(0,int((t-st)*FPS)))]
                elif callable(im): im=im(t-st)
                if t<st: continue
                if e.get('until') is not None and t>e['until']: continue
                p_=ease((t-st)/0.45); anim=e.get('anim','up')
                x=(W-im.width)//2 if 'x' not in e else e['x']; y=e['y']-im.height//2
                a=p_; im2=im
                if 'slide' in e: x+=int((1-p_)*e['slide'])
                if anim=='none': a=1
                if anim=='up': y+=int((1-p_)*60)
                elif anim=='pop':
                    s=0.6+0.4*p_+0.08*math.sin(p_*math.pi); im2=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))))
                    x=(W-im2.width)//2; y=e['y']-im2.height//2
                elif anim=='pulse':
                    s=1+0.04*math.sin((t-st)*6); im2=im.resize((int(im.width*s),int(im.height*s))); x=(W-im2.width)//2; y=e['y']-im2.height//2
                if a<1:
                    im2=im2.copy(); al=im2.split()[3].point(lambda v,a=a:int(v*a)); im2.putalpha(al)
                fr.alpha_composite(im2,(int(x),int(y)))
            # scene fade in/out
            fa=min(1,i/6,(n-1-i)/6) if sc.get('fade',True) else 1
            img=fr.convert('RGB')
            if fa<1: img=Image.blend(Image.new('RGB',(W,H),(0,0,0) if sc.get('bg')=='red' else (255,255,255)),img,max(0,fa)*0.6+0.4)
            p.stdin.write(img.tobytes())
        total+=sc['dur']
    p.stdin.close(); p.wait()
    music=out+'.wav'
    jingle=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','jingle.mp3')
    if os.path.exists(jingle):  # shop's own original jingle (no copyright claims), looped/trimmed to the reel, faded out
        subprocess.run(['ffmpeg','-y','-loglevel','error','-stream_loop','-1','-i',jingle,'-t',str(total),'-af',f'afade=t=out:st={max(0,total-1.5)}:d=1.5','-ar','44100',music],check=True)
    else: make_music(total,music)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',tmp,'-i',music,'-c:v','copy','-c:a','aac','-b:a','160k','-shortest',out],check=True)
    os.remove(tmp); os.remove(music)
def make_music(dur,path,sr=44100):
    t=np.arange(int(dur*sr))/sr; bpm=100; beat=60/bpm
    prog=[(220,277.2,329.6),(196,246.9,293.7),(174.6,220,261.6),(196,246.9,293.7)]
    out=np.zeros_like(t)
    for k in range(int(dur/(beat*4))+1):
        ch=prog[k%4]; s0=k*beat*4; m=(t>=s0)&(t<s0+beat*4); tt=t[m]-s0
        env=np.minimum(1,tt*4)*np.exp(-tt*0.3)
        for f in ch: out[m]+=0.06*np.sin(2*np.pi*f*tt)*env+0.02*np.sin(2*np.pi*2*f*tt)*env
    for b in range(int(dur/beat)+1):
        s0=b*beat; m=(t>=s0)&(t<s0+0.25); tt=t[m]-s0
        out[m]+=0.35*np.sin(2*np.pi*(55+90*np.exp(-tt*30))*tt)*np.exp(-tt*14)
        s1=s0+beat/2; m=(t>=s1)&(t<s1+0.05); tt=t[m]-s1
        out[m]+=0.05*np.random.default_rng(b).normal(0,1,m.sum())*np.exp(-tt*80)
    fade=np.minimum(1,np.minimum(t/0.8,(dur-t)/1.5)); out*=fade
    out=(out/np.max(np.abs(out))*0.6*32767).astype(np.int16)
    import wave; w=wave.open(path,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(out.tobytes()); w.close()
if __name__=='__main__':
    render(json.load(open(sys.argv[1],encoding='utf-8')),sys.argv[2])
