# 本地 11 个图像生成模型 × 3 主题美女人脸 全量对比

- 测试日期：2026-12-16
- 环境：本地 ComfyUI v0.49.1，RTX 5090 Laptop，全部本地权重、离线推理
- 规格：1024×1024，11 个模型 × 3 个主题 × 3 个随机种子 = 99 张，全部生成成功（99/99 有输出文件）
- 同一主题下所有模型使用完全相同的正向提示词、负向提示词和 seed（202612161/2/3）
- 主题：古风·汉服美人 / 现代·都市时尚 / 奇幻·精灵公主
- 耗时口径：包含文本编码、采样、VAE 解码、PNG 保存；首张含权重加载冷启动（+3~12s），下表取缓存后的中位耗时

## 一、速度（缓存后中位耗时）

| 模型 | 中位耗时 | 单张速度评价 |
|---|---:|---|
| SenseNova U1.6 (8-step LoRA) | 3.1s | 最快，和 H3 并列 |
| MiniMax H3 Image (NVFP4, 6-step) | 3.1s | 最快档 |
| Z-Image Turbo (NVFP4, 8-step) | 4.6s | 极快 |
| Qwen-Image 2.1 Turbo (int8) | 5.3s | 快且质量高 |
| FLUX.3 Klein (NVFP4, 15-step) | 7.5s | 较快 |
| Ming Image 0.1 Design (int8, 12-step) | 7.6s | 较快 |
| Krea 2 Turbo (NVFP4, 8-step) | 12.1s | 中等 |
| Qwen-Image 2.1 Base (int8, 25-step) | 13.6s | 中等偏慢，但质量最高 |
| MOSS Image (int8, 25-step) | 18.2s | 偏慢 |
| Ideogram 4 (int8, 20-step, 双模型) | 27.4s | 慢 |
| Fibo 2.0 Dev (int8, 30-step) | 31.8s | 最慢 |

## 二、综合画质排名（美女人脸：自然度 / 细节 / 五官稳定性 / 美感）

| 档位 | 模型 | 一句话结论 |
|---|---|---|
| S | Qwen-Image 2.1 Base | 画质天花板：皮肤纹理、发丝、五官结构最自然，三个主题都稳，跨 seed 身份一致性最好 |
| A+ | Qwen-Image 2.1 Turbo | 约 5 秒拿到接近 Base 的质量，短剧关键帧性价比第一 |
| A+ | SenseNova U1.6 | 3 秒一张，商业人像质感很漂亮；缺点是跨 seed 脸会换，角色一致性需靠同 seed/图生图锁 |
| A+ | MOSS Image | 商业美颜感最强之一，精灵公主尤其惊艳；皮肤偏奶油磨皮，个别眼神略不自然，18 秒偏慢 |
| A | FLUX.3 Klein | 皮肤肌理/毛孔最真实、最有胶片摄影感；但脸型不够"甜美国产审美"，不同 seed 间长相漂移明显 |
| A | Krea 2 Turbo | 同主题下脸最稳定、甜润干净；偏磨皮 AI 感，12 秒性价比一般 |
| A/B+ | Z-Image Turbo | 甜妹/娃娃感，古风和现代很讨喜；精灵主题高饱和绿眼偏 CG，皮肤偏塑料 |
| A/B+ | MiniMax H3 Image | 电影剧照质感、骨相高级；跨 seed 是 3 张不同的脸，精灵 #2 侧脸下颌略失真，现代 #3 出现左右白边 |
| B+ | Fibo 2.0 Dev | 暖调胶片自然感，五官有故事感；31 秒太慢，分辨率细节略软 |
| B | Ming Image 0.1 Design | 风格化/设计感强，国风有工笔画氛围；精灵主题偏 CG 娃娃，绿眼和唇色过饱和 |
| 不推荐 | Ideogram 4 | 古风/精灵有原始胶片感，但现代主题 3 张全被模型内置 safety filter 拦截（改写极简提示词仍拦截），27 秒且权重为非商用许可 |

