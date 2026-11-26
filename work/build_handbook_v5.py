from pathlib import Path
import base64, json, re, html

P=Path(__file__).resolve().parents[1]
OUT=P/'产出/历史版本/V5'
OUT.mkdir(exist_ok=True)
(OUT/'qa').mkdir(exist_ok=True)
# Reuse the reviewed content and the source assets without rebuilding older releases.
old=(P/'work/build_handbook_v41.py').read_text()
env={'__file__':str(P/'work/build_handbook_v41.py')}
exec(old.split("\ncss='''")[0],env)
exec(old[old.index('assets=[]'):old.index("htmlchap=''")],env)
chap,process,assets=env['chap'],env['process'],env['assets']
logo,data,inline,rows,steps=env['logo'],env['data'],env['inline'],env['rows'],env['steps']
O=env['O']; chars=env['chars']; proofs=env['proofs']
files={a['id']:a['files'] for a in assets}
files['aisee-logo']={'svg':data(O/'logo/aisee-logo-wordmark.svg','image/svg+xml')}

# These descriptions name visible shapes and actions; suggested uses are editorial proposals.
defs={
'hello':('打个招呼','问候与陪伴','细线手臂向外伸展，保留圆润身体。','睁眼看向一侧，抬手招呼。','欢迎页、开场、轻量提示。'),
'analysis':('仔细看看','探索与思考','单眼主体搭配黑边放大镜。','举起放大镜，目光朝向观察方向。','诊断入口、检查内容、发现问题。'),
'music':('听见节奏','问候与陪伴','头戴拱形耳机，黄色耳罩作为配件。','侧向注视，音符强化听音乐的状态。','音频内容、轻松陪伴、活动预热。'),
'laptop':('开始工作','创作与行动','身体前方放置笔记本电脑。','手臂靠近电脑，表现专注操作。','任务开始、工作指南、内容编辑。'),
'cap':('准备出发','探索与思考','蓝色身体搭配黄色细节的鸭舌帽。','帽檐侧倾，眼睛沿同一方向注视。','出发、探索、新手引导。'),
'checklist':('逐项完成','创作与行动','柠檬绿身体搭配勾选清单。','手持清单，呈现检查和完成的动作。','任务列表、完成提示、操作步骤。'),
'spark':('一点亮光','庆祝与鼓励','圆润主体旁搭配一枚小星芒。','侧向注视，以星芒表达轻快情绪。','发现亮点、简短提示、积极反馈。'),
'scarf':('暖暖陪伴','问候与陪伴','紫色身体围着黄白条纹围巾。','姿态安静，围巾尾端向侧面延伸。','日常问候、季节内容、陪伴场景。'),
'magic':('点亮灵感','探索与思考','蓝色主体举起黄色星星魔杖。','伸出细线手臂，把星星举向上方。','灵感提示、创意探索、惊喜反馈。'),
'reading':('读一会儿','探索与思考','身体前方打开书本，双手扶住书页。','目光朝侧上方，动作保持平稳。','阅读指南、知识内容、学习提示。'),
'megaphone':('大声说出来','创作与行动','珊瑚色主体搭配黄色扩音器。','举起扩音器，旁侧线条提示声音。','公告、新内容发布、活动通知。'),
'crown':('为你加冕','庆祝与鼓励','柠檬绿身体上方放置黄色皇冠。','睁眼侧视，皇冠和短线强调喜悦。','成就、里程碑、积极反馈。'),
'fitness':('动起来','创作与行动','黄色身体两侧搭配紫色哑铃。','两只手臂抬起，做举哑铃的动作。','行动提醒、持续练习、任务动员。'),
'goggles':('随时探索','探索与思考','紫色身体头顶搭配黄框护目镜。','睁眼注视，护目镜停留在额头位置。','实验、新功能探索、准备阶段。'),
'paper-plane':('把想法送出','创作与行动','蓝色身体搭配纸飞机及虚线路径。','视线朝向右上方，纸飞机向外飞出。','发布、发送、分享和出发。'),
'coffee':('休息一下','问候与陪伴','黄色身体侧边握着白色咖啡杯。','抬手端杯，以蒸汽线表达热饮。','短暂休息、问候、轻松内容。'),
'sleep':('好好休息','问候与陪伴','珊瑚色身体搭配紫白条纹枕头。','闭眼休息，睡眠符号标记状态。','休息、晚安、暂停状态。'),
'idea':('想到啦','探索与思考','圆润身体搭配灯泡或灯泡想法泡。','目光集中，灯泡表达产生想法。','灵感、建议、思路解释。'),
'sprout':('慢慢生长','探索与思考','身体顶端长出两片绿色嫩叶。','保持简单睁眼姿态，让嫩芽成为重点。','成长、持续积累、开始尝试。'),
'camera':('记录这一刻','创作与行动','主体前方放置黄色或绿色相机。','细线手臂扶住相机，保持镜头朝前。','内容记录、拍摄、活动留念。'),
'surprise-box':('打开惊喜','庆祝与鼓励','主体从打开的纸盒中探出。','眼睛露在盒口上方，手臂扶住边缘。','上新、礼物、打开内容。'),
'chef':('好好准备','创作与行动','黄色身体戴厨师帽，手持锅铲。','抬起配件，呈现准备制作的状态。','制作流程、准备工作、幕后内容。'),
'sunglasses':('轻松一点','问候与陪伴','身体上方覆盖黑色太阳镜。','以太阳镜和放松的手臂表达轻松状态。','轻松内容、活动氛围、休闲场景。'),
'books':('知识积累','探索与思考','蓝色身体旁摆放多本彩色书籍。','主体朝向书本，书籍形成侧边重心。','资源清单、阅读推荐、知识整理。'),
'party':('一起庆祝','庆祝与鼓励','条纹派对帽搭配散落的彩纸。','睁眼侧视，帽子与彩纸表达庆祝。','活动、生日、阶段完成。'),
'brand-flag':('一起出发','创作与行动','柠檬绿身体举起黄色旗帜。','细线手臂握旗杆，旗面向侧面展开。','团队活动、集合、开始行动。'),
'shine':('闪闪发光','庆祝与鼓励','黄色主体搭配独立星芒。','手臂向外抬起，呈现积极回应。','表扬、亮点展示、小成就。'),
'speed':('马上行动','创作与行动','紫色身体搭配黄色速度火焰。','身体偏向前方，侧边速度线提示移动。','快速开始、行动号召、进度推动。'),
'headset':('随时回应','问候与陪伴','珊瑚色主体戴带麦克风的耳机。','麦克风靠近脸部，保持侧向注视。','帮助、沟通、服务说明。'),
'code':('认真创造','创作与行动','蓝色主体手持带代码符号的面板。','手臂围住面板，突出正在制作的动作。','开发内容、创作过程、工具说明。'),
'cloud':('在云端','探索与思考','柠檬绿身体从白色云朵后探出。','眼睛与头部露出云层，姿态轻盈。','想象、灵感、轻松过渡。'),
'astronaut':('向未知出发','探索与思考','奶油色主体置于透明头盔内。','侧向注视，保留完整头盔与星芒。','探索、新阶段、远景内容。'),
'beanie':('今天也在','问候与陪伴','柠檬绿身体戴紫色针织帽。','帽子稍向侧边倾斜，眼睛保持睁开。','日常问候、个人表达、社区内容。'),
'star':('抱住好事','庆祝与鼓励','珊瑚色身体双手抱着黄色星星。','手臂围住星星，动作温和而积极。','鼓励、感谢、完成反馈。'),
'pencil':('写下想法','创作与行动','粉色身体手持黄色铅笔。','铅笔朝左下方倾斜，表现书写动作。','文案创作、编辑、记录想法。'),
'hero-cape':('勇敢尝试','庆祝与鼓励','紫色身体披着向后展开的黄色披风。','身体朝前，披风和速度线向后展开。','挑战、支持、鼓励尝试。'),
'analytics':('看看变化','探索与思考','粉色身体手持柱形图面板。','手臂扶住面板，以图表提示观察结果。','数据说明、复查变化、阶段回顾。'),
'cheer':('给你鼓励','庆祝与鼓励','奶油色身体两侧各拿一团黄色花球。','两侧手臂展开，花球表达加油动作。','鼓励、庆祝、团队支持。'),
'telescope':('看得更远','探索与思考','黄色身体靠近架在三脚架上的望远镜。','手臂靠近镜身，表现观察远处。','研究、探索方向、规划。'),
'graduate':('学有所获','庆祝与鼓励','柠檬绿主体戴黑色学士帽。','帽檐斜向一侧，流苏自然下垂。','学习完成、培训、阶段成长。'),
'swim':('放松漂一会儿','问候与陪伴','紫色身体坐在黄白相间的游泳圈里。','两侧波浪线表达漂浮与放松。','夏日内容、休息、轻松陪伴。')}
groups=['全部角色','问候与陪伴','探索与思考','创作与行动','庆祝与鼓励']
coloursA=['#FFE253','#C9FE12','#CDA1EF','#FFF0D7','#97D6F3','#C9FE12','#FF8D79','#CDA1EF','#97D6F3','#FFF0D7','#FF8D79','#C9FE12','#FFE253','#CDA1EF','#97D6F3','#FFE253','#FF8D79','#CDA1EF','#97D6F3','#FFF0D7','#C9FE12','#FFE253','#FF8D79','#97D6F3','#FFF0D7','#C9FE12','#FFE253','#CDA1EF','#FF8D79','#97D6F3','#C9FE12','#FFF0D7']
coloursB=['#FFE253','#FFF0D7','#C9FE12','#CDA1EF','#97D6F3','#FF8D79','#97D6F3','#F5A1CE','#FFE253','#FFF0D7','#C9FE12','#FFE253','#CDA1EF','#C9FE12','#97D6F3','#FF8D79','#F5A1CE','#FFF0D7','#8BE2D1','#FFF0D7','#FFE253','#C9FE12','#97D6F3','#CDA1EF']
priority=['B01-hello','B04-analysis','B05-music','B06-star','B11-reading','B20-astronaut']
ordered=sorted(chars,key=lambda a:priority.index(a['id']) if a['id'] in priority else 6+chars.index(a))
cards=[];catalog=[]
for a in ordered:
 n,group,look,action,use=defs[a['name']]
 color=(coloursA if a['set']=='A' else coloursB)[int(a['id'][1:3])-1]
 # Keep displayed source images within native pixel dimensions.
 uri=files[a['id']]['png']
 card=f'''<article class="character" data-group="{group}" data-query="{a['id']} {n} {group}" style="--character-colour:{color}">
 <div class="character-figure"><img src="{uri}" alt="{n}，{look}" width="{a['width']}" height="{a['height']}" loading="lazy"></div>
 <span class="character-role">{group}</span><h4>{n}</h4><span class="character-id">{a['id']}</span>
 <p class="character-setting">{use}</p><dl class="character-details"><div><dt>造型</dt><dd>{look}</dd></div><div><dt>表情动作</dt><dd>{action}</dd></div></dl>
 <div class="character-downloads"><button data-download="{a['id']}" data-format="png">透明 PNG</button>'''
 if a['id'] in proofs:card+=f'<button data-download="{a["id"]}-vector-proof" data-format="svg">精修 SVG · 待确认</button>'
 card+='</div></article>';cards.append(card)
 catalog.append({'id':a['id'],'title':n,'group':group,'appearance':look,'expression_action':action,'suggested_use':use,'setting_status':'场景分组与用途为编辑提案','asset_status':'已确认原图','original_width':a['width'],'original_height':a['height']})

