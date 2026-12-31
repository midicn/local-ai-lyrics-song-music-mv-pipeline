# -*- coding: utf-8 -*-
"""
seed_batch01.py — 第 1 批 10 个试点主题的 S0 主题卡 + 歌词 + 提示词编译（S1）。
产出：themes/<大类>/<主题ID>/{theme.json, lyrics/lyrics.txt, prompts/master.md, prompts/ace-step-1-5-xl-turbo..stable-audio-3-medium-base.txt}
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_common as sc

TAX = sc.load_json(sc.STUDIO / "taxonomy" / "themes.json")
TAX_BY_ID = {t["id"]: t for t in TAX["themes"]}
BATCH01 = sc.load_json(sc.STUDIO / "batches" / "batch-01" / "plan.json")["themes"]

LANG_NAME = {"zh": "Mandarin Chinese", "yue": "Cantonese", "en": "English", "ja": "Japanese", "ko": "Korean",
             "th": "Thai", "vi": "Vietnamese", "id": "Indonesian", "ms": "Malay", "hi": "Hindi", "ar": "Arabic",
             "fr": "French", "es": "Spanish", "it": "Italian", "de": "German", "el": "Greek", "ru": "Russian", "pt": "Portuguese"}

LYRICS = {
    "1-01": """[Intro]
(蝉鸣与木吉他分解和弦)

[Verse 1]
晚风把蝉声 吹得很轻
你走在左边 影子靠得很近
便利店门口 汽水冒着冰
我数着路灯 不敢看你的眼睛

[Pre-Chorus]
你说今晚的星星 像谁的心事
我攥紧了衣角 练习了千遍的句子

[Chorus]
趁这夏夜正好 我想对你告白
把藏了一整个季节的喜欢 都说出来
你笑起来 像橘子汽水冒泡的节拍
每一个气泡 都是我心动的公开

[Verse 2]
操场边的秋千 还荡着余温
单车后座 绕过慢慢亮起的城
耳机分你一边 循环着晚风
你说这条路 今晚好像特别短

[Chorus]
趁这夏夜正好 我想对你告白
把藏了一整个季节的喜欢 都说出来
你笑起来 像橘子汽水冒泡的节拍
每一个气泡 都是我心动的公开

[Bridge]
如果明年的夏天 还能并肩走
我想把这句话 再说一遍给你听

[Chorus]
趁这夏夜正好 我想对你告白
把藏了一整个季节的喜欢 都说出来
你笑起来 像星星落进汽水的节拍
每一个气泡 都是我心动的公开

[Outro]
趁这夏夜正好 我喜欢你""",
    "4-01": """[Verse 1]
十六岁的车站 背着旧行囊
绿皮火车的窗 装着一整个远方
父亲沉默的背影 站在月台边上
那一年我以为 远方就是成长

[Chorus]
走过的路 有风有雨有阳光
每一步都算数 每道疤都是奖赏
那些说再见的人 教会我坚强
那些回不去的路 都开满了花香

[Verse 2]
二十岁的城市 霓虹亮到天亮
出租屋的窗外 月亮瘦成一行
我把故乡的月 折进旧皮箱
才懂牵挂是 一碗热汤的重量

[Chorus]
走过的路 有风有雨有阳光
每一步都算数 每道疤都是奖赏
那些说再见的人 教会我坚强
那些回不去的路 都开满了花香

[Bridge]
如果青春回头望 我想对它讲
别怕慢一点 别急着变成大人模样
你看那条老街 梧桐还在路旁

[Chorus]
走过的路 有风有雨有阳光
每一步都算数 每道疤都是奖赏
那些爱过我的人 让我学会原谅
那些正在走的路 依然值得歌唱

[Outro]
慢慢走 别回头 前面还有光""",
    "17-01": """[Intro]
(音乐盒叮咚)

[Verse 1]
小小一朵云 住在山那边
听见月亮说 今晚有点饿
它把星星 一颗一颗数着
踮起脚尖 飘过小河

[Chorus]
云朵找月亮 穿过彩虹桥
飘过钟楼 飘过睡着的小镇
云朵找月亮 月亮笑眯眯
伸出手来说 我一直在这里

