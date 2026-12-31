# -*- coding: utf-8 -*-
"""
build_taxonomy.py — 从《AI音乐工坊与教学管线总规划-v2.md》解析 22 大类 × 10 = 220 主题，
生成机器可读的：
  taxonomy/categories.json
  taxonomy/themes.json
  taxonomy/tag-vocabulary.json
  batches/plan.json      (22 批 × 10 主题，第 1 批固定为混合试点，其余 210 个按主题池顺序滚动抽取)
用法:
  python build_taxonomy.py [--plan-md <path>]
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

STUDIO = Path(__file__).resolve().parent.parent
PROJ = STUDIO.parent
DEFAULT_PLAN = PROJ / "AI音乐工坊与教学管线总规划-v2.md"

BATCH01 = ["1-01", "4-01", "17-01", "18-01", "6-04", "11-01", "12-01", "13-01", "19-01", "20-01"]

# ----------------------------------------------------------------------------- vocabulary
VOCAB = {
    "dimensions": [
        {"key": "purpose", "name": "用途/场景", "question": "我要做什么用"},
        {"key": "style", "name": "音乐风格", "question": "我要什么风格"},
        {"key": "region", "name": "地域/文化/语言", "question": "我要哪里的味道"},
        {"key": "form", "name": "形态/编制", "question": "我要什么形式"},
        {"key": "mood", "name": "情绪/氛围", "question": "我要什么感觉"},
        {"key": "mv_scene", "name": "MV/画面场景", "question": "配什么画面"},
        {"key": "spec", "name": "规格", "question": "多长、多快、要不要人声"},
    ],
    "purpose": ["成歌发歌", "短视频", "Vlog", "直播", "播客", "广告营销", "品牌企业", "影视动画", "游戏电竞",
                "儿童教育", "商业空间", "学习办公", "睡眠疗愈", "运动健身", "舞蹈秀场", "节庆仪式", "文旅非遗",
                "车载", "纯欣赏"],
    "style": ["流行", "抒情", "Dance-Pop", "Synth-Pop", "偶像", "力量抒情", "独立流行", "摇滚流行", "香颂", "Latin Pop",
              "摇滚", "独立摇滚", "朋克", "后摇", "数学摇滚", "前卫摇滚", "金属", "力量金属", "金属核", "自赏", "梦幻噪声",
              "民谣", "乡村", "蓝草", "斯拉夫", "原声吉他", "器乐小品", "R&B", "Soul", "新灵魂乐", "Funk", "Disco",
              "Motown", "爵士放克", "City Pop", "蓝调", "Quiet Storm", "Hip-Hop", "Boom Bap", "Trap", "Drill",
              "Lo-fi Hip-Hop", "Jazz Rap", "说唱", "旋律说唱", "Freestyle Beat", "爵士", "摇摆大乐队", "冷爵士",
              "波普爵士", "爵士钢琴", "融合爵士", "平滑爵士", "拉格泰姆", "波萨诺瓦", "吉普赛爵士", "古典", "交响",
              "管弦", "室内乐", "钢琴独奏", "弦乐四重奏", "大提琴", "钢琴", "巴洛克", "合唱", "圣歌", "歌剧", "美声",
              "圆舞曲", "长笛", "竖琴", "史诗", "预告片配乐", "悬疑", "惊悚", "影视配乐", "轻喜剧", "纪录片配乐",
              "动画配乐", "黑色电影", "西部片配乐", "历史配乐", "科幻", "太空氛围", "音乐剧", "歌舞厅", "秀场", "电子",
              "芭蕾", "现代舞配乐", "街舞", "探戈", "拉丁", "马戏团", "奇幻", "啦啦操", "流行电子", "House",
              "Deep House", "Tech House", "Techno", "Trance", "Dubstep", "Drum & Bass", "Future Bass", "Hardstyle",
              "Festival EDM", "EDM", "Synthwave", "Cyberpunk", "Ambient", "Downtempo", "Chillout", "Vaporwave",
              "Drone", "Glitch", "IDM", "Chiptune", "8-bit", "Neo-Classical", "国风", "仙侠", "武侠", "古风", "西域",
              "唐风", "戏曲", "民乐", "古琴", "战鼓", "J-Pop", "J-Rock", "动漫燃曲", "K-Pop", "K-Ballad", "K-Hiphop",
              "泰式流行", "越南流行", "凯尔特", "北欧", "民歌", "弗拉门戈", "前卫电子", "铜管", "巴尔干", "地中海",
              "约德尔", "手风琴", "Afrobeat", "Amapiano", "Highlife", "Reggaeton", "Salsa", "Samba",
              "阿拉伯/中东", "Bollywood", "儿歌", "摇篮曲", "故事配乐", "氛围", "电商广告Hook", "科技感电子", "品牌配乐",
              "美食配乐", "轻快电子", "轻音乐", "电子舞曲", "轻电子", "法式小调", "游戏配乐", "和风", "号角", "恐怖配乐",
              "竞速配乐", "Vlog配乐", "片头配乐", "播客配乐", "电台配乐", "温暖配乐", "提示音配乐", "节庆", "圣诞歌曲",
              "万圣节配乐", "婚礼管弦", "体育配乐"],
    "region": ["华语/普通话", "华语/粤语", "华语/闽南语", "日本", "韩国", "泰国", "越南", "印尼/马来", "印度/南亚",
               "阿拉伯/中东", "土耳其", "凯尔特", "北欧", "欧洲", "法国", "意大利", "西班牙", "德国", "巴尔干", "希腊",
               "俄罗斯", "阿尔卑斯", "北美", "英国", "拉丁美洲", "巴西", "加勒比", "西非", "南非", "东非", "全球/无地域"],
    "form": ["完整人声歌曲", "男女对唱", "合唱", "器乐独奏", "室内乐/管弦", "影视配乐", "场景循环 BGM",
             "15–30 s 广告 Hook/Jingle", "儿歌/童谣", "游戏 loop/stinger", "片头/转场", "环境氛围/音效", "纯器乐曲"],
    "mood": ["治愈", "温暖", "浪漫", "甜蜜", "孤独", "悲伤", "思念", "怀旧", "希望", "励志", "燃", "热血", "紧张",
             "悬疑", "惊悚", "黑暗", "史诗", "庄严", "神秘", "空灵", "平静", "放松", "俏皮", "童趣", "喜庆", "自由",
             "都市", "未来", "复古"],
    "mv_scene": ["剧情叙事", "歌手演唱", "乐队现场", "歌词版", "舞蹈", "旅行风光", "城市街拍", "国风古装", "仙侠奇幻",
                 "动画绘本", "产品广告", "品牌大片", "美食", "游戏画面", "自然纪录", "抽象视觉", "婚礼纪念", "节庆活动",
                 "Vlog 拼接", "赛博夜景", "复古胶片"],
    "spec": {
        "duration": ["15-30s", "60-90s", "1-2min", "2-3min"],
        "loop": ["可循环", "一次性"],
        "bpm_bin": ["<60", "60-80", "80-100", "100-120", "120-140", "140+"],
        "language": ["zh", "yue", "en", "ja", "ko", "th", "vi", "id", "ms", "hi", "ar", "fr", "es", "it", "de", "el", "ru", "pt", "unknown"],
        "vocal_type": ["女声", "男声", "对唱", "合唱", "童声", "团体", "美声", "戏腔", "器乐"],
    },
}

# ----------------------------------------------------------------------------- category defaults
CATS = {
    "01": dict(slug="01-mandarin-pop", name_en="Mandarin Pop Vocals", style=["流行", "抒情"], region=["华语/普通话"],
               purpose=["成歌发歌", "短视频"], form="完整人声歌曲", mood=["温暖", "都市"], mv=["剧情叙事", "歌手演唱"],
               bpm=92, dur=150, lang="zh", vocal="女声",
               desc="华语普通话流行人声，覆盖甜歌、失恋抒情、校园、粤语/闽南语、对唱、国风戏腔、治愈合唱。"),
    "02": dict(slug="02-global-pop", name_en="Western & Global Pop Vocals", style=["流行"], region=["北美"],
               purpose=["成歌发歌", "短视频"], form="完整人声歌曲", mood=["温暖", "自由"], mv=["歌手演唱", "旅行风光"],
               bpm=112, dur=150, lang="en", vocal="女声",
               desc="欧美与全球流行人声：美式/英伦流行、Dance-Pop、Synth-Pop、偶像团体、力量抒情、法语/西语流行。"),
    "03": dict(slug="03-rock-metal", name_en="Rock / Metal / Alternative", style=["摇滚"], region=["北美"],
               purpose=["纯欣赏", "成歌发歌"], form="完整人声歌曲", mood=["燃", "热血"], mv=["乐队现场", "城市街拍"],
               bpm=138, dur=150, lang="en", vocal="男声",
               desc="摇滚、金属与另类：经典/独立/朋克/后摇/数学/前卫摇滚，重型/力量金属、金属核与自赏。"),
    "04": dict(slug="04-folk-country", name_en="Folk / Country / Singer-Songwriter", style=["民谣"], region=["华语/普通话"],
               purpose=["成歌发歌", "Vlog"], form="完整人声歌曲", mood=["温暖", "怀旧"], mv=["旅行风光", "城市街拍"],
               bpm=88, dur=150, lang="zh", vocal="男声",
               desc="民谣、乡村与唱作：城市/校园/旅行/叙事民谣、美式乡村、蓝草、凯尔特与斯拉夫民谣、原声吉他小品。"),
    "05": dict(slug="05-rnb-soul-funk", name_en="R&B / Soul / Funk / Disco", style=["R&B", "Soul"], region=["北美"],
               purpose=["成歌发歌", "商业空间"], form="完整人声歌曲", mood=["浪漫", "都市"], mv=["歌手演唱", "舞蹈"],
               bpm=100, dur=150, lang="en", vocal="女声",
               desc="R&B、Soul、Funk、Disco：当代/慢板 R&B、新灵魂乐、Funk、Disco、Motown、爵士放克、Quiet Storm。"),
    "06": dict(slug="06-hiphop-urban", name_en="Hip-Hop / Rap / Urban Beats", style=["Hip-Hop", "说唱"], region=["北美"],
               purpose=["成歌发歌", "短视频"], form="完整人声歌曲", mood=["都市", "燃"], mv=["城市街拍", "赛博夜景"],
               bpm=90, dur=120, lang="zh", vocal="男声",
               desc="Hip-Hop 与都市节拍：Boom Bap、Trap、Drill、Jazz Rap、情绪/女声/旋律/国风说唱、Lo-fi Hip-Hop 与 Freestyle Beat。"),
    "07": dict(slug="07-jazz-blues", name_en="Jazz / Blues / Swing", style=["爵士"], region=["北美"],
               purpose=["商业空间", "纯欣赏"], form="纯器乐曲", mood=["放松", "复古"], mv=["城市街拍", "复古胶片"],
               bpm=100, dur=120, lang="en", vocal="男声",
               desc="爵士、蓝调与摇摆：大乐队、冷爵士、波普、钢琴三重奏、融合/平滑爵士、蓝调、拉格泰姆、波萨诺瓦、吉普赛爵士。"),
    "08": dict(slug="08-classical-orchestral", name_en="Classical / Orchestral / Choral / Vocal", style=["古典", "管弦"],
               region=["欧洲"], purpose=["纯欣赏", "影视动画"], form="室内乐/管弦", mood=["庄严", "空灵"],
               mv=["自然纪录", "抽象视觉"], bpm=84, dur=150, lang="en", vocal="合唱",
               desc="古典、管弦、合唱与声乐：交响史诗、室内乐、钢琴独奏、弦乐四重奏、巴洛克、合唱圣歌、歌剧、圆舞曲、长笛竖琴。"),
    "09": dict(slug="09-film-score", name_en="Screen Scoring / Trailers / Drama", style=["影视配乐"],
               region=["全球/无地域"], purpose=["影视动画", "纯欣赏"], form="影视配乐", mood=["史诗", "悬疑"],
               mv=["品牌大片", "动画绘本"], bpm=104, dur=90, lang="unknown", vocal="器乐",
               desc="影视配乐、预告片与戏剧：史诗预告、悬疑惊悚、爱情片、轻喜剧、纪录片、动画冒险、黑色电影、西部片、历史史诗、科幻太空。"),
    "10": dict(slug="10-musical-stage", name_en="Musical Theatre / Stage / Fashion / Dance", style=["音乐剧"],
               region=["北美"], purpose=["纯欣赏", "舞蹈秀场"], form="完整人声歌曲", mood=["浪漫", "燃"],
               mv=["舞蹈", "品牌大片"], bpm=120, dur=120, lang="en", vocal="女声",
               desc="音乐剧、舞台、秀场与舞蹈：音乐剧独唱/对唱、歌舞厅开场、时装秀场电子、芭蕾、现代舞、街舞 Battle、探戈、马戏团、啦啦操。"),
    "11": dict(slug="11-dance-edm", name_en="EDM / Club / Festival", style=["House", "EDM"],
               region=["全球/无地域"], purpose=["运动健身", "舞蹈秀场"], form="场景循环 BGM", mood=["燃", "自由"],
               mv=["舞蹈", "赛博夜景"], bpm=128, dur=120, lang="unknown", vocal="器乐", loop=True,
               desc="电子舞曲、俱乐部与节庆电音：House/Deep/Tech House、Techno、Trance、Dubstep、DnB、Future Bass、Hardstyle、Festival EDM。"),
    "12": dict(slug="12-electronic-ambient", name_en="Electronic Ambient / Synthwave / Chill / Experimental",
               style=["Synthwave", "Ambient"], region=["全球/无地域"], purpose=["纯欣赏", "短视频"], form="场景循环 BGM",
               mood=["未来", "空灵"], mv=["赛博夜景", "抽象视觉"], bpm=100, dur=120, lang="unknown", vocal="器乐",
               desc="电子氛围、Synthwave、Chill 与实验：Synthwave、Cyberpunk、Ambient、Downtempo、Chillout、Vaporwave、Drone、Glitch/IDM、Chiptune、Neo-Classical Electronic。"),
    "13": dict(slug="13-chinese-traditional", name_en="Guofeng / Chinese Traditional / Opera", style=["国风", "民乐"],
               region=["华语/普通话"], purpose=["文旅非遗", "纯欣赏"], form="纯器乐曲", mood=["空灵", "庄严"],
               mv=["国风古装", "仙侠奇幻"], bpm=90, dur=120, lang="zh", vocal="器乐",
               desc="国风、中华传统与戏曲：仙侠、武侠、江南古风、敦煌西域、盛唐宫廷、宋词雅乐、京剧/昆曲元素、民乐合奏、古琴箫、边塞战鼓。"),
    "14": dict(slug="14-east-sea-asia", name_en="East & Southeast Asian Pop", style=["J-Pop"],
               region=["日本"], purpose=["成歌发歌", "短视频"], form="完整人声歌曲", mood=["甜蜜", "希望"],
               mv=["城市街拍", "动画绘本"], bpm=122, dur=150, lang="ja", vocal="女声",
               desc="东亚与东南亚流行：J-Pop、J-Rock、动漫燃曲、City Pop、K-Pop、K-Ballad、K-Hiphop、泰/越/印尼马来流行与民谣。"),
    "15": dict(slug="15-european-ethnic", name_en="European Regional & Folk", style=["凯尔特"], region=["凯尔特"],
               purpose=["纯欣赏", "文旅非遗"], form="纯器乐曲", mood=["自由", "怀旧"], mv=["旅行风光", "城市街拍"],
               bpm=112, dur=120, lang="en", vocal="器乐",
               desc="欧洲地域与民族：凯尔特、北欧民谣、法国香颂、意大利民歌、弗拉门戈、德国电子、巴尔干铜管、希腊、俄罗斯民谣、阿尔卑斯约德尔。"),
    "16": dict(slug="16-world-afro-latin", name_en="African / Latin / Middle East / South Asia & World",
               style=["Afrobeat"], region=["西非"], purpose=["舞蹈秀场", "节庆仪式"], form="纯器乐曲",
               mood=["喜庆", "自由"], mv=["舞蹈", "节庆活动"], bpm=112, dur=120, lang="en", vocal="器乐",
               desc="非洲、拉丁、中东、南亚与世界：Afrobeat、Amapiano、Highlife、Latin Pop、Reggaeton、Salsa、Bossa Nova、Samba、阿拉伯/中东、宝莱坞。"),
    "17": dict(slug="17-kids-family", name_en="Kids / Family / Education", style=["儿歌"], region=["华语/普通话"],
               purpose=["儿童教育"], form="儿歌/童谣", mood=["童趣", "俏皮"], mv=["动画绘本", "节庆活动"],
               bpm=104, dur=60, lang="zh", vocal="童声",
               desc="儿童、亲子与教育：儿歌、摇篮曲、亲子律动、动物儿歌、故事配乐、节日儿歌、英文启蒙、好习惯、自然探索、睡前故事氛围。"),
    "18": dict(slug="18-commercial-brand", name_en="Commercial / Brand / Advertising / Corporate", style=["电商广告Hook"],
               region=["全球/无地域"], purpose=["广告营销", "品牌企业"], form="15–30 s 广告 Hook/Jingle",
               mood=["励志", "未来"], mv=["产品广告", "品牌大片"], bpm=112, dur=30, lang="en", vocal="女声",
               desc="商业、品牌、广告与企业：电商 Hook、科技发布、品牌大片、美食短视频、开箱测评、企业年会、招聘、卖场循环、汽车/美妆广告。"),
    "19": dict(slug="19-lifestyle-bgm", name_en="Lifestyle / Functional / Healing BGM", style=["Lo-fi Hip-Hop", "Ambient"],
               region=["全球/无地域"], purpose=["学习办公", "睡眠疗愈"], form="场景循环 BGM", mood=["平静", "放松"],
               mv=["城市街拍", "抽象视觉"], bpm=78, dur=120, lang="unknown", vocal="器乐", loop=True,
               desc="生活、功能与疗愈 BGM：雨夜书房 Lo-fi、清晨咖啡馆、通勤 City Pop、健身燃脂、冥想助眠、露营篝火、专注编程、阅读、烹饪、瑜伽。"),
    "20": dict(slug="20-game-interactive", name_en="Game / Interactive Audio", style=["游戏配乐"], region=["全球/无地域"],
               purpose=["游戏电竞"], form="游戏 loop/stinger", mood=["热血", "神秘"], mv=["游戏画面"],
               bpm=130, dur=60, lang="unknown", vocal="器乐", loop=True,
               desc="游戏与互动音频：像素冒险、和风主城、Boss 战、秘境探索、抽卡出货、胜利结算、恐怖游戏、竞速游戏、经营模拟、电竞开场。"),
    "21": dict(slug="21-shortform-podcast", name_en="Short Video / Creator / Podcast / Live", style=["Vlog配乐"],
               region=["华语/普通话"], purpose=["短视频", "播客", "直播"], form="片头/转场", mood=["俏皮", "希望"],
               mv=["Vlog 拼接", "产品广告"], bpm=108, dur=30, lang="unknown", vocal="器乐",
               desc="短视频、内容平台、播客与直播：旅行 Vlog、美食制作、知识片头、播客片头、情感口播、直播暖场、好物开箱、运动打卡、年度回顾、教程提示。"),
    "22": dict(slug="22-festival-ritual", name_en="Festivals / Rituals / Life Events / Sports", style=["国风", "节庆"],
               region=["华语/普通话"], purpose=["节庆仪式"], form="完整人声歌曲", mood=["喜庆", "温暖"],
               mv=["节庆活动", "婚礼纪念"], bpm=104, dur=90, lang="zh", vocal="女声",
               desc="节庆、仪式、人生节点与运动活动：春节、元宵、中秋、端午、圣诞、万圣节、婚礼、毕业、生日、马拉松冲线。"),
}

# prefix -> styles ; longest prefix matched from start of title
STYLE_PREFIX = [
    ("甜系流行情歌", ["流行", "抒情"]), ("失恋抒情", ["流行", "抒情"]), ("都市疗伤", ["流行", "抒情"]),
    ("青春校园", ["流行", "校园"]), ("民谣流行", ["民谣", "流行"]), ("粤语流行", ["流行"]),
    ("闽南语抒情", ["抒情", "民谣"]), ("男女对唱", ["流行", "对唱"]), ("国风流行", ["国风", "流行"]),
    ("治愈合唱", ["流行", "合唱"]),
    ("美式流行", ["流行"]), ("英伦抒情", ["流行", "抒情"]), ("Dance-Pop", ["Dance-Pop", "流行"]),
    ("Synth-Pop", ["Synth-Pop", "流行"]), ("青春偶像", ["流行", "偶像"]), ("力量抒情", ["流行", "力量抒情"]),
    ("独立流行", ["独立流行"]), ("摇滚流行", ["摇滚", "流行"]), ("法语香颂流行", ["香颂", "流行"]),
    ("西语流行", ["Latin Pop", "流行"]),
    ("经典摇滚", ["摇滚"]), ("独立摇滚", ["摇滚", "独立摇滚"]), ("朋克摇滚", ["朋克", "摇滚"]), ("后摇", ["后摇"]),
    ("数学摇滚", ["数学摇滚"]), ("前卫摇滚", ["前卫摇滚"]), ("重型金属", ["金属"]), ("力量金属", ["金属", "力量金属"]),
    ("金属核", ["金属", "金属核"]), ("自赏/梦幻噪声", ["自赏", "梦幻噪声"]),
    ("城市民谣", ["民谣"]), ("校园民谣", ["民谣"]), ("旅行民谣", ["民谣"]), ("叙事民谣", ["民谣"]),
    ("美式乡村", ["乡村"]), ("蓝草/班卓", ["乡村", "蓝草"]), ("美式民谣", ["民谣"]), ("凯尔特民谣", ["民谣", "凯尔特"]),
    ("斯拉夫民谣", ["民谣", "斯拉夫"]), ("原声吉他小品", ["原声吉他", "器乐小品"]),
    ("当代 R&B", ["R&B"]), ("新灵魂乐", ["Soul", "新灵魂乐", "R&B"]), ("慢板 R&B", ["R&B"]), ("Funk", ["Funk"]),
    ("Disco", ["Disco"]), ("Motown/Soul", ["Soul", "Motown"]), ("爵士放克", ["爵士放克", "Funk", "爵士"]),
    ("城市流行 R&B", ["R&B", "City Pop"]), ("蓝调灵魂", ["蓝调", "Soul"]), ("Quiet Storm", ["R&B", "Soul", "Quiet Storm"]),
    ("Boom Bap", ["Hip-Hop", "Boom Bap"]), ("Trap", ["Trap", "Hip-Hop"]), ("Drill", ["Drill", "Hip-Hop"]),
    ("Lo-fi Hip-Hop", ["Lo-fi Hip-Hop"]), ("Jazz Rap", ["Hip-Hop", "Jazz Rap", "爵士"]), ("情绪说唱", ["说唱", "Hip-Hop"]),
    ("女声说唱", ["说唱", "Hip-Hop"]), ("旋律说唱", ["说唱", "旋律说唱", "Hip-Hop"]), ("国风说唱", ["说唱", "国风"]),
    ("街头 Freestyle Beat", ["Hip-Hop", "Freestyle Beat"]),
    ("摇摆大乐队", ["摇摆大乐队", "爵士"]), ("冷爵士", ["冷爵士", "爵士"]), ("波普爵士", ["波普爵士", "爵士"]),
    ("爵士钢琴三重奏", ["爵士钢琴", "爵士"]), ("融合爵士", ["融合爵士", "爵士"]), ("平滑爵士", ["平滑爵士", "爵士"]),
    ("蓝调", ["蓝调"]), ("拉格泰姆", ["拉格泰姆", "爵士"]), ("波萨诺瓦", ["波萨诺瓦"]),
    ("吉普赛爵士", ["吉普赛爵士", "爵士"]),
    ("交响史诗", ["交响", "管弦", "史诗"]), ("室内乐", ["室内乐", "古典"]), ("钢琴独奏", ["钢琴独奏", "古典"]),
    ("弦乐四重奏", ["弦乐四重奏", "室内乐"]), ("大提琴与钢琴", ["大提琴", "钢琴", "室内乐"]),
    ("巴洛克", ["巴洛克", "古典"]), ("合唱圣歌", ["合唱", "圣歌"]), ("歌剧女高音", ["歌剧", "美声"]),
    ("音乐厅圆舞曲", ["圆舞曲", "管弦"]), ("长笛竖琴", ["长笛", "竖琴", "古典"]),
    ("史诗预告片", ["史诗", "预告片配乐", "影视配乐"]), ("悬疑惊悚", ["悬疑", "惊悚", "影视配乐"]),
    ("浪漫爱情片", ["浪漫", "影视配乐"]), ("喜剧轻喜", ["轻喜剧", "影视配乐"]), ("纪录片", ["纪录片配乐", "影视配乐"]),
    ("动画冒险", ["动画配乐", "影视配乐"]), ("黑色电影", ["黑色电影", "影视配乐"]), ("西部片", ["西部片配乐", "影视配乐"]),
    ("历史史诗", ["史诗", "历史配乐", "影视配乐"]), ("科幻太空", ["科幻", "太空氛围", "影视配乐"]),
    ("音乐剧独唱", ["音乐剧"]), ("音乐剧对唱", ["音乐剧"]), ("歌舞厅开场", ["歌舞厅", "爵士"]),
    ("时装秀场", ["秀场", "电子"]), ("芭蕾舞段", ["芭蕾", "管弦"]), ("现代舞", ["现代舞配乐"]),
    ("街舞 Battle", ["街舞", "Hip-Hop"]), ("拉丁舞", ["探戈", "拉丁"]), ("马戏团/奇幻舞台", ["马戏团", "奇幻"]),
    ("啦啦操", ["啦啦操", "流行电子"]),
    ("House", ["House"]), ("Deep House", ["Deep House", "House"]), ("Tech House", ["Tech House", "House"]),
    ("Techno", ["Techno"]), ("Trance", ["Trance"]), ("Dubstep", ["Dubstep"]), ("Drum & Bass", ["Drum & Bass"]),
    ("Future Bass", ["Future Bass"]), ("Hardstyle", ["Hardstyle"]), ("Festival EDM", ["Festival EDM", "EDM"]),
    ("Synthwave", ["Synthwave"]), ("Cyberpunk", ["Cyberpunk", "Synthwave"]), ("Ambient", ["Ambient"]),
    ("Downtempo", ["Downtempo"]), ("Chillout", ["Chillout"]), ("Vaporwave", ["Vaporwave"]), ("Drone", ["Drone", "Ambient"]),
    ("Glitch/IDM", ["Glitch", "IDM"]), ("8-bit/Chiptune", ["Chiptune", "8-bit"]),
    ("Neo-Classical Electronic", ["Neo-Classical", "电子"]),
    ("国风仙侠", ["国风", "仙侠"]), ("国风武侠", ["国风", "武侠"]), ("江南古风", ["国风", "古风"]),
    ("敦煌西域", ["国风", "西域"]), ("盛唐宫廷", ["国风", "唐风"]), ("宋词雅乐", ["国风", "古典"]),
    ("京剧/昆曲元素", ["戏曲", "国风"]), ("民乐合奏", ["民乐", "国风"]), ("古琴箫", ["民乐", "古琴"]),
    ("边塞战鼓", ["国风", "战鼓"]),
    ("J-Pop", ["J-Pop"]), ("J-Rock", ["J-Rock"]), ("动漫燃曲", ["动漫燃曲", "J-Rock"]), ("City Pop", ["City Pop"]),
    ("K-Pop", ["K-Pop"]), ("K-Ballad", ["K-Ballad"]), ("K-Hiphop", ["K-Hiphop"]), ("泰式流行", ["泰式流行"]),
    ("越南流行", ["越南流行"]), ("印尼/马来民谣", ["民谣"]),
    ("凯尔特", ["凯尔特"]), ("北欧民谣", ["民谣", "北欧"]), ("法国香颂", ["香颂"]), ("意大利民歌", ["民歌"]),
    ("西班牙弗拉门戈", ["弗拉门戈"]), ("德国电子/前卫", ["电子", "前卫电子"]), ("巴尔干铜管", ["铜管", "巴尔干"]),
    ("希腊地中海", ["地中海"]), ("俄罗斯民谣", ["民谣"]), ("阿尔卑斯约德尔/手风琴", ["约德尔", "手风琴"]),
    ("Afrobeat", ["Afrobeat"]), ("Amapiano", ["Amapiano"]), ("Highlife", ["Highlife"]), ("Latin Pop", ["Latin Pop"]),
    ("Reggaeton", ["Reggaeton"]), ("Salsa", ["Salsa"]), ("Bossa Nova", ["波萨诺瓦"]), ("Samba", ["Samba"]),
    ("阿拉伯/中东", ["阿拉伯/中东"]), ("宝莱坞/南亚", ["Bollywood"]),
    ("儿歌", ["儿歌"]), ("摇篮曲", ["摇篮曲"]), ("亲子律动", ["儿歌"]), ("动物儿歌", ["儿歌"]), ("故事配乐", ["故事配乐"]),
    ("节日儿歌", ["儿歌"]), ("英文启蒙儿歌", ["儿歌"]), ("好习惯儿歌", ["儿歌"]), ("自然探索", ["儿歌"]),
    ("睡前故事氛围", ["氛围", "摇篮曲"]),
    ("电商广告 Hook", ["电商广告Hook", "流行"]), ("科技发布", ["科技感电子"]), ("品牌大片", ["品牌配乐"]),
    ("美食短视频", ["美食配乐"]), ("开箱测评", ["轻快电子"]), ("企业年会", ["合唱", "流行"]),
    ("招聘/雇主品牌", ["流行"]), ("零售卖场", ["轻音乐"]), ("汽车广告", ["摇滚", "电子"]), ("美妆广告", ["流行"]),
    ("雨夜书房", ["Lo-fi Hip-Hop", "Ambient"]), ("清晨咖啡馆", ["爵士钢琴", "爵士"]), ("通勤路上", ["City Pop"]),
    ("健身燃脂", ["电子舞曲"]), ("冥想助眠", ["Ambient"]), ("露营篝火", ["民谣"]), ("专注编程", ["轻电子"]),
    ("阅读时光", ["钢琴", "Ambient"]), ("烹饪厨房", ["法式小调"]), ("瑜伽/拉伸", ["Ambient"]),
    ("像素冒险", ["Chiptune", "游戏配乐"]), ("主城日常", ["和风", "游戏配乐"]), ("Boss 战", ["游戏配乐", "管弦"]),
    ("秘境探索", ["游戏配乐", "Ambient"]), ("抽卡出货", ["游戏配乐", "管弦"]), ("胜利结算", ["游戏配乐", "号角"]),
    ("恐怖游戏", ["恐怖配乐", "游戏配乐"]), ("竞速游戏", ["电子", "竞速配乐"]), ("经营模拟", ["轻音乐", "游戏配乐"]),
    ("电竞开场", ["电子", "EDM"]),
    ("旅行 Vlog", ["Vlog配乐"]), ("美食制作", ["美食配乐"]), ("知识讲解", ["片头配乐"]), ("播客片头", ["播客配乐"]),
    ("情感口播", ["电台配乐"]), ("直播暖场", ["轻快电子"]), ("好物开箱", ["轻快电子"]), ("运动打卡", ["电子舞曲"]),
    ("年度回顾", ["温暖配乐"]), ("教程步骤", ["提示音配乐"]),
    ("春节", ["国风", "节庆"]), ("元宵", ["民乐", "节庆"]), ("中秋", ["古风", "抒情"]), ("端午", ["民乐", "节庆"]),
    ("圣诞", ["圣诞歌曲"]), ("万圣节", ["万圣节配乐"]), ("婚礼", ["婚礼管弦"]), ("毕业", ["流行", "抒情"]),
    ("生日", ["流行"]), ("马拉松/运动会", ["体育配乐"]),
]

# keyword -> moods (title matching, in order; cap 3)
MOOD_RULES = [
    ("甜", ["甜蜜"]), ("告白", ["浪漫", "甜蜜"]), ("失恋", ["悲伤", "孤独"]), ("雨中", ["悲伤", "孤独"]), ("疗伤", ["治愈", "悲伤"]),
    ("青春", ["怀旧", "希望"]), ("校园", ["怀旧", "希望"]), ("老街", ["怀旧", "温暖"]), ("海风", ["温暖", "自由"]),
    ("双向奔赴", ["甜蜜", "浪漫"]), ("长安月", ["思念", "浪漫"]), ("明天会更好", ["希望", "治愈"]), ("夏日", ["自由", "温暖"]),
    ("雨都", ["孤独", "怀旧"]), ("舞池", ["燃", "自由"]), ("心跳", ["甜蜜"]), ("登顶", ["励志", "燃"]), ("唱片", ["怀旧"]),
    ("宣言", ["热血", "励志"]), ("黄昏", ["浪漫", "怀旧"]), ("狂奔", ["燃", "自由"]), ("地下", ["燃", "热血"]),
    ("叛逆", ["燃", "热血"]), ("山海", ["空灵", "史诗"]), ("星轨", ["未来", "神秘"]), ("黎明", ["史诗", "希望"]),
    ("圣剑", ["史诗", "热血"]), ("崩塌", ["黑暗", "紧张"]), ("雾", ["神秘", "空灵"]), ("篝火", ["温暖", "自由"]),
    ("铁路", ["自由", "怀旧"]), ("远行", ["自由", "希望"]), ("白桦", ["怀旧", "孤独"]), ("午后", ["放松", "温暖"]),
    ("深夜", ["孤独", "都市"]), ("温柔", ["浪漫", "温暖"]), ("复古", ["复古", "自由"]), ("镜球", ["复古", "燃"]),
    ("电台", ["怀旧"]), ("晚风", ["放松", "浪漫"]), ("酒馆", ["复古", "温暖"]), ("独白", ["孤独", "都市"]),
    ("冷雨", ["黑暗", "孤独"]), ("咖啡", ["放松", "温暖"]), ("成长", ["励志", "希望"]), ("自信", ["励志", "燃"]),
    ("江湖", ["热血", "史诗"]), ("战场", ["燃", "紧张"]), ("舞会", ["复古", "浪漫"]), ("侦探", ["悬疑", "神秘"]),
    ("即兴", ["自由", "放松"]), ("书房", ["平静", "放松"]), ("密西西比", ["怀旧"]), ("旧城", ["怀旧"]),
    ("海边", ["放松", "浪漫"]), ("巴黎", ["浪漫", "怀旧"]), ("远征", ["史诗", "励志"]), ("秋日", ["温暖", "思念"]),
    ("月光", ["空灵", "平静"]), ("旧时光", ["怀旧", "温暖"]), ("静夜", ["平静", "空灵"]), ("宫廷", ["庄严", "神秘"]),
    ("晨光", ["希望", "庄严"]), ("咏叹", ["庄严", "史诗"]), ("新年", ["喜庆", "希望"]), ("森林", ["空灵", "平静"]),
    ("英雄", ["史诗", "热血"]), ("暗潮", ["悬疑", "紧张"]), ("初雪", ["浪漫", "甜蜜"]), ("快乐", ["俏皮", "温暖"]),
    ("山河", ["史诗", "庄严"]), ("冒险", ["希望", "热血"]), ("追踪", ["紧张", "悬疑"]), ("荒野", ["自由", "史诗"]),
    ("古城", ["史诗", "庄严"]), ("星海", ["空灵", "未来"]), ("聚光灯", ["励志", "燃"]), ("命运", ["史诗", "紧张"]),
    ("红磨坊", ["复古", "燃"]), ("冷调", ["未来", "都市"]), ("天鹅", ["空灵", "庄严"]), ("潮汐", ["神秘", "空灵"]),
    ("街头", ["燃", "热血"]), ("探戈", ["浪漫", "燃"]), ("彩灯", ["喜庆", "童趣"]), ("赛场", ["燃", "热血"]),
    ("午夜", ["都市", "神秘"]), ("日落", ["放松", "浪漫"]), ("工业", ["黑暗", "燃"]), ("云端", ["空灵", "希望"]),
    ("低音", ["黑暗", "燃"]), ("极速", ["燃", "热血"]), ("彩色", ["希望", "俏皮"]), ("能量", ["燃", "热血"]),
    ("主舞台", ["燃", "热血"]), ("公路", ["自由", "温暖"]), ("太空", ["空灵", "未来"]), ("云层", ["放松", "平静"]),
    ("露台", ["放松", "温暖"]), ("旧商场", ["怀旧", "复古"]), ("深海", ["黑暗", "神秘"]), ("数据", ["未来", "紧张"]),
    ("像素", ["童趣", "未来"]), ("数字花园", ["未来", "空灵"]), ("御剑", ["史诗", "燃"]), ("夜雨", ["孤独", "神秘"]),
    ("烟雨", ["空灵", "平静"]), ("驼铃", ["神秘", "怀旧"]), ("霓裳", ["庄严", "空灵"]), ("庭院", ["平静", "思念"]),
    ("粉墨", ["庄严", "史诗"]), ("锣鼓", ["喜庆", "燃"]), ("空山", ["空灵", "平静"]), ("大漠", ["史诗", "孤独"]),
    ("樱花", ["浪漫", "希望"]), ("热血", ["燃", "热血"]), ("决战", ["燃", "热血"]), ("东京", ["都市", "未来"]),
    ("舞台中心", ["燃", "励志"]), ("首尔", ["都市", "燃"]), ("曼谷", ["温暖", "思念"]), ("河内", ["温暖", "放松"]),
    ("海岛", ["放松", "温暖"]), ("极光", ["空灵", "希望"]), ("左岸", ["浪漫", "放松"]), ("阳光", ["温暖", "自由"]),
    ("安达卢西亚", ["燃", "浪漫"]), ("柏林", ["未来", "黑暗"]), ("婚礼", ["喜庆", "浪漫"]), ("蓝顶教堂", ["平静", "空灵"]),
    ("伏尔加", ["怀旧", "史诗"]), ("牧场", ["自由", "童趣"]), ("拉各斯", ["燃", "自由"]), ("南非", ["燃", "都市"]),
    ("西非", ["自由", "温暖"]), ("热情假日", ["喜庆", "自由"]), ("加勒比", ["燃", "自由"]), ("热带", ["喜庆", "自由"]),
    ("狂欢", ["喜庆", "燃"]), ("沙漠", ["神秘", "庄严"]), ("色彩节", ["喜庆", "俏皮"]), ("云朵", ["童趣", "空灵"]),
    ("星星", ["童趣", "平静"]), ("拍拍手", ["童趣", "俏皮"]), ("运动会", ["童趣", "燃"]), ("小火车", ["童趣", "希望"]),
    ("灯笼", ["喜庆", "童趣"]), ("ABC", ["童趣", "希望"]), ("刷牙", ["童趣", "俏皮"]), ("探险", ["童趣", "希望"]),
    ("月亮船", ["童趣", "平静"]), ("新品", ["励志", "未来"]), ("未来已来", ["未来", "励志"]), ("向山", ["史诗", "自由"]),
    ("热气腾腾", ["温暖", "喜庆"]), ("轻快", ["俏皮", "放松"]), ("年会", ["喜庆", "励志"]), ("加入我们", ["励志", "希望"]),
    ("循环", ["放松", "都市"]), ("闪耀", ["燃", "未来"]), ("学习", ["平静", "放松"]), ("通勤", ["都市", "希望"]),
    ("燃脂", ["燃", "热血"]), ("助眠", ["平静", "放松"]), ("编程", ["平静", "未来"]), ("阅读", ["平静", "放松"]),
    ("厨房", ["温暖", "俏皮"]), ("瑜伽", ["空灵", "平静"]), ("启程", ["希望", "热血"]), ("和风小镇", ["温暖", "童趣"]),
    ("熔岩", ["燃", "黑暗"]), ("浮空", ["神秘", "空灵"]), ("金色", ["燃", "喜庆"]), ("凯旋", ["史诗", "励志"]),
    ("夜半", ["惊悚", "紧张"]), ("终点", ["燃", "热血"]), ("午后小店", ["温暖", "放松"]), ("全场高能", ["燃", "热血"]),
    ("旅行", ["自由", "温暖"]), ("烟火", ["温暖", "喜庆"]), ("清晰片头", ["希望", "未来"]), ("早班车", ["都市", "希望"]),
    ("暖场", ["燃", "俏皮"]), ("卡点", ["燃", "俏皮"]), ("运动", ["燃", "热血"]), ("温暖叙事", ["温暖", "怀旧"]),
    ("轻松", ["放松", "俏皮"]), ("灯火", ["喜庆", "温暖"]), ("花灯", ["喜庆", "童趣"]), ("月下", ["思念", "浪漫"]),
    ("龙舟", ["燃", "热血"]), ("雪夜", ["浪漫", "平静"]), ("南瓜", ["俏皮", "神秘"]), ("殿堂", ["庄严", "浪漫"]),
    ("毕业", ["怀旧", "希望"]), ("许愿", ["希望", "甜蜜"]), ("冲线", ["燃", "热血"]), ("城市", ["都市"]),
    ("夜", ["都市", "神秘"]), ("梦", ["空灵", "希望"]), ("笑", ["温暖", "治愈"]),
]

REGION_RULES = [
    ("粤语", ["华语/粤语"]), ("闽南语", ["华语/闽南语"]), ("日语", ["日本"]), ("J-Pop", ["日本"]), ("J-Rock", ["日本"]),
    ("动漫", ["日本"]), ("City Pop", ["日本"]), ("日系", ["日本"]), ("韩语", ["韩国"]), ("K-Pop", ["韩国"]),
    ("K-Ballad", ["韩国"]), ("K-Hiphop", ["韩国"]), ("泰语", ["泰国"]), ("泰式", ["泰国"]), ("越南语", ["越南"]),
    ("越南流行", ["越南"]), ("印尼", ["印尼/马来"]), ("印地语", ["印度/南亚"]), ("宝莱坞", ["印度/南亚"]),
    ("阿拉伯", ["阿拉伯/中东"]), ("凯尔特", ["凯尔特"]), ("北欧", ["北欧"]), ("法语", ["法国"]), ("法国香颂", ["法国"]),
    ("巴黎", ["法国"]), ("意大利", ["意大利"]), ("西班牙", ["西班牙"]), ("弗拉门戈", ["西班牙"]), ("德国", ["德国"]),
    ("巴尔干", ["巴尔干"]), ("希腊", ["希腊"]), ("俄语", ["俄罗斯"]), ("俄罗斯", ["俄罗斯"]), ("斯拉夫", ["俄罗斯"]),
    ("阿尔卑斯", ["阿尔卑斯"]), ("约德尔", ["阿尔卑斯"]), ("英伦", ["英国"]), ("美式", ["北美"]), ("密西西比", ["北美"]),
    ("Motown", ["北美"]), ("Quiet Storm", ["北美"]), ("Boom Bap", ["北美"]), ("Trap", ["北美"]), ("Drill", ["北美"]),
    ("Jazz Rap", ["北美"]), ("爵士", ["北美"]), ("蓝调", ["北美"]), ("Soul", ["北美"]), ("Funk", ["北美"]),
    ("Disco", ["北美"]), ("R&B", ["北美"]), ("拉格泰姆", ["北美"]), ("乡村", ["北美"]), ("蓝草", ["北美"]),
    ("Hip-Hop", ["北美"]), ("摇滚", ["北美"]), ("金属", ["北美"]), ("后摇", ["北美"]), ("朋克", ["北美"]),
    ("香颂", ["法国"]), ("Latin Pop", ["拉丁美洲"]), ("Reggaeton", ["加勒比"]), ("Salsa", ["拉丁美洲"]),
    ("Bossa Nova", ["巴西"]), ("Samba", ["巴西"]), ("里约", ["巴西"]), ("Afrobeat", ["西非"]), ("Highlife", ["西非"]),
    ("拉各斯", ["西非"]), ("Amapiano", ["南非"]), ("南非", ["南非"]), ("管弦", ["欧洲"]), ("交响", ["欧洲"]),
    ("巴洛克", ["欧洲"]), ("室内乐", ["欧洲"]), ("弦乐", ["欧洲"]), ("歌剧", ["欧洲"]), ("圆舞曲", ["欧洲"]),
    ("钢琴独奏", ["欧洲"]), ("长笛", ["欧洲"]), ("大提琴", ["欧洲"]),
]

VOCAL_MAP = {
    "女声": "女声", "男声": "男声", "对唱": "对唱", "合唱": "合唱", "童声": "童声", "团体": "团体",
    "女声/美声": "美声", "女声戏腔": "戏腔", "女声/童声": "童声", "童声/英文": "童声", "女声短曲": "女声",
    "女声说唱": "女声", "粤语男声": "男声", "闽南语男声": "男声", "法语女声": "女声", "西语男声": "男声",
    "意大利语男声": "男声", "俄语男声": "男声", "韩语团体": "团体", "韩语女声": "女声", "韩语男声": "男声",
    "日语女声": "女声", "日语男声": "男声", "日系人声": "女声", "泰语女声": "女声", "越南语女声": "女声",
    "当地语言男声": "男声", "葡语女声": "女声", "印地语人声": "男声", "国风人声": "女声", "古风女声": "女声",
    "人声/管弦": "合唱", "人声": "男声", "钢琴": "器乐", "女声/美声": "美声",
}

PURPOSE_RULES = [
    (["儿歌", "童", "故事配乐", "摇篮曲", "亲子", "动物", "ABC", "刷牙", "探险", "启蒙", "好习惯"], ["儿童教育"]),
    (["广告", "Hook", "电商", "品牌大片", "新品", "开箱", "美妆", "卖场", "零售", "招聘", "年会", "科技发布", "汽车广告", "评测"], ["广告营销", "品牌企业"]),
    (["游戏", "Boss 战", "秘境", "抽卡", "胜利结算", "电竞", "竞速", "像素", "主城", "经营模拟"], ["游戏电竞"]),
    (["预告片", "电影", "纪录片", "动画", "爱情片", "喜剧", "西部片", "科幻", "历史史诗", "配乐", "音乐厅", "交响", "室内乐", "钢琴独奏", "弦乐", "大提琴", "巴洛克", "歌剧", "圆舞曲", "长笛"], ["影视动画", "纯欣赏"]),
    (["Vlog", "短视频", "视频", "口播", "片头", "卡点", "开箱"], ["短视频", "Vlog"]),
    (["播客"], ["播客"]), (["直播"], ["直播"]),
    (["健身", "运动", "马拉松", "燃脂", "打卡", "啦啦操", "街舞", "骑行", "冲线"], ["运动健身", "舞蹈秀场"]),
    (["舞", "探戈", "芭蕾", "时装秀场", "Salsa", "Samba", "Reggaeton", "红磨坊", "马戏团"], ["舞蹈秀场"]),
    (["学习", "书房", "编程", "阅读", "通勤", "专注", "教程", "知识", "讲解"], ["学习办公"]),
    (["助眠", "冥想", "瑜伽", "睡前", "摇篮曲"], ["睡眠疗愈"]),
    (["咖啡馆", "卖场", "烹饪", "厨房", "酒馆", "商场", "露台"], ["商业空间"]),
    (["春节", "元宵", "中秋", "端午", "圣诞", "万圣节", "婚礼", "毕业", "生日", "节庆", "狂欢", "新年", "花灯", "灯笼", "锣鼓"], ["节庆仪式"]),
    (["国风", "古风", "仙侠", "武侠", "戏曲", "民乐", "敦煌", "唐", "宋词", "江南", "边塞", "古琴", "笛"], ["文旅非遗"]),
    (["公路", "汽车", "通勤", "车载"], ["车载"]),
]

# explicit overrides (batch-01 + themes whose defaults would be wrong)
OVERRIDES = {
    "1-01": dict(purpose=["成歌发歌", "短视频"], mood=["甜蜜", "浪漫", "治愈"], mv=["剧情叙事", "城市街拍"],
                 bpm=96, dur=150, form="完整人声歌曲", region=["华语/普通话"], lang="zh", vocal_type="女声"),
    "4-01": dict(purpose=["成歌发歌", "Vlog"], mood=["怀旧", "温暖", "思念"], mv=["城市街拍", "旅行风光"],
                 bpm=84, dur=150, form="完整人声歌曲", region=["华语/普通话"], lang="zh", vocal_type="男声"),
    "17-01": dict(purpose=["儿童教育"], mood=["童趣", "空灵", "甜蜜"], mv=["动画绘本"],
                  bpm=96, dur=75, form="儿歌/童谣", region=["华语/普通话"], lang="zh", vocal_type="女声"),
    "18-01": dict(purpose=["广告营销", "品牌企业"], mood=["励志", "未来", "俏皮"], mv=["产品广告", "品牌大片"],
                  bpm=120, dur=30, form="15–30 s 广告 Hook/Jingle", region=["华语/普通话"], lang="zh", vocal_type="女声"),
    "6-04": dict(purpose=["学习办公", "直播"], mood=["平静", "放松", "都市"], mv=["城市街拍", "抽象视觉"],
                 bpm=78, dur=120, form="场景循环 BGM", region=["全球/无地域"], lang="unknown", vocal_type="器乐", loop=True),
    "11-01": dict(purpose=["舞蹈秀场", "运动健身"], mood=["燃", "自由", "都市"], mv=["舞蹈", "赛博夜景"],
                  bpm=124, dur=120, form="场景循环 BGM", region=["全球/无地域"], lang="unknown", vocal_type="器乐", loop=True),
    "12-01": dict(purpose=["纯欣赏", "车载"], mood=["未来", "复古", "自由"], mv=["赛博夜景", "复古胶片"],
                  bpm=104, dur=120, form="场景循环 BGM", region=["全球/无地域"], lang="unknown", vocal_type="器乐", loop=True),
    "13-01": dict(purpose=["文旅非遗", "影视动画"], mood=["史诗", "空灵", "燃"], mv=["仙侠奇幻", "国风古装"],
                  bpm=92, dur=120, form="纯器乐曲", region=["华语/普通话"], lang="unknown", vocal_type="器乐"),
    "19-01": dict(purpose=["学习办公", "睡眠疗愈"], mood=["平静", "放松", "孤独"], mv=["城市街拍", "抽象视觉"],
                  bpm=72, dur=120, form="场景循环 BGM", region=["全球/无地域"], lang="unknown", vocal_type="器乐", loop=True),
    "20-01": dict(purpose=["游戏电竞"], mood=["童趣", "希望", "热血"], mv=["游戏画面"],
                  bpm=140, dur=60, form="游戏 loop/stinger", region=["全球/无地域"], lang="unknown", vocal_type="器乐", loop=True),
    "4-02": dict(purpose=["成歌发歌", "短视频"], region=["华语/普通话"]),
    "20-02": dict(region=["日本"]),
    "15-03": dict(lang="fr"), "15-04": dict(lang="it"), "15-09": dict(lang="ru"), "2-09": dict(lang="fr"),
    "2-10": dict(lang="es"), "16-04": dict(lang="es"), "16-05": dict(lang="es"), "16-07": dict(lang="pt"),
    "16-10": dict(lang="hi"), "16-09": dict(lang="ar"),
}


def parse_plan(md_text):
    cats, items, cur = [], [], None
    for ln in md_text.splitlines():
        m = re.match(r"^### (\d{2}) (.+)$", ln)
        if m:
            cur = (m.group(1), m.group(2).strip())
            cats.append(cur)
            continue
        if cur and re.match(r"^\d+-\d+ ", ln):
            for part in ln.split("｜"):
                part = part.strip()
                mm = re.match(r"^(\d+-\d+)\s+(.+?)（([^（）]+)）(?:（(人|器)）)?$", part)
                if not mm:
                    raise ValueError("无法解析主题: " + part)
                tid, title, desc, kind = mm.groups()
                items.append((tid, cur[0], title, desc, kind or "器"))
    return cats, items


def bpm_bin(bpm):
    if bpm < 60: return "<60"
    if bpm < 80: return "60-80"
    if bpm < 100: return "80-100"
    if bpm < 120: return "100-120"
    if bpm < 140: return "120-140"
    return "140+"


def dur_bin(sec):
    if sec <= 30: return "15-30s"
    if sec <= 90: return "60-90s"
    if sec <= 120: return "1-2min"
    return "2-3min"


def dedupe(seq):
    out = []
    for x in seq:
        if x not in out:
            out.append(x)
    return out


def build(md_path: Path):
    cats, items = parse_plan(md_path.read_text(encoding="utf-8"))
    if len(cats) != 22 or len(items) != 220:
        raise SystemExit(f"解析数量异常: cats={len(cats)} items={len(items)}")
    style_vocab, region_vocab, mood_vocab = set(VOCAB["style"]), set(VOCAB["region"]), set(VOCAB["mood"])
    themes = []
    for tid, cid, title, desc, kind in items:
        c = CATS[cid]
        vocal = (kind == "人")
        ov = OVERRIDES.get(tid, {})
        prefix = title.split("·")[0]
        # style
        styles = None
        for pfx, st in STYLE_PREFIX:
            if title.startswith(pfx):
                styles = st
                break
        if not styles:
            styles = c["style"]
        if ov.get("style"):
            styles = ov["style"]
        styles = dedupe([s for s in styles if s in style_vocab])
        # region
        region = None
        for kw, rg in REGION_RULES:
            if kw in title or kw in desc:
                region = rg
                break
        if not region:
            region = c["region"] if vocal or cid not in ("09", "11", "12") else c["region"]
        if ov.get("region"):
            region = ov["region"]
        region = dedupe([r for r in region if r in region_vocab])
        # moods
        moods = []
        for kw, ms in MOOD_RULES:
            if kw in title:
                moods.extend(ms)
        moods = dedupe(moods)[:3]
        if len(moods) < 2:
            moods = dedupe(moods + c["mood"])
        if ov.get("mood"):
            moods = ov["mood"]
        moods = dedupe([m for m in moods if m in mood_vocab])[:3]
        # purposes
        purposes = []
        for kws, ps in PURPOSE_RULES:
            if any(k in title for k in kws):
                purposes.extend(ps)
        purposes = dedupe(purposes)[:4]
        if len(purposes) < 1:
            purposes = list(c["purpose"])
        if ov.get("purpose"):
            purposes = ov["purpose"]
        purposes = dedupe([p for p in purposes if p in VOCAB["purpose"]])
        if not vocal:
            purposes = [p for p in purposes if p != "成歌发歌"] or ["纯欣赏"]
        # form
        if vocal:
            if "对唱" in desc: form = "男女对唱"
            elif "合唱" in desc: form = "合唱"
            elif cid == "17": form = "儿歌/童谣"
            elif cid == "18": form = "15–30 s 广告 Hook/Jingle"
            else: form = "完整人声歌曲"
        else:
            if cid == "08":
                form = "器乐独奏" if ("独奏" in title or "钢琴" in title and "三重奏" not in title) else "室内乐/管弦"
            elif cid == "09": form = "影视配乐"
            elif cid in ("11", "12", "19"): form = "场景循环 BGM"
            elif cid == "20": form = "游戏 loop/stinger"
            elif cid == "21": form = "场景循环 BGM" if "循环" in title else "片头/转场"
            elif cid == "13": form = "纯器乐曲"
            elif cid == "17": form = "环境氛围/音效" if "睡前" in title else "纯器乐曲"
            elif cid == "18": form = "场景循环 BGM" if "循环" in title else "纯器乐曲"
            elif cid == "06" and "Freestyle" in title: form = "场景循环 BGM"
            elif cid == "04" and "原声吉他" in title: form = "器乐独奏"
            elif cid == "07" and "拉格泰姆" in title: form = "器乐独奏"
            else: form = "纯器乐曲"
        if ov.get("form"):
            form = ov["form"]
        # mv scenes
        mv = list(c["mv"])
        if ov.get("mv"): mv = ov["mv"]
        mv = dedupe([x for x in mv if x in VOCAB["mv_scene"]])
        # specs
        bpm = int(ov.get("bpm", c["bpm"]))
        dur = int(ov.get("dur", c["dur"]))
        lang = ov.get("lang", c["lang"])
        if vocal:
            for kw, lg in [("粤语", "yue"), ("法语", "fr"), ("西语", "es"), ("日语", "ja"), ("日系", "ja"),
                           ("J-Pop", "ja"), ("J-Rock", "ja"), ("City Pop", "ja"), ("动漫", "ja"), ("韩语", "ko"),
                           ("K-Pop", "ko"), ("K-Ballad", "ko"), ("K-Hiphop", "ko"), ("泰语", "th"), ("泰式", "th"),
                           ("越南语", "vi"), ("越南流行", "vi"), ("印尼", "id"), ("印地语", "hi"), ("宝莱坞", "hi"),
                           ("阿拉伯", "ar"), ("意大利语", "it"), ("俄语", "ru"), ("葡语", "pt"), ("约德尔", "de")]:
                if kw in title or kw in desc:
                    lang = lg
                    break
            else:
                if any(k in title for k in ("美式", "英伦", "摇滚", "金属", "朋克", "后摇", "蓝调", "Motown", "Soul", "Funk", "Disco", "R&B", "Hip-Hop", "说唱", "Trap", "Drill", "乡村", "蓝草", "爵士", "凯尔特", "斯拉夫", "北欧", "弗拉门戈", "宝莱坞")):
                    lang = "en"
                elif any(k in title for k in ("儿歌", "摇篮曲", "亲子", "动物", "故事", "灯笼", "刷牙", "探险", "启程")):
                    lang = "zh"
                elif cid in ("01", "04", "13", "17", "22") and "英文" not in title:
                    lang = "zh"
        else:
            lang = "unknown"
        if not vocal:
            vocal_type = "器乐"
        else:
            vocal_type = ov.get("vocal_type") or VOCAL_MAP.get(desc) or "女声"
        loop = ov.get("loop", c.get("loop", False))
        models = ["ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash"] + ([] if vocal else ["stable-audio-3-medium-base"])
        themes.append({
            "id": tid,
            "name": f"{tid} {title}",
            "category_id": cid,
            "category_name": next(n for i, n in cats if i == cid),
            "category_slug": c["slug"],
            "title": title,
            "vocal": vocal,
            "vocal_desc": desc if vocal else "",
            "vocal_type": vocal_type,
            "models": models,
            "tracks_expected": len(models),
            "tags": {
                "purpose": purposes,
                "style": styles,
                "region": region,
                "form": [form],
                "mood": moods,
                "mv_scene": mv,
                "spec": {
                    "duration_s": dur,
                    "duration_bin": dur_bin(dur),
                    "loop": "可循环" if loop else "一次性",
                    "bpm": bpm,
                    "bpm_bin": bpm_bin(bpm),
                    "language": lang,
                    "vocal_type": vocal_type,
                },
            },
        })

    # coverage self-check
    check_keys = ["purpose", "style", "region", "form", "mood", "mv_scene"]
    errors = []
    for t in themes:
        tg = t["tags"]
        for k in check_keys:
            if not tg[k]:
                errors.append((t["id"], k))
        if len(tg["mood"]) < 2:
            errors.append((t["id"], "mood<2"))
    if errors:
        raise SystemExit("覆盖自检失败: " + json.dumps(errors, ensure_ascii=False))

    # batches
    by_id = {t["id"]: t for t in themes}
    vocal_q = [t["id"] for t in themes if t["vocal"] and t["id"] not in BATCH01]
    instr_q = [t["id"] for t in themes if not t["vocal"] and t["id"] not in BATCH01]
    remaining_batches = 21
    # Hamilton (largest remainder) distribution of 97 vocal slots over 21 batches
    n_vocal_left = len(vocal_q)
    quotas = [floor_frac(i, remaining_batches, n_vocal_left) for i in range(remaining_batches)]
    batches = []
    batch1 = {
        "batch": 1, "id": "batch-01", "kind": "mixed-pilot", "theme_count": len(BATCH01),
        "themes": BATCH01,
        "vocal": sum(1 for i in BATCH01 if by_id[i]["vocal"]),
        "instrumental": sum(1 for i in BATCH01 if not by_id[i]["vocal"]),
        "tracks_expected": sum(by_id[i]["tracks_expected"] for i in BATCH01),
        "mv_expected": len(BATCH01),
    }
    batches.append(batch1)
    vi = ii = 0
    for bi in range(2, 23):
        k = quotas[bi - 2]
        vids = vocal_q[vi:vi + k]; vi += k
        iids = instr_q[ii:ii + (10 - k)]; ii += (10 - k)
        ids = sorted(vids + iids, key=lambda x: (int(x.split("-")[0]), int(x.split("-")[1])))
        batches.append({
            "batch": bi, "id": f"batch-{bi:02d}", "kind": "rolling", "theme_count": len(ids), "themes": ids,
            "vocal": len(vids), "instrumental": len(iids),
            "tracks_expected": len(vids) * 3 + len(iids) * 4, "mv_expected": len(ids),
        })
    assert vi == len(vocal_q) and ii == len(instr_q)
    all_ids = [x for b in batches for x in b["themes"]]
    assert len(all_ids) == 220 and len(set(all_ids)) == 220, "批次主题不重不漏校验失败"
    batch_of = {tid: b["batch"] for b in batches for tid in b["themes"]}
    for t in themes:
        t["batch"] = batch_of[t["id"]]
        t["release_status_default"] = {"ace-step-1-5-xl-turbo": "open", "minimax-music-3": "open",
                                       "ace-music-v1-flash": "pending_review", "stable-audio-3-medium-base": "open"}
    # sort themes by batch? keep category order (id order), batch is a field.
    now = datetime.date.today().isoformat()
    categories = []
    for cid, cname in cats:
        c = CATS[cid]
        ts = [t for t in themes if t["category_id"] == cid]
        categories.append({
            "id": cid, "slug": c["slug"], "name": cname, "name_en": c["name_en"], "description": c["desc"],
            "theme_count": len(ts), "vocal_count": sum(1 for t in ts if t["vocal"]),
            "instrumental_count": sum(1 for t in ts if not t["vocal"]),
            "theme_ids": [t["id"] for t in ts],
            "default_models_vocal": ["ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash"],
            "default_models_instrumental": ["ace-step-1-5-xl-turbo", "minimax-music-3", "ace-music-v1-flash", "stable-audio-3-medium-base"],
            "tracks_expected": sum(t["tracks_expected"] for t in ts),
        })
    out = {
        "categories": {"version": "2.0", "generated": now, "source": "AI音乐工坊与教学管线总规划-v2.md",
                       "category_count": len(categories), "total_themes": len(themes),
                       "vocal_themes": sum(1 for t in themes if t["vocal"]),
                       "instrumental_themes": sum(1 for t in themes if not t["vocal"]),
                       "tracks_expected": sum(t["tracks_expected"] for t in themes), "categories": categories},
        "themes": {"version": "2.0", "generated": now, "source": "AI音乐工坊与教学管线总规划-v2.md",
                   "total": len(themes), "vocal_total": sum(1 for t in themes if t["vocal"]),
                   "instrumental_total": sum(1 for t in themes if not t["vocal"]),
                   "tracks_expected": sum(t["tracks_expected"] for t in themes), "themes": themes},
        "vocab": {"version": "2.0", "generated": now, **VOCAB},
        "plan": {"version": "1.0", "generated": now, "rule": "第 1 批固定为混合试点 10 主题；第 2–22 批从剩余 210 主题池按大类顺序滚动抽取：人声队列与器乐队列分别按序出队，每批人声配额按最大余数法在 21 批间分配（97 人声 → 13 批 ×5 + 8 批 ×4），其余为器乐；每批同时含人声与器乐，不重不漏。",
                 "total_batches": len(batches), "total_themes": 220, "batches": batches},
    }
    return out


def floor_frac(i, n, total):
    # smooth largest-remainder spread of `total` items across `n` bins (Bresenham-style)
    # returns quota for bin i such that sum == total and quotas differ by at most 1
    return (total * (i + 1)) // n - (total * i) // n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan-md", default=str(DEFAULT_PLAN))
    args = ap.parse_args()
    out = build(Path(args.plan_md))
    tax = STUDIO / "taxonomy"
    (tax / "categories.json").write_text(json.dumps(out["categories"], ensure_ascii=False, indent=2), encoding="utf-8")
    (tax / "themes.json").write_text(json.dumps(out["themes"], ensure_ascii=False, indent=2), encoding="utf-8")
    (tax / "tag-vocabulary.json").write_text(json.dumps(out["vocab"], ensure_ascii=False, indent=2), encoding="utf-8")
    (STUDIO / "batches").mkdir(exist_ok=True)
    (STUDIO / "batches" / "plan.json").write_text(json.dumps(out["plan"], ensure_ascii=False, indent=2), encoding="utf-8")
    (STUDIO / "batches" / "batch-01" / "plan.json").write_text(
        json.dumps(out["plan"]["batches"][0], ensure_ascii=False, indent=2), encoding="utf-8")
    print("OK categories=%d themes=%d vocal=%d instr=%d tracks=%d" % (
        out["categories"]["category_count"], out["themes"]["total"], out["themes"]["vocal_total"],
        out["themes"]["instrumental_total"], out["themes"]["tracks_expected"]))
    for b in out["plan"]["batches"][:4]:
        print(b["batch"], b["themes"], "V", b["vocal"], "I", b["instrumental"])


if __name__ == "__main__":
    main()