character_intro='''<p class="section-intro">同一只眼睛，许多种表达。保留你提供的身体轮廓、配色和道具，让每一款角色都有清楚的使用场景。</p>
<nav class="subnav" aria-label="人物章节内容"><a href="#character-setting">角色设定</a><a href="#character-shape">造型</a><a href="#character-action">表情动作</a><a href="#character-rules">使用规则</a><a href="#character-download">素材下载</a></nav>
<div class="subsection" id="character-setting"><h3>角色设定</h3><p>THE SEE CREW 是两张原图中的角色系列。本版以「好奇、友好、愿意行动」整理角色性格，并按日常使用场景分组，方便选用。</p><p class="note">性格关键词、中文展示名与场景分组是本次编辑提案，便于检索；不代表已确认的官方角色命名或产品职能。</p>
<div class="principles"><div><h4>好奇</h4><p>通过单眼的朝向和放大镜、望远镜等道具，表达观察与发现。</p></div><div><h4>友好</h4><p>通过圆润身体、细线手臂和轻松的姿态，表达陪伴与回应。</p></div><div><h4>行动</h4><p>用铅笔、相机、清单和纸飞机，把抽象想法变成可见的动作。</p></div></div></div>
<div class="subsection" id="character-download"><div class="section-toolbar"><div><h3>一款角色，一种表达</h3><p>56 款独立素材。按场景筛选，直接下载对应角色。</p></div><span id="character-count" role="status"></span></div>
<div class="character-controls"><div class="segmented" role="group" aria-label="按角色场景筛选">'''+''.join(f'<button data-character-group="{g}" aria-pressed="{str(i==0).lower()}">{g}</button>' for i,g in enumerate(groups))+'''</div><input id="character-search" type="search" placeholder="搜索角色或编号" aria-label="搜索角色或编号"></div>
<div class="character-grid">'''+''.join(cards)+'''</div><p id="character-empty" hidden>没有找到对应角色。试试「星星」「阅读」或 B20。</p><div class="pagination"><button id="character-prev">上一页</button><span id="character-page" aria-live="polite"></span><button id="character-next">下一页</button></div><p class="note">透明 PNG 保持已确认的原图像素。三款精修 SVG 单独标注为待确认，不与原图混淆。</p></div>'''

