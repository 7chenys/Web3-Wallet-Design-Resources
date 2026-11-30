from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from pathlib import Path
import math

OUT = Path(__file__).resolve().parent
S = 3
BLUE = '#2457DB'
INK = '#14213C'
MUTED = '#65708A'
BG = '#F5F7FB'
FONT = Path('C:/Windows/Fonts')

def color(c, a=255):
    if isinstance(c, tuple): return c
    c=c.lstrip('#'); return tuple(int(c[i:i+2],16) for i in (0,2,4))+(a,)

def rr(im, box, radius, fill, outline=None, width=1):
    ImageDraw.Draw(im).rounded_rectangle(tuple(round(v*S) for v in box), radius=radius*S, fill=fill, outline=outline, width=round(width*S))

def line(im, points, fill, width=1.7):
    ImageDraw.Draw(im).line([(round(x*S),round(y*S)) for x,y in points], fill=fill, width=max(1,round(width*S)),joint='curve')

def ellipse(im, box, fill=None, outline=None, width=1.7):
    ImageDraw.Draw(im).ellipse(tuple(round(v*S) for v in box),fill=fill,outline=outline,width=max(1,round(width*S)))

def txt(im, x,y,text,size=14,fill=INK,bold=False,anchor='lt',numeric=False):
    face = ('seguisb.ttf' if bold else 'segoeui.ttf') if numeric else ('msyhbd.ttc' if bold else 'msyh.ttc')
    font=ImageFont.truetype(str(FONT/face),round(size*S))
    ImageDraw.Draw(im).text((round(x*S),round(y*S)),text,font=font,fill=fill,anchor=anchor,stroke_width=0)

def icon(im,name,x,y,size=24,fill=INK,active=False):
    def pts(v):return [(x+a*size/24,y+b*size/24) for a,b in v]
    def ln(v,w=1.8):line(im,pts(v),fill,w*size/24)
    def r(box,rad=3,fc=None):rr(im,[x+box[0]*size/24,y+box[1]*size/24,x+box[2]*size/24,y+box[3]*size/24],rad*size/24,fc,fill,1.7*size/24)
    if name=='home':
        p=pts([(3,10),(12,2.8),(21,10),(21,20.5),(15,20.5),(15,14),(9,14),(9,20.5),(3,20.5),(3,10)])
        if active:ImageDraw.Draw(im).polygon([(round(a*S),round(b*S)) for a,b in p],fill=fill)
        else:line(im,p,fill,1.8*size/24)
    elif name=='wallet':
        r([3,5,21,20],3,fill if active else None)
        ln([(4,9),(20,9)],1.3)
        if active:
            rr(im,[x+14*size/24,y+11*size/24,x+22*size/24,y+17*size/24],2*size/24,'#EAF1FF')
            ellipse(im,[x+16*size/24,y+13.3*size/24,x+17.5*size/24,y+14.8*size/24],fill)
        else:ln([(21,12),(15,12),(15,16),(21,16)],1.5)
    elif name=='send':ln([(6,18),(18,6)]);ln([(7,6),(18,6),(18,17)])
    elif name=='receive':ln([(18,6),(6,18)]);ln([(6,7),(6,18),(17,18)])
    elif name=='swap':ln([(3,8),(21,8),(17,4)]);ln([(21,16),(3,16),(7,20)])
    elif name=='plus':ln([(5,12),(19,12)]);ln([(12,5),(12,19)])
    elif name=='chevron':ln([(9,6),(15,12),(9,18)],1.6)
    elif name=='down':ln([(7,10),(12,15),(17,10)],1.6)
    elif name=='scan':
        for p in [[(8,3),(3,3),(3,8)],[(16,3),(21,3),(21,8)],[(3,16),(3,21),(8,21)],[(21,16),(21,21),(16,21)]]:ln(p)
        ln([(7,12),(17,12)])
    elif name=='settings':
        ellipse(im,[x+5*size/24,y+5*size/24,x+19*size/24,y+19*size/24],None,fill,1.8)
        ellipse(im,[x+9*size/24,y+9*size/24,x+15*size/24,y+15*size/24],None,fill,1.7)
        for a in range(0,360,45):
            a=math.radians(a);ln([(12+7*math.cos(a),12+7*math.sin(a)),(12+10*math.cos(a),12+10*math.sin(a))],2)
    elif name=='eye':
        p=pts([(2,12),(6,7),(12,5.5),(18,7),(22,12),(18,17),(12,18.5),(6,17),(2,12)])
        line(im,p,fill,1.3)
        ellipse(im,[x+9*size/24,y+9*size/24,x+15*size/24,y+15*size/24],None,fill,1.3)

