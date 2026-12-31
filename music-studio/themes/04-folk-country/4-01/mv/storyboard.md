# 分镜表 · 4-01 城市民谣·走过的路（走过的路 / The Road Behind）

- 成片规格：1280×704 @ 24fps，12 镜 × 4s ≈ 48.0s；MP4 H.264 yuv420p + AAC 320k
- 音乐（best-pick）：minimax-music-3 MiniMax Music 3（open）；取 `models/minimax-music-3/master.wav` 前 48.0s
- 歌词对齐：24/24 行被唱到（覆盖率 100%，门禁 PASS）；本 MV 片段内显示 6 句实际演唱字幕；缺失行 []
- 关键帧模型：Z-Image Turbo (z_image_turbo_nvfp4, 8 steps)；视频模型：LTX-2.5 22B distilled NVFP4 (two-stage i2v, 1280x704)
- 画面方向：城市民谣回忆之旅：男主角背着旧木吉他，走过老车站、梧桐老街、天桥、河堤与老校门，一路回望自己走过的路，穿插演唱镜头。
- 色彩：暖棕、麦色、黄昏金与旧胶片绿；风格：复古 35mm 胶片质感，柔和逆光、轻微颗粒、街头纪实

| 镜号 | 时间(s) | 帧数 | 实际字幕 | 画面（关键帧提示词摘要） | 运动 |
|---|---|---:|---|---|---|
| s01 | 0.0–4.0 | 96 | ♪ | Empty old railway station platform in China at dawn, a green vintage train waiting at the  | Slow steady push-in along the old station platform toward the green train, morning dust dr |
| s02 | 4.0–8.0 | 96 | ♪ | A gentle 26-year-old Chinese man with short black hair, old denim jacket, white T-shirt, c | Slow tracking shot from behind the man as he stands watching the green train slowly pull a |
| s03 | 8.0–12.0 | 96 | 十六岁的车站 背着旧行囊 | Close-up of a worn canvas bag and the neck of a weathered wooden acoustic guitar resting b | Slow tilt up along the old guitar neck and canvas bag, sunbeams shimmer and dust motes dri |
| s04 | 12.0–16.0 | 96 | 十六岁的车站 背着旧行囊 | Old Chinese street lined with plane trees in warm afternoon light, a shoe repair stall wit | Steady tracking shot behind the man as he walks slowly down the old plane-tree street, lea |
| s05 | 16.0–20.0 | 96 | 绿皮火车的窗 装着一整个远方 | A city pedestrian overpass at dusk in China, flowing traffic below with warm light trails, | Slow wide push-in across the pedestrian overpass as traffic light trails stream below, the |
| s06 | 20.0–24.0 | 96 | 绿皮火车的窗 装着一整个远方 | Close-up of a gentle 26-year-old Chinese man's hands holding an old yellowed photo at a ri | Slow push-in on the old photograph held in his hands, river bokeh shimmers behind, a light |
| s07 | 24.0–28.0 | 96 | 父亲沉默的背影 站在月台边上 | A gentle 26-year-old Chinese man in old denim jacket and white T-shirt sitting on a wooden | Slow arc around the man as he strums the wooden guitar, fingers move gently, warm light wr |
| s08 | 28.0–32.0 | 96 | 那一年我以为 远方就是成长 | Golden hour at a river embankment: the gentle 26-year-old Chinese man in old denim jacket  | Slow lateral dolly past the bench at golden hour, river sparkles shimmer, reeds sway gentl |
| s09 | 32.0–36.0 | 96 | 那一年我以为 远方就是成长 | Old school gate with weathered brick pillars and a brass plaque, late afternoon golden sun | Slow push-in toward the old school gate, golden leaves flutter down, dappled light moves g |
| s10 | 36.0–40.0 | 96 | 走过的路 有风有雨有阳光 | A gentle 26-year-old Chinese man in old denim jacket and white T-shirt with a wooden guita | Tracking shot following behind the man walking at a slow steady pace, long shadow sways wi |
| s11 | 40.0–44.0 | 96 | 每一步都算数 每道疤都是奖赏 | Performance close-up: the gentle 26-year-old Chinese man in old denim jacket and white T-s | Slow push-in on the singing man at night, warm lamp halo glows, his fingers strum the guit |
| s12 | 44.0–48.0 | 96 | 每一步都算数 每道疤都是奖赏 | Final wide shot: a long road leading out of an old Chinese town toward golden hills at sun | Very slow pull-back as the man walks forward along the golden road toward the sunlit hills |

## 实际演唱字幕时间轴（MV 片段内）

| 起始(s) | 结束(s) | 歌词行 | 字幕 |
|---:|---:|---:|---|
| 11.86 | 16.60 | L01 | 十六岁的车站 背着旧行囊 |
| 17.96 | 22.70 | L02 | 绿皮火车的窗 装着一整个远方 |
| 23.56 | 28.14 | L03 | 父亲沉默的背影 站在月台边上 |
| 30.00 | 34.60 | L04 | 那一年我以为 远方就是成长 |
| 36.06 | 40.34 | L05 | 走过的路 有风有雨有阳光 |
| 42.14 | 44.95 | L06 | 每一步都算数 每道疤都是奖赏 |