## 三、分主题结论

### 1. 古风·汉服美人
- 第一梯队：Qwen-Image 2.1 Base > Qwen-Image 2.1 Turbo ≈ SenseNova U1.6
- Qwen Base #3 的毛孔、碎发、眼神最耐看；SenseNova 最"精致偶像感"但皮面偏光滑；MOSS 很仙但略显网红脸；Ming 国风韵味特别但偏绘画。
- 避坑：H3 骨相偏成熟、不是传统甜美汉服脸；Krea 2 #1 角度略僵。

### 2. 现代·都市时尚
- 第一梯队：Qwen-Image 2.1 Base > Qwen-Image 2.1 Turbo / Krea 2 Turbo / SenseNova U1.6
- Qwen Base 最像真实棚拍杂志片；Krea 2 脸最稳定甜润；SenseNova 打光最精致；H3 Image #1/#2 质感最"大片"，但 #3 白边翻车、整体偏凌厉。
- FLUX.3 Klein 肌理真实但脸偏"高级模特"不够甜；Z-Image 很柔美但略糊。
- Ideogram 4 该主题全部输出"Image blocked by safety filter"灰色占位图，不可用。

### 3. 奇幻·精灵公主
- 第一梯队：Qwen-Image 2.1 Turbo ≈ Qwen-Image 2.1 Base > MOSS Image ≈ SenseNova U1.6 ≈ FLUX.3 Klein
- Qwen 两张最像奇幻电影真实剧照，身份稳定；MOSS 最"仙"、银发与头饰细节华丽，但 #2 眼神略斜；FLUX 最像实拍胶片，但不够仙气；SenseNova 三张脸不同但都漂亮。
- Z-Image / Ming 都偏二次元娃娃感（绿眼饱和、塑料皮）；H3 #2 侧面骨相有瑕疵。

## 四、短剧关键帧的配置建议

1. **主力批量出图：Qwen-Image 2.1 Turbo**（5.3s/张）。质量接近 Base，跨 seed 人脸稳定，适合一个角色的多镜头关键帧。
2. **特写/海报精修：Qwen-Image 2.1 Base**（13.6s/张）。眼睛、肤质、发丝明显更耐放大，主角高光镜头用。
3. **快速草图/风格探索：SenseNova U1.6**（3.1s/张）。商业美感强、速度最快；但换 seed 会换脸，要固定同一 seed 或走图生图锁角色。
4. **仙侠/古偶海报备选：MOSS Image**（18.2s）或 **FLUX.3 Klein**（7.5s，真实肌理）。
5. **不建议进主力流程**：Ideogram 4（安全过滤不可控 + 非商用 + 慢）、Fibo 2 Dev（32s 太慢）、Ming Image（风格化过强）。

## 五、异常与备注

- Ideogram 4 现代主题 3 张 + 2 次改写提示词重试全部返回 1024×1024 灰底英文 "Image blocked by safety filter"（纯灰图，非模型正常输出），因此现代主题无有效样本。
- MiniMax H3 Image 现代 #3 输出四周（左右）带纯白竖向留白，属模型构图翻车；精灵 #2 侧脸下颌线略畸形。
- 其余 10 个模型 27 张/模型全部正常。
- 商用许可提醒：Ideogram 4 权重为非商用；Krea 2 为社区许可（有收入条款）；MiniMax H3 为 MiniMax 社区许可（含地域/商业条款）；正式商用前请再核对对应 LICENSE。

## 六、文件结构

- `总览_古风汉服美人.png` / `总览_现代都市时尚.png` / `总览_奇幻精灵公主.png`：每个主题 11 行（模型）× 3 列（seed）总览拼图
- `guofeng/`、`xiandai/`、`qihuan/`：99 张 1024×1024 原始 PNG，命名 `{模型}__s{1..3}.png`
- `图像模型全测_99张原图.zip`：全部原图打包