def small_character(cid,caption):
 return f'<figure class="specimen"><img src="{files[cid]["png"]}" alt="{caption}" loading="lazy"><figcaption>{caption}</figcaption></figure>'
shape='''<div class="subsection" id="character-shape"><h3>造型：保持同一套识别</h3><p>身体轮廓、眼睛关系、细线手臂与原图道具共同组成角色。换场景时先选择已有版本，不重新拼出另一种身体。</p><div class="shape-layout"><div class="shape-figure">'''+small_character('B01-hello','基础轮廓 · B01')+'''</div>'''+rows([('身体','圆顶、平缓底边、轻微不对称；保留原图轮廓，不拉宽或压扁。'),('眼睛','白色眼形与黑色眼珠配合；保留朝向、大小和位置，不补画通用眼睛。'),('线条','细黑线手臂与道具轮廓，圆润转折；保持原图线宽关系。'),('配色','角色颜色遵循两张原图；品牌柠檬绿与黄色用于版面和场景，不统一重染人物。')])+'''</div></div>'''
action='''<div class="subsection" id="character-action"><h3>表情与动作：用已有姿态说话</h3><p>角色的情绪来自视线、手臂和道具，不依赖夸张变形。以下为原图中已经存在的动作。</p><div class="action-grid">'''+''.join(small_character(cid,label) for cid,label in [('B01-hello','问候 / 抬手'),('B04-analysis','专注 / 观察'),('B08-pencil','创作 / 书写'),('B18-cheer','鼓励 / 加油'),('A17-sleep','放松 / 休息'),('B23-paper-plane','行动 / 发送')])+'''</div></div>'''
rules='''<div class="subsection" id="character-rules"><h3>使用规则</h3><div class="rules-grid"><div><h4>推荐这样用</h4><ul><li>每个信息块选择一个主角色，让动作服务于内容。</li><li>角色完整呈现，四周留出道具与手臂所需空间。</li><li>使用白色、浅灰或干净的品牌色底，确保眼睛与轮廓清楚。</li><li>正式 Logo 独立使用；角色承担插画和情绪表达。</li><li>长页可在不同章节选不同角色，同一画面控制数量。</li></ul></div><div><h4>避免这样用</h4><ul><li>不拉伸、翻转眼睛或改变身体颜色。</li><li>不剪断手臂、配件、头盔或动作线。</li><li>不把多款角色挤成一张难以辨认的素材墙。</li><li>不把角色、独立眼睛或自制徽章当成品牌 Logo。</li><li>不把小尺寸 PNG 直接放大用于大幅印刷。</li></ul></div></div></div>'''
proof='''<div class="subsection" id="character-proof"><h3>从原图到精修</h3><p>先核对抱星星、宇航员和纸飞机三款。下方大图为矢量精修样稿，小图为已确认原图；全套同步仍等待这三款效果确认。</p>'''+env['proofbody']+'''<div class="process">'''+steps([('整理原图','两张原图拆为 56 款透明素材，每款独立查看和下载。'),('修复眼珠','B18、B20、B23 的拖尾已按反馈修正，保留视线方向。'),('精修对照','以实际曲线重建三款样稿，保持主体、道具和眼睛关系。'),('确认后同步','收到样稿反馈后，再按同一标准处理其余角色。')])+'''</div></div>'''
chap[8]['body']=character_intro+shape+action+rules+proof
process.pop(9,None)
chap[12]['body']=chap[12]['body'].replace('13 个章节的离线 HTML 与 PDF。PDF 内 Logo、字体、图标为矢量。','本次交付 13 个章节的自包含 HTML；本版不重新生成 PDF。').replace('V4.1 审阅版','V5 HTML 审阅版')
process[5]=process[5].replace('找回母版','引用母版')
process[6]=process[6].replace('手册封面和图案循环单元','品牌预览和图案循环单元')
process[13]=process[13].replace('桌面、平板、手机、下载、PDF 分页及图片有效分辨率','桌面、平板、手机、章节导航、筛选与下载')
process[10]=process[10].replace('本版 PDF','此前 PDF')
chap[4]['body']+= '<button class="text-button" data-download="aisee-logo" data-format="svg">下载正式 Logo SVG</button>'

