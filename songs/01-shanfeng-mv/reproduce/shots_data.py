# -*- coding: utf-8 -*-
"""《山风跑过的地方》MV 镜头/歌词时间轴数据（24fps，总 2675 帧 = 111.458s）。"""

FPS = 24
W, H = 1920, 1088          # LTX/Qwen 生成分辨率（最终裁成 1920×1080）
OUT_W, OUT_H = 1920, 1080
TOTAL_FRAMES = 2675

# target_frames 为成片时间轴占用帧数；gen_len 为 LTX 需要的 8n+1 生成长度
SHOTS = [
    dict(id="s01", target_frames=214, gen_len=217,
         scene="Vast breathtaking aerial view at dawn: layers of rolling lush green mountain ridges stretching to the horizon, a luminous sea of soft white clouds flowing slowly through the valleys, first golden sunlight spilling over the distant peaks, clear sky fading from soft blue to warm peach near the horizon, thin morning mist glowing in the valleys, fresh vibrant greens, serene hopeful atmosphere, wide establishing shot.",
         motion="Vast wide aerial shot at dawn over endless rolling green mountain ridges and a luminous sea of clouds: the clouds drift slowly through the valleys like a gentle river, the first golden sunlight gradually brightens the distant peaks, thin mist glows, the camera performs a very slow steady push-in toward the sunrise; serene and majestic."),
    dict(id="s02", target_frames=110, gen_len=113,
         scene="Morning mountain ridge: a long fresh green grassy mountain ridge winding toward distant blue-green layered peaks, warm golden sunrise light raking across the slope, scattered tiny white and yellow wildflowers in the grass, wisps of morning cloud drifting in the valleys far below, clear pale blue sky, view from the ridge top looking along the crest.",
         motion="Camera glides slowly forward along the crest of the fresh green grassy mountain ridge: grass and tiny wildflowers sway gently in the morning breeze, wisps of cloud drift through the valleys below, warm golden sunlight slowly brightens the slope; smooth steady forward movement."),
    dict(id="s03", target_frames=111, gen_len=113,
         scene="Extreme close-up macro view of sparkling dew drops resting on fresh green grass blades and tiny clover leaves in early morning, backlit by warm golden sunrise light, crystal-clear water droplets glowing like tiny jewels, dreamy shallow depth of field with soft green and gold bokeh, low ground-level angle.",
         motion="Macro shot of fresh green grass blades and clover covered in sparkling dew drops: a gentle morning breeze makes the grass blades sway softly, the dew drops glisten and tremble in the warm backlight, soft golden bokeh sparkles in the background, slow smooth push-in."),
    dict(id="s04", target_frames=110, gen_len=113,
         scene="Quiet pine forest in the early morning: tall straight pine trunks, soft pale moonlight and warm dawn sunbeams slanting diagonally through drifting silver mist between the branches, ferns and wildflowers on the mossy forest floor, dew sparkling on pine needles, cool teal-green palette with golden highlights, a faint pale crescent moon visible above the treetops.",
         motion="Slow cinematic view inside a pine forest in the early morning: pale silver mist drifts slowly between the tall trunks, soft sunbeams and fading moonlight shimmer through the swaying pine branches, pine needles gently shake and release tiny sparkling dew drops, ferns sway; very slow upward tilt and push-in."),
    dict(id="s05", target_frames=91, gen_len=97,
         scene="Clear mountain stream rushing over smooth pebbles and mossy stones, small white cascades sparkling in the morning sun, surrounded by lush green grass and small wildflowers; in the soft-focus background, a peaceful tiny village of white-walled dark-tiled cottages with thin curling morning smoke nestled at the foot of green hills, warm golden dawn light.",
         motion="Slow steady shot following a clear mountain stream as it flows and sparkles over pebbles and mossy stones: water ripples and small cascades rush continuously, glints of sunlight flicker on the surface, grass and wildflowers sway on the bank, thin chimney smoke curls gently above the distant village; the camera pushes slowly forward along the stream."),
    dict(id="s06", target_frames=124, gen_len=129,
         scene="Wide low-angle view of a vibrant alpine meadow bursting with colorful wildflowers, yellow, white, purple and pink blossoms covering the rolling green meadow all the way toward sunlit mountains, bright blue sky with drifting white clouds, warm sunlight, petals and golden pollen floating in the air, a strong fresh wind sweeping across the flowers.",
         motion="A strong fresh mountain wind sweeps across an alpine meadow full of colorful wildflowers: waves of wind roll through the flowers and green grass, colorful petals and golden pollen drift and fly through the air, white clouds glide slowly across the bright blue sky, the camera glides slowly forward and low over the flower field."),
    dict(id="s07", target_frames=114, gen_len=121,
         scene="Dreamy view of thick white clouds drifting low over a lush green mountain shoulder: soft clouds brushing over a grassy cliff covered with tiny wildflowers and dew, bright glowing sky with a soft sun halo, layers of green peaks emerging above a sea of clouds, luminous and ethereal, white clouds seeming to rest on the green slope.",
         motion="Soft white clouds flow slowly over the lush green mountain shoulder and wildflowers like a gentle river: the grass and tiny flowers sway in a light breeze, the clouds curl and drift softly upward, the sky glows with a warm sun halo, the camera cranes gently upward; dreamy and weightless."),
    dict(id="s08", target_frames=110, gen_len=113,
         scene="Wide dynamic view of rolling emerald-green grassy slopes in golden late-afternoon light: long soft shadows across the hills, wind waves visible across the long grass, patches of wildflowers, distant layered blue hills and a low glowing golden sun near the horizon, warm lens flare, a sense of speed and freedom.",
         motion="Dynamic low aerial tracking shot flying fast and smoothly over rolling green grassy slopes in golden afternoon light: waves of wind visibly ripple through the grass, wildflowers stream past, long shadows slide across the hills, the low sun glows warmly with gentle lens flares, the camera moves quickly forward like chasing the wind."),
    dict(id="s09", target_frames=95, gen_len=97,
         scene="Breathtaking high summit vista above the clouds: a grassy mountain top in the foreground, endless layers of blue-green peaks fading into the distance, a vast sea of white clouds parting and drifting away beyond the mountains, bright open sky with radiant sunbeams fanning out, fresh clear air, feeling of release and freedom.",
         motion="High wide aerial shot above the clouds: the camera pulls back very slowly to reveal endless blue-green peaks, the white clouds drift apart and flow away beyond the mountains, radiant sunbeams fan out across the sky and valley, grass on the foreground summit sways gently; calm, expansive and liberating."),
    dict(id="s10", target_frames=126, gen_len=129,
         scene="Sunlit green mountain valley with a crystal-clear winding river reflecting the blue sky and white clouds, lush forests and flower-dotted meadows along the banks, layered distant mountains, soft cloud shadows moving across the slopes, luminous summer atmosphere, vivid greens and blues.",
         motion="Smooth aerial glide forward over a sunlit green mountain valley: the winding river sparkles and flows, reflections of white clouds shimmer on the water, cloud shadows sweep slowly across the forested slopes and meadows, wildflowers sway along the banks, the camera floats gently forward."),
    dict(id="s11", target_frames=118, gen_len=121,
         scene="Intimate macro view of a wildflower meadow in warm sunlight: orange, white and purple wildflowers in sharp detail, two delicate butterflies hovering and resting on flower petals, soft dreamy bokeh of green meadow and golden light behind, tiny sparkling pollen particles floating in the air, gentle summer breeze.",
         motion="Macro shot of wildflowers in a sunlit meadow: butterflies flutter gently from petal to petal and slowly open and close their wings, flowers sway in a soft breeze, golden pollen particles drift and sparkle in the backlight, dreamy bokeh shimmers, slow smooth push-in."),
    dict(id="s12", target_frames=111, gen_len=113,
         scene="A hidden golden wheat field in a mountain hollow: golden ripe wheat heads rippling in wind waves under a bright summer sky with puffy white clouds, green mountain slopes framing the field, warm sunlight glowing through the wheat awns, a narrow grassy path at the edge, rich golden and green colors.",
         motion="Waves of wind roll continuously across a golden ripe wheat field in a mountain hollow: the wheat heads ripple and bow in silvery-gold waves, puffy white clouds drift slowly across the bright blue sky, warm sunlight glints on the wheat awns, the camera glides slowly forward through the golden field."),
    dict(id="s13", target_frames=109, gen_len=113,
         scene="Lush green summer mountain valley with tall leafy trees at the edge of a meadow, sunlight filtering and sparkling through wind-tossed green leaves, a few small birds flying across the bright blue sky above a forested ridge, white clouds drifting, vibrant summer greens, refreshing breeze.",
         motion="Camera tilts slowly upward from lush green tree canopies to the bright summer sky: a strong warm summer wind flutters and tosses the leaves with dancing sunlight sparkles, a few small birds glide smoothly across the blue sky, white clouds drift lazily, fresh and lively summer atmosphere."),
    dict(id="s14", target_frames=112, gen_len=113,
         scene="Close-up of a single fresh green leaf backlit by golden sunlight, translucent glowing leaf veins clearly visible, the leaf attached to a slender branch in a sunlit forest, other leaves and soft golden-green bokeh in the background, floating light motes and tiny sparkles in the air, shallow depth of field, fresh and nostalgic mood.",
         motion="Close-up of a fresh green leaf backlit by golden sunlight: the translucent leaf flutters and quivers gently in the breeze, glowing veins shimmer as light passes through, soft bokeh circles twinkle behind, tiny light motes float in the air, very slow push-in, gentle and nostalgic."),
    dict(id="s15", target_frames=90, gen_len=97,
         scene="A narrow grassy wildflower path winding through a bright summer meadow, countless butterflies lifting into the air, tiny white petals and golden pollen floating in a warm breeze, flowers blooming densely on both sides, distant green hills and blue sky, golden backlight, dreamy and joyful.",
         motion="Camera glides slowly forward along a wildflower-lined grassy path: a flutter of butterflies rises and scatters into the air, tiny white petals and golden pollen drift and swirl in the warm sunlight, wildflowers sway on both sides, sparkling backlight; light, breezy and joyful."),
    dict(id="s16", target_frames=122, gen_len=129,
         scene="Dramatic low-angle view looking up through a vibrant hillside of blooming wildflowers toward a bright blue sky with drifting white clouds: colorful yellow, magenta, white and purple flowers covering the slope to the horizon, radiant sun flare peeking over the ridge, fresh breeze, petals streaming across the sky.",
         motion="Low-angle shot looking up through a sloping meadow of blooming wildflowers toward the blue sky: wind sweeps across the hillside, flowers and grass sway in rolling waves, colorful petals stream and dance across the sky, white clouds drift smoothly, warm sun flare glows at the ridge, the camera slowly tilts upward."),
    dict(id="s17", target_frames=113, gen_len=113,
         scene="A high green grassy mountain ridge rising above a vast sea of clouds: thick white clouds wrapping softly around the slope like a blanket and pouring over the ridge, one solitary leafy tree standing on the crest silhouetted against a dreamy sunrise glow, soft pink and gold sky, dew sparkling on grass, ethereal and vast.",
         motion="Dreamy wide shot of a green mountain ridge above a sea of clouds: thick white clouds pour slowly and smoothly over the grassy slope like a soft waterfall, the lone tree on the ridge sways gently in the wind, the sunrise glow slowly warms the sky, the camera drifts slowly sideways; ethereal and tranquil."),
    dict(id="s18", target_frames=112, gen_len=113,
         scene="Dynamic aerial view of an endless emerald-green hillside with patches of wildflowers in golden late-afternoon light: wind waves visible across the long grass, long cloud shadows sliding over the slopes, distant blue mountain silhouettes, glowing low sun and dramatic golden-rimmed clouds, sense of speed and freedom.",
         motion="Fast low aerial glide chasing waves of wind across an endless emerald-green hillside in golden hour: grass ripples in long rolling waves, wildflower patches stream past, cloud shadows and golden light sweep over the slope, the camera moves swiftly forward with smooth cinematic motion; exhilarating and free."),
    dict(id="s19", target_frames=91, gen_len=97,
         scene="High aerial wide view of a deep green mountain valley at golden hour: a silver ribbon of river winding through forests and meadows, a sea of clouds drifting away toward a glowing distant horizon, layered mountain ridges fading into soft golden light, sunbeams piercing the clouds, vast and peaceful.",
         motion="High aerial glide over a deep mountain valley: the river glints and winds below, clouds drift slowly away beyond the distant ridges as if carrying worries away, sunbeams fan across the horizon, the camera floats smoothly forward and upward; serene and expansive."),
    dict(id="s20", target_frames=126, gen_len=129,
         scene="Sunset over layered mountains: a glowing orange, pink and purple sky filled with dramatic softly lit clouds, golden light bathing the ridges, valleys filled with a warm haze, a flock of small birds flying home in a loose V shape across the sky, rich warm cinematic colors, peaceful and nostalgic.",
         motion="Wide cinematic sunset shot over layered mountains: the glowing clouds drift slowly and shift in color from gold to orange and pink, warm light fades gently on the ridges, a few small birds fly smoothly across the sky toward the distance, the camera pans very slowly across the horizon."),
    dict(id="s21", target_frames=125, gen_len=129,
         scene="A calm mountain pond at sunset: mirror-like water reflecting a fiery pink-orange sky and glowing clouds, silhouetted reeds and cattails along the edge, a few floating lotus leaves, soft warm mist above the water, distant mountain silhouettes, golden-blue dusk mood, serene and poetic.",
         motion="Slow cinematic glide across a calm mountain pond at sunset: gentle ripples spread across the mirror-like water and sway the reflection of the fiery pink-orange sky, reeds and cattails sway softly on the bank, warm mist floats above the surface, the camera moves slowly sideways."),
    dict(id="s22", target_frames=102, gen_len=105,
         scene="Close view of a mountain pond at dusk: glowing red, orange and pink sunset clouds mirrored perfectly in the pond water, floating lotus leaves and water grass, silhouetted reeds, golden ripples spreading across the surface, warm afterglow, deep reflections of the sky, rich and colorful.",
         motion="Close slow shot of a mountain pond at dusk: the fiery sunset clouds are reflected in the water while gentle golden ripples spread slowly across the surface, the reflection shimmers and drifts, lotus leaves bob softly, reeds sway in the foreground, the camera pushes in very slowly."),
    dict(id="s23", target_frames=99, gen_len=105,
         scene="Peaceful mountain village at dusk: a few small wooden farmhouses with warm glowing windows along a valley path, a rustic wooden fence, several fluffy white sheep with small copper bells grazing calmly on the twilight hillside, thin chimney smoke curling upward, birds returning to roost, soft purple-blue and warm amber dusk sky, cosy and nostalgic.",
         motion="Quiet dusk shot of a peaceful mountain village: several white sheep graze slowly and gently on the hillside, small copper bells around their necks swaying, warm window lights glow softly, thin chimney smoke curls upward, small birds glide home across the purple-amber sky, the camera pushes in very slowly."),
    dict(id="s24", target_frames=40, gen_len=41,
         scene="Twilight mountain landscape fading into starry night: soft dark blue mountain silhouettes, a last warm amber afterglow along the horizon, the first bright stars appearing in a deep clear indigo sky, a few thin clouds drifting, calm and peaceful, minimal and beautiful.",
         motion="Calm twilight landscape gradually falling into a starry night: the last warm amber glow along the horizon slowly fades, stars twinkle softly in the deep indigo sky, thin clouds drift slowly, the camera holds almost still with a gentle drift; peaceful ending."),
]