def status(im):
    txt(im,29,18,'9:41',14,INK,True,numeric=True)
    rr(im,[145,10,245,35],14,'#101725')
    for k,h in enumerate([4,6,8,10]):rr(im,[302+k*4,28-h,304.5+k*4,28],.7,INK)
    d=ImageDraw.Draw(im)
    for r,w in [(9,1.8),(5.5,1.7)]:d.arc([(329-r)*S,(22-r)*S,(329+r)*S,(22+r)*S],218,322,fill=INK,width=round(w*S))
    ellipse(im,[327.6,26,330.4,28.8],INK)
    rr(im,[344,18,366,29],3,None,INK,1)
    rr(im,[346,20,362,27],1,INK)
    rr(im,[367,21,369,26],1,INK)

def token(im, symbol,x,y):
    fills={'ETH':'#EBEFFF','USDC':'#E3F0FF','BTC':'#FFF1DF'}
    rr(im,[x,y,x+42,y+42],21,fills[symbol])
    if symbol=='ETH':
        d=ImageDraw.Draw(im)
        def polygon(p,c):d.polygon([(round((x+a)*S),round((y+b)*S)) for a,b in p],fill=c)
        polygon([(21,7),(12,22),(21,18)],'#8E9CDE');polygon([(21,7),(30,22),(21,18)],'#5267B3')
        polygon([(12,24),(21,29),(21,35)],'#8E9CDE');polygon([(30,24),(21,29),(21,35)],'#5267B3')
    elif symbol=='USDC':
        ellipse(im,[x+7,y+7,x+35,y+35], '#3776CB');txt(im,x+21,y+8,'$',23,'white',True,anchor='mt',numeric=True)
    else:txt(im,x+21,y+7,'₿',25,'#EE9D36',True,anchor='mt',numeric=True)

def asset_row(im,y,symbol,network,value,qty):
    token(im,symbol,24,y+10)
    txt(im,78,y+10,symbol,15,INK,True,numeric=True)
    txt(im,78,y+34,network,11,MUTED)
    txt(im,366,y+9,value,15,INK,True,anchor='rt',numeric=True)
    txt(im,366,y+34,qty,11,MUTED,anchor='rt',numeric=True)
    line(im,[(78,y+64),(366,y+64)],'#E8EDF5',.7)

def header(im,wallet=False):
    if wallet:
        txt(im,24,66,'钱包',24,INK,True)
        rr(im,[274,64,366,100],18,'white')
        txt(im,292,73,'账户管理',12,BLUE,True)
    else:
        rr(im,[24,64,60,100],12,'#DCE8FF');txt(im,42,69,'A',20,BLUE,True,anchor='mt',numeric=True)
        txt(im,70,63,'主钱包 · Account 1',14,INK,True)
        txt(im,70,87,'当前账户',10,MUTED)
        icon(im,'down',235,71,15)
        icon(im,'settings',282,70,23)
        icon(im,'scan',335,71,22)