css=(P/'work/handbook_v5.css').read_text()
js=(P/'work/handbook_v5.js').read_text()
nav='';last=None
for i,c in enumerate(chap,1):
 if c['group']!=last:
  if last:nav+='</div>'
  nav+=f'<div class="nav-group"><h2>{c["group"]}</h2>';last=c['group']
 nav+=f'<a href="#chapter-{i:02}"><span>{i:02}</span>{c["title"]}</a>'
nav+='</div>'
contents=''
for group in ['THE IDEA','THE LOOK','IN USE']:
 contents+=f'<div><h2>{group}</h2>'+''.join(f'<a href="#chapter-{i:02}"><span>{i:02}</span><div>{c["title"]}<small>{c["cn"]}</small></div></a>' for i,c in enumerate(chap,1) if c['group']==group)+'</div>'
preview=f'<figure class="brand-preview"><figcaption>aisee · 原始组合 Logo</figcaption><div class="brand-preview-logo">{logo()}</div><div class="brand-preview-colours"><span>柠檬绿 <b>#C9FE12</b></span><span>黄色 <b>#FFE253</b></span></div></figure>'
cover=f'<section class="cover" id="top"><p class="edition">Brand book · V5 HTML review · 13 November 2026</p><h1>The aisee brand, <span>in one place.</span></h1><p class="cover-description">从品牌理念到视觉与应用。名称、标志、色彩、字体、角色和制作记录，放在一起，方便理解，也方便使用。</p>{preview}<nav class="contents" aria-label="手册目录">{contents}</nav></section>'
leads=['如何书写与使用品牌名称。','从真实产品出发，说明品牌在做什么。','根据实际工作流，理解内容面对谁。','用清楚、直接、有依据的语言沟通。','每一次使用，都从同一份原始文件开始。','柠檬绿与黄色，共同构成品牌主色。','使用我们的字体，建立稳定的阅读节奏。','由现有标志延伸出重复与组合。','角色设定、造型、表情动作、使用规则与独立下载。','功能图标与品牌插画，各自承担清楚的职责。','将同一套视觉语言带进不同场景。','在变化的物料里，保持不变的识别。','找到对应版本，下载实际需要的素材。']
htmlchap=''
for i,c in enumerate(chap,1):
 body=c['body']+process.get(i,'')+(env['lib'] if i==13 else '')
 htmlchap+=f'<section class="chapter" id="chapter-{i:02}"><div class="chapter-marker"><span>{i:02}</span>{c["title"]}</div><div class="chapter-heading"><h2>{c["title"]}<span>{c["cn"]}</span></h2><p>{leads[i-1]}</p></div><div class="chapter-body">{body}</div></section>'