# 18 句歌词屏幕时间（依据 ASR 词级时间；稍微提前 0.15–0.25s 入场、延后 0.25–0.35s 退场）
LYRICS = [
    dict(id="L01", start=8.85, end=12.95, main="清晨翻过一道", accent="青青山梁", en="mountain ridge"),
    dict(id="L02", start=13.45, end=17.55, main="露水打湿我的", accent="旧布鞋帮", en="dew"),
    dict(id="L03", start=18.05, end=22.10, main="松林抖落一夜", accent="浅浅月光", en="pine moonlight"),
    dict(id="L04", start=22.68, end=26.85, main="溪水叮咚", accent="敲醒沉睡村庄", en="stream"),
    dict(id="L05", start=26.60, end=32.00, main="山风跑过的地方", accent="野花一路开放", en="wind wildflowers"),
    dict(id="L06", start=31.75, end=36.65, main="白云落在肩上", accent="像梦一样轻扬", en="clouds"),
    dict(id="L07", start=36.50, end=41.25, main="我追着风奔跑", accent="跑过草坡斜阳", en="running"),
    dict(id="L08", start=41.10, end=44.95, main="把所有烦恼", accent="都丢在山那边藏", en="release"),
    dict(id="L09", start=55.05, end=59.05, main="转过山坳", accent="遇见一片麦浪", en="wheat"),
    dict(id="L10", start=59.72, end=63.85, main="布谷声声", accent="催着夏风飞扬", en="summer breeze"),
    dict(id="L11", start=64.28, end=68.35, main="摘片树叶", accent="吹成年少模样", en="leaf"),
    dict(id="L12", start=68.95, end=72.95, main="一路小跑", accent="惊起一地花香", en="butterflies"),
    dict(id="L13", start=72.82, end=78.05, main="山风跑过的地方", accent="野花一路开放", en="wind wildflowers 2"),
    dict(id="L14", start=77.90, end=82.70, main="白云落在肩上", accent="像梦一样轻扬", en="clouds 2"),
    dict(id="L15", start=82.62, end=87.35, main="我追着风奔跑", accent="跑过草坡斜阳", en="running 2"),
    dict(id="L16", start=87.20, end=91.05, main="把所有烦恼", accent="都丢在山那边藏", en="release 2"),
    dict(id="L17", start=101.28, end=105.80, main="黄昏坐在石上", accent="看晚霞落进池塘", en="sunset pond"),
    dict(id="L18", start=105.70, end=109.85, main="听远处牧铃", accent="一声一声回家乡", en="bells home"),
]

# 字幕分两段显示（主句 / 强调句），避免单行过长；每句内每个字依次入场
def lyric_display_parts(line):
    if line["id"] in ("L05", "L06", "L07", "L08", "L13", "L14", "L15", "L16", "L17", "L18"):
        return [(line["main"], "main"), (line["accent"], "accent")]
    return [(line["main"] + line["accent"], "single")]


if __name__ == "__main__":
    cum = 0
    for s in SHOTS:
        print(s["id"], cum, cum + s["target_frames"], s["target_frames"], s["gen_len"], s["gen_len"] >= s["target_frames"], (s["gen_len"] - 1) % 8 == 0)
        cum += s["target_frames"]
    print("TOTAL", cum, "expected", TOTAL_FRAMES)