def balance(im,y=123):
    rr(im,[24,y,366,y+168],22,BLUE)
    txt(im,44,y+19,'账户总余额',12,'#D6E3FF')
    icon(im,'eye',124,y+19,17,'#D6E3FF')
    rr(im,[285,y+17,346,y+39],11,'#446FE2');txt(im,315.5,y+21,'示例数据',9,'white',anchor='mt')
    txt(im,44,y+50,'$12,846.52',37,'white',True,numeric=True)
    txt(im,44,y+107,'+$286.34  (+2.28%)  今日',11,'#E0E9FF')
    txt(im,44,y+140,'3 条网络    ·    3 项资产',10,'#D6E3FF')

def actions(im,y=347):
    for i,(label,ic) in enumerate([('发送','send'),('接收','receive'),('兑换','swap'),('充值','plus')]):
        x=24+i*88
        rr(im,[x,y,x+78,y+77],17,'white')
        icon(im,ic,x+27,y+13,24,BLUE)
        txt(im,x+39,y+49,label,12,INK,True,anchor='mt')

def activity(im,y=730):
    txt(im,24,y,'最近动态',17,INK,True)
    txt(im,366,y+5,'全部',12,BLUE,anchor='rt')
    rr(im,[24,y+41,64,y+81],14,'#E0EBFF');icon(im,'receive',34,y+51,20,BLUE)
    txt(im,78,y+40,'收到 USDC',14,INK,True)
    txt(im,78,y+65,'Base · 已完成',11,MUTED)
    txt(im,366,y+41,'+320.00',14,INK,True,anchor='rt',numeric=True)

def glass_bar(im,active='home'):
    # The underlying page is blurred through a rounded mask; text remains sharp above it.
    x,y,w,h=20,744,350,68
    shadow=Image.new('RGBA',im.size)
    rr(shadow,[x+2,y+7,x+w-2,y+h+6],h/2,(37,56,90,38))
    im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(13*S)))
    mask=Image.new('L',im.size); rr(mask,[x,y,x+w,y+h],h/2,255)
    blur=im.filter(ImageFilter.GaussianBlur(15*S))
    # A restrained white material keeps the navigation legible on dense finance content.
    veil=Image.new('RGBA',im.size)
    vd=ImageDraw.Draw(veil)
    for j in range(int(h*S)):
        t=j/(h*S-1);a=int(160-34*math.sin(math.pi*t))
        vd.line([(x*S,y*S+j),((x+w)*S,y*S+j)],fill=(248,251,255,a))
    blur=Image.alpha_composite(blur,veil)
    im.paste(blur,(0,0),mask)
    # Soft inner refraction rim, then a fine bright outer edge.
    rim=Image.new('RGBA',im.size)
    rr(rim,[x+.6,y+.6,x+w-.6,y+h-.6],h/2,(255,255,255,0),(255,255,255,222),1)
    rr(rim,[x+1.8,y+1.8,x+w-1.8,y+h-1.8],h/2-1,(255,255,255,0),(126,149,185,28),.7)
    im.alpha_composite(rim)
    left=x+7+(168 if active=='wallet' else 0)
    sel=Image.new('RGBA',im.size)
    rr(sel,[left,y+7,left+168,y+h-7],28,(82,128,228,29),(255,255,255,125),.8)
    im.alpha_composite(sel)
    for idx,(key,label,ico) in enumerate([('home','首页','home'),('wallet','钱包','wallet')]):
        cx=x+7+84+idx*168;c=BLUE if key==active else '#556078'
        icon(im,ico,cx-12,y+13,24,c,key==active)
        txt(im,cx,y+41,label,10.5,c,True,anchor='mt')
    rr(im,[128,830,262,835],3,INK)