body=f'''<a class="skip-link" href="#top">跳到正文</a><header class="mobile-bar"><a href="#top" aria-label="aisee 品牌手册首页">{logo()}</a><span>Brand book · V5</span><button id="menu-toggle" aria-expanded="false" aria-controls="mobile-menu">目录</button></header><div id="mobile-menu" hidden><nav aria-label="移动章节目录">{nav}</nav></div><div class="shell"><aside class="sidebar"><a class="sidebar-logo" href="#top" aria-label="aisee 品牌手册首页">{logo()}</a><p class="sidebar-edition">Brand book · V5 HTML review<br>13 November 2026</p><nav aria-label="章节导航">{nav}</nav></aside><main class="content">{cover}{htmlchap}<footer><span>aisee · 品牌手册 V5</span><a href="#top">返回顶部</a></footer></main></div><div id="live-status" class="live-status" role="status" aria-live="polite"></div>'''

# Subset locally so new Chinese descriptions render in the actual brand font offline.
from fontTools import subset
opts=subset.Options();opts.flavor='woff2'
font=subset.load_font(str(P/'work/NotoSansSC-VF.ttf'),opts)
ss=subset.Subsetter(options=opts);ss.populate(text=''.join(sorted(set(c for c in body+js if ord(c)>127))))
ss.subset(font);subset.save_font(font,str(OUT/'NotoSansSC-subset.woff2'),opts)
fontcss="@font-face{font-family:Karla;src:url("+data(O/'fonts/Karla-VariableFont_wght.ttf','font/ttf')+") format('truetype');font-weight:200 800;font-display:swap}@font-face{font-family:'Noto Sans SC';src:url("+data(OUT/'NotoSansSC-subset.woff2','font/woff2')+") format('woff2');font-weight:100 900;font-display:swap}"
favicon=data(P.parent/'aisee design systerm/assets/aisee-logo-mark.png','image/png')
page=f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>aisee 品牌手册 · V5</title><meta name="description" content="aisee 品牌理念、视觉规范、角色与应用素材。"><link rel="icon" type="image/png" href="{favicon}"><link rel="apple-touch-icon" href="{favicon}"><style>{fontcss}{css}</style></head><body>{body}<script>const files={json.dumps(files,ensure_ascii=False)};\n{js}</script></body></html>'
(OUT/'AISEE-brand-handbook.html').write_text(page)
(OUT/'characters-catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2))
dna=json.loads((P/'sources/design-dna/quod-reference.dna.json').read_text())
dna['meta'].update(name='AISEE V5 / Quod layout adaptation',created_at='2026-11-13',status='沿用已确认品牌颜色与字体；按用户指定参考更新版面')
dna['meta']['source_references'].append({'url':'https://getquod.ai/brand#top','evidence':'2026-11-13 live HTML and CSS; user provided first-screen and character-card screenshots'})
ds=dna['design_system'];ds['color']['surface'].update(background='#FAFAFA',card='#FFFFFF',elevated='#FFFFFF');ds['color']['primary']={'hex':'#C9FE12','role':'品牌双主色之一'};ds['color']['accent']={'hex':'#FFE253','role':'品牌双主色之一'};ds['color']['hover']={'hex':'#1111110A','source':'colour/bg/hover'}
ds['typography']['font_families']={'heading':'Karla / Noto Sans SC','body':'Karla / Noto Sans SC','mono':'Karla tabular numerals'}
ds['typography']['type_scale']['display'].update(size='56px desktop / 38px mobile',weight=400,line_height='1.06',tracking='-0.04em')
ds['layout'].update(max_content_width='1480px shell / 1136px main including 48px side gutters',columns='264px sidebar + main; three character columns',gutter='12px character grid; 48px main',breakpoints='1099px mobile navigation, 720px two columns, 540px one column')
ds['components']['component_notes']='56 independent character cards with search, categories, pagination and PNG downloads; 3 separately labeled pending SVG proofs. Official favicon. No full contact-sheet hero.'
(OUT/'design-dna.json').write_text(json.dumps(dna,ensure_ascii=False,indent=2))
print(json.dumps({'html':str(OUT/'AISEE-brand-handbook.html'),'size_MB':round(len(page.encode())/1e6,2),'chapters':len(chap),'characters':len(cards),'library':len(assets)}))
