from pathlib import Path

# Reuse the existing drawing primitives without rerunning the iOS exports.
task_dir=Path(__file__).resolve().parent
helpers=(task_dir/'render_ios_glass.py').read_text(encoding='utf-8').split("\nhome=make_screen('home')")[0]
exec(compile(helpers,str(task_dir/'render_ios_glass.py'),'exec'))

def android_navigation(im,active='wallet'):
    # Material 3 NavigationBar: 80 dp container, 24 dp icons,
    # 56 x 32 dp indicator, 4 dp label gap, plus gesture inset.
    container='#EEF2FA'
    ImageDraw.Draw(im).rectangle((0,740*S,390*S,844*S),fill=container)
    for idx,(key,label,ico) in enumerate([('home','首页','home'),('wallet','钱包','wallet')]):
        cx=97.5+idx*195
        selected=key==active
        if selected:
            rr(im,[cx-28,752,cx+28,784],16,'#DCE7FF')
        icon(im,ico,cx-12,756,24,BLUE if selected else '#535D70',selected)
        txt(im,cx,788,label,12,BLUE if selected else '#535D70',selected,anchor='mt')
    # Device gesture-area example; actual inset is supplied by Android at runtime.
    rr(im,[141,832,249,836],2,INK)

source=Image.open(OUT/'wallet-reference.png').convert('RGBA')
assert source.size==(431,886),'The screenshot crop must be rechecked.'
original=source.crop((31,54,401,854)).resize((390*S,844*S),Image.Resampling.LANCZOS)
android=original.copy()
android_navigation(android)
assert ImageChops.difference(original.crop((0,0,390*S,740*S)).convert('RGB'),android.crop((0,0,390*S,740*S)).convert('RGB')).getbbox() is None
android.convert('RGB').save(OUT/'android-material-wallet.png')
resize(android,390).convert('RGB').save(OUT/'android-material-wallet-review.png')
ios=Image.open(OUT/'ios-glass-wallet.png').convert('RGBA')

board=Image.new('RGBA',(1020*S,1400*S),'#F0F3F8')
txt(board,60,42,'WALLET  /  PLATFORM STUDY',13,BLUE,True,numeric=True)
txt(board,60,77,'同一页面，两种底栏',36,INK,True)
txt(board,60,139,'保留钱包原版内容 · 蓝色主色 · 首页 / 钱包',15,MUTED)
txt(board,60,193,'01   iOS · 玻璃版',14,MUTED,True)
txt(board,570,193,'02   Android · Material 3',14,MUTED,True)
device(board,ios,60,228)
device(board,android,570,228)
line(board,[(60,1126),(960,1126)],'#D8E1EE',1)
txt(board,60,1155,'悬浮玻璃底栏',21,INK,True)
txt(board,60,1201,'半透明模糊、细高光边缘',15,MUTED)
txt(board,60,1232,'选中胶囊包含图标和文字',15,MUTED)
txt(board,570,1155,'原生导航组件样式',21,INK,True)
txt(board,570,1201,'固定实色底座，保留底部安全区',15,MUTED)
txt(board,570,1232,'小胶囊标记图标，文字位于下方',15,MUTED)
txt(board,60,1310,'静态视觉方案 · 尚未运行原生客户端验证',12,'#8792A5')
txt(board,960,1310,'v0.3',12,'#8792A5',anchor='rt',numeric=True)
resize(board,1530).convert('RGB').save(OUT/'android-material-navigation-preview.png')

detail=Image.new('RGBA',(1020*S,350*S),'#F0F3F8')
txt(detail,60,30,'Android 底栏 · 两种选中状态',22,INK,True)
for idx,active in enumerate(['home','wallet']):
    state=Image.new('RGBA',(390*S,844*S),BG)
    android_navigation(state,active)
    crop=state.crop((0,724*S,390*S,844*S))
    x=60 if idx==0 else 570
    txt(detail,x,91,'首页选中' if idx==0 else '钱包选中',13,MUTED)
    detail.alpha_composite(crop,(x*S,126*S))
txt(detail,60,291,'品牌蓝主题 · 导航底座固定 · 图标后方显示选中指示块',14,MUTED)
resize(detail,1530).convert('RGB').save(OUT/'android-material-tab-states.png')
print('Saved Android preview and comparison. Verified: wallet content above the bottom bar is pixel-identical to the resized reference.')