[Verse 2]
它又变成一只小白兔
跳进池塘 洗了洗脚丫
月亮轻轻 落在云朵身旁
把银色的光 洒满小屋

[Chorus]
云朵找月亮 穿过彩虹桥
飘过钟楼 飘过睡着的小镇
云朵找月亮 月亮笑眯眯
伸出手来说 我一直在这里

[Outro]
晚安 云朵 晚安 月亮""",
    "18-01": """[Hook]
叮咚 新品来报到
好物上架 手快的人先挑
今天下单 明天就微笑
点亮生活 每一秒

[Hook]
叮咚 新品来报到
好物上架 手快的人先挑
品质好价 一个都不少
现在就把快乐打包

[Outro]
上新啦！""",
}

# ----------------------------------------------------------------------------------------- S0 data
DATA = {
    "1-01": {
        "title": "甜系流行情歌·夏夜告白",
        "bpm": 96, "keyscale": "G major", "duration_requested_s": 120.0, "seed": 2026122901,
        "structure": ["Intro", "Verse 1", "Pre-Chorus", "Chorus", "Verse 2", "Chorus", "Bridge", "Chorus", "Outro"],
        "brief": {
            "style": "Sweet Mandarin pop love song, bright summery pop with light electro-pop sparkle",
            "mood": "sweet, romantic, breezy, youthful, shy but excited",
            "vocal_details": "young female lead vocal, clear sweet light timbre, soft breathy intimacy in verses, lifted airy chorus with light doubled harmonies, natural vibrato, Mandarin Chinese lyrics",
            "instrumentation": "clean electric guitar arpeggios, warm plucked synth pad, soft round bass, light acoustic-electronic pop drums with crisp claps and shakers, glockenspiel sparkles, subtle Rhodes chords",
            "arrangement": "short gentle intro with summer-night ambience and guitar arpeggio; Verse 1 intimate with guitar, bass and soft kick; Pre-Chorus adds rising pad and tighter hats; Chorus opens with full pop drums, bass groove, sparkling glockenspiel and a catchy vocal harmony hook; Verse 2 fuller with Rhodes and light percussion; second Chorus adds synth answer phrases; Bridge drops to half-time with warm pad and piano; final Chorus big with layered harmonies and bright countermelody; short sweet Outro on guitar and a whispered vocal tag",
            "production": "modern glossy Mandarin pop mix, warm low end, crisp airy highs, wide stereo chorus, intimate vocal reverb with light delay, polished radio-ready master",
            "avoid": "no rap, no heavy distortion, no rock guitars, no EDM drops, no sad or dark tone",
        },
        "mv_direction": {
            "concept": "夏夜城市告白：女孩下班后穿过便利店与梧桐街灯，在河堤与男孩相遇，夜色渐深，烟花与星光下说出藏了一整个夏天的心事。",
            "scenes": ["夏日傍晚街角便利店", "梧桐街道与路灯", "天桥远景与城市晚霞", "河堤步道与倒影", "烟花下的告白", "歌手演唱穿插镜头"],
            "palette": "粉蓝暮色 + 暖橘霓虹 + 汽水色高光",
            "style": "明亮清透的青春胶片感，柔和逆光、浅景深、轻微胶片颗粒",
            "characters": "女主 22 岁清纯甜美（白衬衫/淡黄吊带裙，黑长直）；男主 24 岁干净阳光（白T+浅色衬衫）",
        },
    },
    "4-01": {
        "title": "城市民谣·走过的路",
        "bpm": 84, "keyscale": "D major", "duration_requested_s": 120.0, "seed": 2026122902,
        "structure": ["Verse 1", "Chorus", "Verse 2", "Chorus", "Bridge", "Chorus", "Outro"],
        "brief": {
            "style": "Chinese city folk singer-songwriter ballad, gentle acoustic folk",
            "mood": "nostalgic, warm, reflective, slightly wistful, ultimately hopeful",
            "vocal_details": "warm young adult male lead vocal, slightly husky folksy timbre, natural storytelling delivery, subtle breathiness, Mandarin Chinese lyrics",
            "instrumentation": "fingerpicked steel-string acoustic guitar lead, second acoustic guitar strumming, upright bass, soft brushed snare and shaker, harmonica answers in intro and bridge, warm organ pad, light tambourine in choruses",
            "arrangement": "solo acoustic guitar intro with a short harmonica melody; Verse 1 voice and fingerpicked guitar; Chorus opens with strummed guitar, upright bass, brushed drums and light tambourine; Verse 2 adds warm organ pad; Chorus 2 fuller; Bridge features acoustic guitar solo with harmonica; final Chorus with double-tracked vocal and warm string pad; gentle Outro on fingerpicked guitar",
            "production": "intimate acoustic folk mix, natural room reverb, warm analog tone, vocal forward, realistic organic instruments, uncluttered arrangement",
            "avoid": "no drum machine, no autotune, no rap, no electronic synths, no heavy compression, no rock distortion",
        },
        "mv_direction": {
            "concept": "城市民谣回忆之旅：男主角背着旧木吉他，走过老车站、梧桐老街、天桥、河堤与老校门，一路回望自己走过的路，穿插演唱镜头。",
            "scenes": ["老火车站月台", "梧桐老街与修鞋摊", "城市天桥与车流", "黄昏河堤", "老校门与旧照片", "歌手路边弹唱"],
            "palette": "暖棕、麦色、黄昏金与旧胶片绿",
            "style": "复古 35mm 胶片质感，柔和逆光、轻微颗粒、街头纪实",
            "characters": "男主 26 岁温和沉静（旧牛仔外套、白T、帆布包，背木吉他）",
        },
    },
    "17-01": {
        "title": "儿歌·云朵找月亮",
        "bpm": 96, "keyscale": "C major", "duration_requested_s": 60.0, "seed": 2026122903,
        "structure": ["Intro", "Verse 1", "Chorus", "Verse 2", "Chorus", "Outro"],
        "brief": {
            "style": "Chinese children's nursery-rhyme pop song, bright and playful",
            "mood": "childlike, whimsical, sweet, curious, warm",
            "vocal_details": "clear sweet young female lead vocal with a gentle childlike tone, joined by a small group of children singing along on the chorus, cheerful simple articulation, Mandarin Chinese lyrics",
            "instrumentation": "music box and glockenspiel melody, ukulele and light acoustic guitar, bouncy pizzicato strings, soft round bass, light shakers and woodblock percussion, cute synth bells, xylophone",
            "arrangement": "music-box intro with soft woodblock groove; Verse 1 in a simple bouncy lullaby rhythm with ukulele, glockenspiel and soft bass; Chorus adds children's call-and-response group vocals, shakers and pizzicato strings; short xylophone interlude; Verse 2 with light synth bells; final Chorus with full cute instrumentation and children's chorus; short music-box Outro",
            "production": "clean bright children's music production, warm friendly mix, clear vocal, gentle dynamics, no harsh sounds",
            "avoid": "no rap, no rock, no scary low bass, no electronic club beat, no adult romance",
        },
        "mv_direction": {
            "concept": "绘本动画：一朵软软的小白云在夜空飘着找月亮，经过彩虹桥、钟楼、睡着的小镇和星星池塘，最后月亮弯下腰来和它牵手，把银光照进小屋。",
            "scenes": ["云朵从山那边升起", "彩虹桥", "钟楼与睡着的小镇", "星星池塘和小白兔", "月亮牵起云朵", "月光洒满小屋"],
            "palette": "粉彩奶粉、雾蓝、淡紫与暖黄月光",
            "style": "圆润可爱的儿童绘本插画风，水彩/蜡笔质感、柔和边缘、温暖发光",
        },
    },
    "18-01": {
        "title": "电商广告 Hook·新品上架",
        "bpm": 120, "keyscale": "F major", "duration_requested_s": 28.0, "seed": 2026122904,
        "structure": ["Intro hit", "Hook 1", "Breakdown riser", "Hook 2", "Button ending"],
        "brief": {
            "style": "Upbeat Chinese e-commerce advertising jingle and hook, bright dance-pop with future-bass-pop sparkle",
            "mood": "energetic, cheerful, fresh, confident, instantly catchy",
            "vocal_details": "young bright female lead vocal, crisp bubbly pop delivery with a confident smiley tone, short catchy hook sung twice, light group answer vocal on the second hook, Mandarin Chinese lyrics",
            "instrumentation": "punchy electronic pop drums with claps and snaps, bouncy synth bass, bright plucky synth hook, marimba and bell sparkles, risers and whoosh transitions, cheerful brass stabs, crisp percussion",
            "arrangement": "very short riser and drum-hit intro; Hook 1 sung over a bouncy dance-pop beat with pluck hook and snaps; tiny two-bar breakdown with riser; Hook 2 repeats with fuller drums, answer chorus and brass stabs; crisp button ending on the final hit",
            "production": "modern glossy social-commerce jingle mix, loud clear vocal, bright punchy pop master, clean sparkle, hook lands within the first second",
            "avoid": "no long intro, no slow tempo, no sadness, no rock, no heavy distorted bass",
        },
        "mv_direction": {
            "concept": "新品上架广告：明亮粉橘色棚拍，女生手持新品在彩色几何布景中旋转展示，快切产品特写、开箱、彩带与水花、价格牌和点击下单的动效贴纸。",
            "scenes": ["彩色几何棚拍主视觉", "新品旋涡展示", "开箱特写", "彩带与水花", "界面贴纸“新品上架”", "结尾 Logo 按钮"],
            "palette": "珊瑚粉、活力橙、柠檬黄、奶油白，高饱和明快",
            "style": "干净商业棚拍灯光，动态图形贴纸与快节奏卡点，16:9 主片并预留 9:16 可裁切",
            "characters": "女主 22 岁元气甜美（亮色短上衣，高马尾），新品为无品牌的磨砂渐变保温杯与香薰小家电道具",
        },
    },
    "6-04": {
        "title": "Lo-fi Hip-Hop·深夜书桌",
        "bpm": 78, "keyscale": "F major", "duration_requested_s": 120.0, "seed": 2026122905, "loop": True,
        "structure": ["Vinyl fade-in", "A: Rhodes + beat", "B: guitar accents", "Filtered breakdown", "A' full groove", "Loop fade"],
        "brief": {
            "style": "Lo-fi hip-hop, chillhop instrumental beat",
            "mood": "calm, cozy, sleepy, nostalgic, late-night study",
            "vocal_details": "Instrumental only, no vocals, no singing, no lyrics, no rap",
            "instrumentation": "mellow Rhodes electric piano chords, dusty vinyl crackle, warm round sub bass, laid-back boom-bap drums with soft swing, brushed snare rim, muted clean guitar licks, subtle tape wow and flutter",
            "arrangement": "vinyl crackle and Rhodes chord loop fade in; relaxed drum groove enters after two bars; A section with Rhodes chords, bass and drums; B section adds soft guitar accents; short breakdown with filtered drums and vinyl sweep; return to full groove; minimal steady changes that loop seamlessly; no dramatic build",
            "production": "warm dusty lo-fi mix, low-pass filtered highs, soft tape saturation, vinyl noise, lazy swung drums, intimate bedroom-headphone atmosphere",
            "avoid": "no vocals, no singing, no lyrics, no rap, no bright harsh highs, no EDM, no sudden loud drops",
        },
        "mv_direction": {
            "concept": "深夜书桌雨窗：暖黄台灯下摊开的笔记本与热咖啡，窗外霓虹被雨水晕开，黑胶机缓缓转动，猫在桌角打盹，雨巷街灯空镜。",
            "scenes": ["雨夜窗边书桌全景", "台灯与摊开的笔记", "黑胶唱机特写", "咖啡热气", "窗上雨滴与霓虹散景", "桌角打盹的猫", "雨巷路灯空镜"],
            "palette": "暖琥珀台灯色 + 墨蓝雨夜 + 霓虹散景",
            "style": "细腻插画与写实结合的 lo-fi 动画质感，轻微胶片颗粒、缓慢镜头漂移",
        },
    },
    "11-01": {
        "title": "House·午夜舞池",
        "bpm": 124, "keyscale": "A minor", "duration_requested_s": 120.0, "seed": 2026122906, "loop": True,
        "structure": ["Filtered intro", "Groove + bass", "Piano stab hook drop", "Breakdown + riser", "Main drop", "Percussion break", "DJ loop outro"],
        "brief": {
            "style": "Classic vocal-free house music, four-on-the-floor club house",
            "mood": "energetic, euphoric, hypnotic, confident, midnight dancefloor",
            "vocal_details": "Instrumental only, no vocals, no singing, no lyrics, no rap",
            "instrumentation": "punchy four-on-the-floor kick, off-beat open hi-hat, tight claps and shakers, rubbery synth bassline, plucky piano stab chords, filtered warm chord pads, risers and white-noise sweeps, cowbell accents",
            "arrangement": "sparse filtered intro with pad; kick and bass enter with steady groove; piano stab hook drops at sixteen bars; breakdown with filtered pads, riser and snare roll; main drop returns with full drums, bass and piano stabs; second break with percussive fills; steady club DJ loop outro on the groove",
            "production": "tight modern club house mix, heavy but clean kick, wide stereo synths, bright open hats, deep controlled bass, club PA punch",
            "avoid": "no vocals, no singing, no lyrics, no rap, no dubstep wobble, no trance supersaw lead dominance, no sudden silence",
        },
        "mv_direction": {
            "concept": "午夜舞池：霓虹灯球旋转，紫红与青蓝激光扫过舞池，人群剪影随四拍节奏起伏，DJ 推子与黑胶特写，镜面地板反射流动的光。",
            "scenes": ["霓虹灯球与光束", "舞池人群剪影", "DJ 台与推子特写", "镜面地板反光", "彩带与烟雾", "慢动作旋转独舞"],
            "palette": "紫红、青蓝、镭射银，高对比夜店灯光",
            "style": "赛博夜店灯光、频闪与烟雾、慢动作与快切交替，时尚广告级摄影",
        },
    },
    "12-01": {
        "title": "Synthwave·霓虹公路",
        "bpm": 104, "keyscale": "E minor", "duration_requested_s": 120.0, "seed": 2026122907, "loop": True,
        "structure": ["Pad arpeggio intro", "Drum machine + bass", "Main synth lead theme", "B: octave arps + toms", "Filtered breakdown", "Full main theme", "Loop outro groove"],
        "brief": {
            "style": "Retro 1980s synthwave, outrun electronic instrumental",
            "mood": "nostalgic, futuristic, cinematic, driving, neon night",
            "vocal_details": "Instrumental only, no vocals, no singing, no lyrics, no rap",
            "instrumentation": "analog synth bass arpeggio, gated-reverb snare, punchy 80s drum machine kick, glossy Juno-style pad chords, bright saw-wave lead melody, bell pluck arpeggios, tom fills",
            "arrangement": "intro with shimmering pad and filtered arpeggio; drum machine and bass arpeggio enter; main synth lead melody soars after eight bars; B section adds octave arpeggios and tom fills; short filtered breakdown with pad and reverse cymbal; full main theme returns with layered saw lead and gated snare; loop-friendly outro groove",
            "production": "glossy retro 80s mix, gated-reverb snare, wide chorus pads, tape saturation, analog warmth, cinematic neon night-drive atmosphere",
            "avoid": "no vocals, no singing, no lyrics, no rap, no modern dubstep, no acoustic drums, no harsh noise",
        },
        "mv_direction": {
            "concept": "霓虹公路夜行：80 年代跑车沿笔直公路驶向落日网格地平线，棕榈树与霓虹路牌向后掠过，磁带卡座与后视镜反光穿插。",
            "scenes": ["跑车驶向落日地平线", "网格山脉与紫红夕阳", "棕榈树剪影与霓虹路牌", "车内磁带卡座与仪表盘", "后视镜里的霓虹灯带", "远景激光公路"],
            "palette": "紫红夕阳、霓虹青、热粉与深蓝",
            "style": "80 年代复古未来主义 outrun 美学，CRT 扫描线、轻微色差、合成波插画与实拍感结合",
        },
    },
    "13-01": {
        "title": "国风仙侠·御剑凌霄",
        "bpm": 92, "keyscale": "D minor", "duration_requested_s": 120.0, "seed": 2026122908,
        "structure": ["Wind + guzheng intro", "Dizi theme over strings", "Pipa + erhu main theme", "Big drums build", "Soaring climax", "Xiao ethereal bridge", "Final heroic climax", "Guzheng + wind ending"],
        "brief": {
            "style": "Chinese guofeng xianxia orchestral epic, traditional Chinese instruments with modern cinematic production",
            "mood": "epic, ethereal, heroic, mystical, soaring",
            "vocal_details": "Instrumental only, no vocals, no singing, no lyrics, no rap",
            "instrumentation": "guzheng runs and glissando, dizi and xiao bamboo flute melody, erhu solo lines, pipa tremolo, Chinese dagu and tanggu drums, deep taiko hits, orchestral strings pad, choir 'ah' pad, bells and chimes, deep sub bass rumble",
            "arrangement": "intro with mountain wind and guzheng harmonics; dizi melody over a string pad; pipa and mid strings enter; erhu sings the main theme; big Chinese drums and taiko build into a soaring orchestral climax with guzheng cascades and choir; short ethereal bridge with xiao solo and bells; final heroic climax returns with full percussion and strings; ending on guzheng glissando and wind",
            "production": "cinematic hybrid orchestral mix, wide soundstage, deep sub, crisp plucked instruments, soaring strings, epic hall reverb",
            "avoid": "no vocals, no singing, no lyrics, no rap, no western electric guitar solo, no EDM club beat",
        },
        "mv_direction": {
            "concept": "仙侠奇幻：白衣剑客御剑穿过云海与青峰瀑布，掠过浮空仙岛和古亭，巨剑拖着流光尾迹，仙鹤成群飞过，落日为云海镀金。",
            "scenes": ["云海日出与远山", "白衣剑客御剑飞行", "青峰瀑布与古亭", "浮空仙岛与虹桥", "仙鹤群飞", "剑光冲霄与落日"],
            "palette": "青黛、月白、鎏金与云海暖橙",
            "style": "电影感国风仙侠概念艺术，流体云海、体积光、衣袂与剑光动态",
        },
    },
    "19-01": {
        "title": "雨夜书房·Lo-fi 学习",
        "bpm": 72, "keyscale": "F major", "duration_requested_s": 120.0, "seed": 2026122909, "loop": True,
        "structure": ["Rain + felt piano intro", "A: soft beat + piano", "B: pad + guitar harmonic", "Rain + piano breakdown", "A' soft groove", "Rain fade loop"],
        "brief": {
            "style": "Rainy-night study lo-fi beat, ambient lo-fi hip-hop with soft piano",
            "mood": "calm, focused, cozy, quiet, rainy midnight",
            "vocal_details": "Instrumental only, no vocals, no singing, no lyrics, no rap",
            "instrumentation": "soft felt piano melody, warm vinyl crackle, gentle rain-on-window ambience, soft kick and rimshot lo-fi drums, mellow upright bass, subtle warm pad, distant soft thunder",
            "arrangement": "rain ambience and felt piano intro; soft lo-fi beat enters with upright bass; A section piano melody with rain and drums; B section adds warm pad and sparse guitar harmonics; gentle breakdown with rain and piano only; soft groove returns; fade back into rain for a seamless loop",
            "production": "soft warm lo-fi mix, rain ambience blended tastefully, gentle compression, cozy study atmosphere, non-distracting, no vocals",
            "avoid": "no vocals, no singing, no lyrics, no rap, no loud drums, no harsh highs, no sudden jumpscare",
        },
        "mv_direction": {
            "concept": "雨夜书房：暖黄台灯下翻开的书页与钢笔，窗上雨滴缓缓滑落，窗外街灯被雨晕开，热茶冒着白气，书架小灯安静亮着。",
            "scenes": ["雨夜书房全景", "台灯与翻开的书页", "钢笔在纸上写字", "窗上雨滴与街灯散景", "热茶蒸汽", "书架与暖灯", "窗外湿漉漉的巷子"],
            "palette": "暖黄灯光、墨蓝夜色、木棕与雨雾灰",
            "style": "安静治愈的细腻插画/写实混合风，柔和景深、慢镜头、雨丝与蒸汽细节",
        },
    },
    "20-01": {
        "title": "像素冒险·启程",
        "bpm": 140, "keyscale": "C major", "duration_requested_s": 72.0, "seed": 2026122910, "loop": True,
        "structure": ["Fanfare intro", "A: main chiptune melody", "B: arpeggio countermelody", "A' octave lead", "Minor bridge", "A'' triumphant return", "Loop-friendly end"],
        "brief": {
            "style": "8-bit chiptune adventure game music, upbeat pixel RPG overworld theme",
            "mood": "hopeful, adventurous, cheerful, playful, energetic",
            "vocal_details": "Instrumental only, no vocals, no singing, no lyrics, no rap",
            "instrumentation": "square-wave lead melody, pulse-wave arpeggio harmony, triangle-wave bass, noise-channel snare and hi-hat, classic NES-style drums, 8-bit fanfare stabs",
            "arrangement": "short fanfare intro; main chiptune melody A with square lead, triangle bass and noise drums; B section with arpeggio countermelody; A repeats with added octave lead; bridge in the relative minor with marching pulse bass; triumphant return of A; crisp loop-friendly end",
            "production": "authentic 8-bit chiptune mix, crisp but not harsh, bright melody, punchy noise percussion, slightly nostalgic game-console warmth, clear separation of channels",
            "avoid": "no vocals, no singing, no lyrics, no modern EDM synths, no orchestra, no guitars, no harsh distortion",
        },
        "mv_direction": {
            "concept": "像素冒险启程：16-bit 像素小勇者背起小剑走出村庄，穿过晨光田野、风车与石桥、森林入口，遥望远方城堡与飞鸟，屏幕浮现 START。",
            "scenes": ["像素小村庄清晨", "小勇者推门出发", "晨光麦田与风车", "石桥与溪流", "森林入口路标", "远山城堡与飞鸟", "像素 HUD 与 START"],
            "palette": "明快草绿、天蓝、麦金与像素暖橙",
            "style": "16-bit 像素游戏画面，HUD 血条与对话框，轻微 CRT 扫描线，横版卷轴",
        },
    },
}


def compile_prompts(theme):
    b = theme["brief"]
    vocal = theme["vocal"]
    dur = theme["duration_requested_s"]
    bpm, key = theme["bpm"], theme["keyscale"]
    lang_name = LANG_NAME.get(theme["language"], theme["language"])
    vd = b["vocal_details"] if vocal else "Instrumental only — no vocals, no singing, no lyrics, no rap"
    prompt_master = (
        f"{b['style']}. Mood: {b['mood']}. {bpm} BPM, {key}, 4/4 time, target length {int(dur)} seconds, language: {lang_name if vocal else 'none (instrumental)'}. "
        f"Vocal: {vd}. Instrumentation: {b['instrumentation']}. Arrangement: {b['arrangement']}. Production: {b['production']}. Avoid: {b['avoid']}."
    )
    # ace-step-1-5-xl-turbo — ACE-Step 1.5：tags 字段为逗号标签流；BPM/调/语言/时长由节点参数给出
    prompt_ace_step = (f"{b['style']}, {b['mood']}, {bpm} BPM, {key}, 4/4, "
          f"{'Lead vocal: ' + b['vocal_details'] if vocal else 'instrumental, no vocals'}, "
          f"Instruments: {b['instrumentation']}, Arrangement: {b['arrangement']}, Production: {b['production']}, Avoid: {b['avoid']}")
    # minimax-music-3 — MiniMax Music 3：Global Metadata → Vocal Details → Arrangement 三段式 caption
    prompt_minimax = (f"Global Metadata: {b['style']}. Mood: {b['mood']}. {bpm} BPM, {key}, 4/4. Target length {int(dur)} seconds.\n"
          f"Vocal Details: {('Lead vocal: ' + b['vocal_details'] + '. Language: ' + lang_name) if vocal else 'Instrumental only, no vocals, no lyrics.'}\n"
          f"Arrangement: Instrumentation: {b['instrumentation']}. Structure: {b['arrangement']}. Production: {b['production']}. Avoid: {b['avoid']}.")
    # ace-music-v1-flash — ACE Music V1 Flash：整段 caption，语言写在 caption 里
    prompt_ace_music = (f"{b['style']}, {b['mood']}, {bpm} BPM, 4/4, {key}. {'Vocals in ' + lang_name + '.' if vocal else 'Instrumental.'}\n"
          f"{('Vocal: ' + b['vocal_details'] + '.') if vocal else 'No vocals, no singing, no lyrics.'}\n"
          f"Instrumentation: {b['instrumentation']}.\nStructure: {b['arrangement']}.\nProduction: {b['production']}. Avoid: {b['avoid']}.")
    # stable-audio-3-medium-base — Stable Audio 3 Medium Base：只写器乐，内嵌 BPM/编制（人声主题不使用）
    prompt_stable = (f"Instrumental, no vocals, no singing, no lyrics, no rap. {b['style']}, {b['mood']}. {bpm} BPM, {key}, 4/4, {int(dur)} seconds. "
          f"{b['instrumentation']}. {b['arrangement']}. {b['production']}.")
    return {"master": prompt_master, "ace-step-1-5-xl-turbo": prompt_ace_step, "minimax-music-3": prompt_minimax, "ace-music-v1-flash": prompt_ace_music, "stable-audio-3-medium-base": prompt_stable}


def main():
    assert len(BATCH01) == 10
    for tid in BATCH01:
        tx = TAX_BY_ID[tid]
        d = DATA[tid]
        vocal = tx["vocal"]
        models = tx["models"]
        root = sc.STUDIO / "themes" / tx["category_slug"] / tid
        (root / "lyrics").mkdir(parents=True, exist_ok=True)
        (root / "prompts").mkdir(parents=True, exist_ok=True)
        theme = {
            "theme_id": tid, "name": tx["name"], "title": d["title"], "category_id": tx["category_id"],
            "category_name": tx["category_name"], "category_slug": tx["category_slug"], "batch": 1,
            "vocal": vocal, "vocal_type": tx["vocal_type"], "vocal_desc": tx["vocal_desc"],
            "language": tx["tags"]["spec"]["language"], "language_name": LANG_NAME.get(tx["tags"]["spec"]["language"], "none"),
            "bpm": d["bpm"], "keyscale": d["keyscale"], "timesignature": "4",
            "duration_requested_s": d["duration_requested_s"], "loop": bool(d.get("loop", False)),
            "seed": int(d["seed"]), "models": models, "tracks_expected": len(models),
            "structure": d["structure"], "lyrics_file": "lyrics/lyrics.txt" if vocal else None,
            "brief": d["brief"], "prompt_master": None, "mv_direction": d["mv_direction"],
            "tags": tx["tags"],
            "status": "s0_ready", "created": sc.now_iso(),
        }
        prompts = compile_prompts(theme)
        theme["prompt_master"] = prompts["master"]
        if vocal:
            lyr = LYRICS[tid].strip() + "\n"
            (root / "lyrics" / "lyrics.txt").write_text(lyr, encoding="utf-8")
            theme["lyrics_chars"] = len(re.sub(r"\s", "", lyr))
            theme["lyrics_sha256_note"] = "原创歌词，未使用现成歌曲/歌手名/版权旋律"
        sc.save_json(root / "theme.json", theme)
        # prompts
        (root / "prompts" / "master.md").write_text(
            f"# {tid} {d['title']} — Master Brief\n\n- 形态：{'人声' if vocal else '器乐'}（{tx['vocal_type']}）；模型：{' / '.join(models)}\n- BPM：{d['bpm']}；调性：{d['keyscale']}；拍号 4/4；目标时长 {d['duration_requested_s']} s；seed {d['seed']}\n- 曲式：{' → '.join(d['structure'])}\n\n## prompt_master（同一 master brief，所有模型共用）\n\n{theme['prompt_master']}\n\n## 编译原则\n只为各模型入口的参数结构做语法适配（ace-step-1-5-xl-turbo 标签流 / minimax-music-3 三段式 caption / ace-music-v1-flash 整段 caption / stable-audio-3-medium-base 器乐短提示），不增删语义、不给任何模型单独加料。\n", encoding="utf-8")
        for m in ["ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash", "stable-audio-3-medium-base"]:
            txt = prompts[m]
            (root / "prompts" / f"{m}.txt").write_text(txt + "\n", encoding="utf-8")
        print(tid, "OK", tx["category_slug"], "models", models, "prompt_master", len(prompts["master"]), "chars")
    print("SEED BATCH01 DONE")


if __name__ == "__main__":
    main()