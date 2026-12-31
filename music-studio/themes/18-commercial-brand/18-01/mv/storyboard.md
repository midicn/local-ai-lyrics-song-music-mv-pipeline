# 分镜表 · 18-01 电商广告 Hook·新品上架（新品上架 / New Arrival）

- 成片规格：1280×704 @ 24fps，7 镜 × 4s ≈ 28.0s；MP4 H.264 yuv420p + AAC 320k
- 音乐（best-pick）：minimax-music-3 MiniMax Music 3（open）；取 `models/minimax-music-3/master.wav` 前 28.0s
- 歌词对齐：9/9 行被唱到（覆盖率 100%，门禁 PASS）；本 MV 片段内显示 9 句实际演唱字幕；缺失行 []
- 关键帧模型：Z-Image Turbo (z_image_turbo_nvfp4, 8 steps)；视频模型：LTX-2.5 22B distilled NVFP4 (two-stage i2v, 1280x704)
- 画面方向：新品上架广告：明亮粉橘色棚拍，女生手持新品在彩色几何布景中旋转展示，快切产品特写、开箱、彩带与水花、价格牌和点击下单的动效贴纸。
- 色彩：珊瑚粉、活力橙、柠檬黄、奶油白，高饱和明快；风格：干净商业棚拍灯光，动态图形贴纸与快节奏卡点，16:9 主片并预留 9:16 可裁切

| 镜号 | 时间(s) | 帧数 | 实际字幕 | 画面（关键帧提示词摘要） | 运动 |
|---|---|---:|---|---|---|
| s01 | 0.0–4.0 | 96 | 叮咚 新品来报到 | Bright coral-pink studio set filled with playful colorful geometric blocks and arches, a c | Slow push-in on the model as she smiles brightly and turns the gradient tumbler slightly t |
| s02 | 4.0–8.0 | 96 | 今天下单 明天就微笑 | Close-up product shot of a matte gradient insulated tumbler (coral pink fading to orange)  | The pedestal rotates slowly showing every angle of the gradient tumbler, crisp highlights  |
| s03 | 8.0–12.0 | 96 | 点亮生活 每一秒 | The cheerful 22-year-old Chinese female model with high ponytail in a bright short top spi | The model spins with the tumbler and confetti bursts around her in slow motion, hair and r |
| s04 | 12.0–16.0 | 96 | 叮咚 新品来报到 | Top-down close-up of hands opening a pastel gift box on a cream studio table, revealing th | Slow top-down push-in as the box opens and colorful tissue paper flutters aside, the tumbl |
| s05 | 16.0–20.0 | 96 | 好物上架 手快的人先挑 | High-speed commercial shot of a colorful water splash and glossy ribbons swirling around t | Slow-motion water splash swirls around the tumbler, droplets sparkle and drift, ribbons cu |
| s06 | 20.0–24.0 | 96 | 现在就把快乐打包 | The cheerful 22-year-old Chinese female model with high ponytail in a bright short top hol | Smooth push-in as she presents the tumbler toward camera and laughs joyfully, colorful pap |
| s07 | 24.0–28.0 | 96 | 上新啦！ | Final commercial end-card still life: the matte gradient tumbler and cute aroma diffuser s | Slow push-in on the product lineup as balloons bob slightly and confetti drifts down, soft |

## 实际演唱字幕时间轴（MV 片段内）

| 起始(s) | 结束(s) | 歌词行 | 字幕 |
|---:|---:|---:|---|
| 0.12 | 2.26 | L01 | 叮咚 新品来报到 |
| 2.32 | 4.60 | L02 | 好物上架 手快的人先挑 |
| 4.66 | 7.06 | L03 | 今天下单 明天就微笑 |
| 7.12 | 10.32 | L04 | 点亮生活 每一秒 |
| 14.34 | 16.92 | L05 | 叮咚 新品来报到 |
| 16.98 | 19.34 | L06 | 好物上架 手快的人先挑 |
| 19.40 | 21.40 | L07 | 品质好价 一个都不少 |
| 21.46 | 24.10 | L08 | 现在就把快乐打包 |
| 24.16 | 24.95 | L09 | 上新啦！ |