def make_screen(active):
    if active == 'wallet':
        source=Image.open(OUT/'wallet-reference.png').convert('RGBA')
        if source.size != (431,886):
            raise ValueError('Wallet reference bounds must be rechecked for this screenshot.')
        # Keep the supplied original screen as pixels; only the bottom navigation changes.
        im=source.crop((31,54,401,854)).resize((390*S,844*S),Image.Resampling.LANCZOS)
        preserved=im.crop((0,0,390*S,700*S)).convert('RGB')
        ImageDraw.Draw(im).rectangle((0,767*S,390*S,844*S),fill=source.getpixel((60,730)))
        glass_bar(im,'wallet')
        diff=ImageChops.difference(preserved,im.crop((0,0,390*S,700*S)).convert('RGB'))
        if diff.getbbox() is not None:
            raise AssertionError('The original wallet content was altered outside the bottom navigation area.')
        print('Verified: original wallet content above y=700 is pixel-identical after resizing.')
        return im
    im=Image.new('RGBA',(390*S,844*S),BG)
    status(im);header(im,active=='wallet');balance(im)
    if active=='home':
        txt(im,24,316,'交易中心',17,INK,True);actions(im)
        txt(im,24,455,'资产概览',17,INK,True)
        txt(im,366,460,'查看全部',12,BLUE,anchor='rt')
        asset_row(im,495,'ETH','Ethereum','$8,453.97','2.45 ETH')
        asset_row(im,567,'USDC','Base','$3,200.00','3,200 USDC')
        asset_row(im,639,'BTC','Bitcoin','$1,192.55','0.0193 BTC')
        activity(im,726)
    glass_bar(im,active)
    return im

def resize(im,w,h=None):
    return im.resize((round(w),round(h or im.height*w/im.width)),Image.Resampling.LANCZOS)

def device(board,screen,x,y):
    shadow=Image.new('RGBA',board.size)
    rr(shadow,[x-9,y-5,x+399,y+858],52,(24,39,63,30))
    board.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(17*S)))
    rr(board,[x-7,y-7,x+397,y+851],49,'#213047')
    rr(board,[x-4,y-4,x+394,y+848],47,'#090F1A')
    mask=Image.new('L',screen.size);rr(mask,[0,0,390,844],44,255)
    board.paste(screen,(round(x*S),round(y*S)),mask)

home=make_screen('home');wallet=make_screen('wallet')
home.convert('RGB').save(OUT/'ios-glass-home.png')
wallet.convert('RGB').save(OUT/'ios-glass-wallet.png')
resize(wallet,390).convert('RGB').save(OUT/'ios-glass-wallet-review.png')

board=Image.new('RGBA',(1020*S,1390*S),'#F0F3F8')
txt(board,60,42,'WALLET  /  iOS',13,BLUE,True,numeric=True)
txt(board,60,77,'玻璃底栏',38,INK,True)
txt(board,60,139,'蓝色主色 · 首页 / 钱包 · 原生 iOS 方向预览',15,MUTED)
txt(board,60,193,'01   首页选中',13,MUTED,True)
txt(board,570,193,'02   钱包选中',13,MUTED,True)
device(board,home,60,228);device(board,wallet,570,228)
line(board,[(60,1126),(960,1126)],'#D8E1EE',1)
txt(board,60,1160,'导航悬浮在内容之上',21,INK,True)
txt(board,60,1203,'浅色透光底座，细高光边缘。',15,MUTED)
txt(board,60,1234,'淡蓝色选中胶囊，图标与文字保持清晰。',15,MUTED)
txt(board,60,1307,'材质效果示意 · 交易与余额均为示例数据',12,'#8792A5')
txt(board,960,1307,'v0.2.1',12,'#8792A5',anchor='rt',numeric=True)
board=resize(board,1530)
board.convert('RGB').save(OUT/'ios-glass-tabs-preview.png')

detail=Image.new('RGBA',(1020*S,340*S),'#EFF3F9')
txt(detail,60,35,'底栏细节',22,INK,True)
detail_source=home.copy()
ImageDraw.Draw(detail_source).rectangle((0,719*S,390*S,744*S-1),fill=BG)
crop=detail_source.crop((12*S,736*S,378*S,822*S))
crop=resize(crop,900*S,900*S*86/366)
detail.alpha_composite(crop,(60*S,89*S))
resize(detail,1530).convert('RGB').save(OUT/'ios-glass-tab-detail.png')
print('Saved 4 PNG previews:',OUT)
