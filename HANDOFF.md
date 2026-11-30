# Cat Online Club｜Agent 交接文档

更新时间：2026-11-30（北京时间）  
用途：让下一位 agent 从已有成果继续开发，重点推进猫咪造型、模型质量与后续动作。

## 当前接手状态：只保留圈选的坐姿橘猫团子

用户最新要求：除了截图红框里的坐姿橘猫，其余猫咪都移除。当前 GitHub 代码已改为只加载 `tabby-house-cat-refined.glb`（团子），居民数量和档案均为 1。默认入口及旧 `?review=round` 链接均不再创建其他居民；栗子、静态新猫、原版几何猫入口均已移除。第三人称与散步禁用；保留团子坐姿待机与抚摸、庭院、日夜、暂停、地图和拍照。亲密度仍读取原团子的 localStorage 键 9。

喷泉上的猫咪雕像作为固定场景装饰保留；`classic/` 与独立 `cat-review/` 作为历史样板保留，但不从主庭院提供新猫评审入口。历史模型文件和源资产未删除。

本轮完成 JS 语法检查、diff 检查；浏览器兼容渲染确认仅显示团子，档案只有一项，抚摸亲密度从 20 到 25。原 Sites 项目在当前连接返回 project_not_found，未更新原线上链接；后续若要发布先恢复该项目访问，不能声称 GitHub 推送会自动更新 Sites。

下文为此前交接记录，其中“优先评审新建圆脸猫”等建议已被本条用户指令取代。

## 1. 用户目标与偏好

项目是可在 Web 中交互的「户外猫咪小镇 / 猫咪共享庭院」。参考图是金色午后的温暖庭院：木屋、中央凉亭与猫咪喷泉、石板路、繁茂花草、猫爬架、溪流与木桥，以及木质暖色 UI。最初做 2.5D，随后升级为真实 3D。

用户最关心猫咪是否好看、自然。此前反馈：
- 早期几何体猫咪太假。
- 半写实猫背部花纹不自然，尾巴过长，希望猫能动起来。
- 后来引入的橘白四足猫仍被评价为丑：参考截图可见体态瘦长、背部起伏突出、眼睛显得突兀。
- 用户同意继续改造型。当前最新成果是重新制作的圆脸橘白猫静态评审版，尚未获得用户对最终外观的明确验收。

执行原则：先把同一只真实模型的正面、侧面、背面和庭院实机效果做好，再进入骨骼动画。不要仅用概念图片代替模型成果，也不要仅以验证脚本通过判断猫咪好看。

## 2. 代码与预览入口

| 项目 | 地址 / 状态 |
| --- | --- |
| GitHub 仓库 | https://github.com/luiszhangrunlei-code/catonline-club |
| 完整代码分支 | prototype/static-cat-review |
| 草稿 PR | https://github.com/luiszhangrunlei-code/catonline-club/pull/1 |
| 初始完整快照提交 | 02579975235fe9c3dec8afc3d55d13364355052f |
| 最新猫咪评审页 | https://catonline-little-town.bronzeholly5.chatgpt.site/cat-review/ |
| 新猫咪放入庭院 | https://catonline-little-town.bronzeholly5.chatgpt.site/?review=round |
| 普通 3D 庭院 | https://catonline-little-town.bronzeholly5.chatgpt.site/ |
| 早期 2.5D 版本 | https://catonline-little-town.bronzeholly5.chatgpt.site/classic/ |

保存代码时仓库原本为空，main 仅做了 README 初始化；完整项目在上述独立分支，PR 尚未合并。本交接文件会追加到同一分支，因此分支 HEAD 将晚于“初始完整快照提交”。

上述预览此前为仅拥有者可访问的 Sites 项目，新 agent 或其他账号未必能直接打开；无法访问时先用仓库本地运行，不要擅自修改访问权限。

## 3. 接手和本地运行

```sh
git clone --branch prototype/static-cat-review https://github.com/luiszhangrunlei-code/catonline-club.git
cd catonline-club
python3 -m http.server 8000 --directory dist
```

访问：
- http://localhost:8000/cat-review/
- http://localhost:8000/?review=round
- http://localhost:8000/

这是原生 HTML / CSS / JavaScript 静态项目，使用随仓库提交的 Three.js r170（0.170.0），无 npm 构建步骤、无后端和数据库。通过 HTTP 打开，避免直接双击 HTML 造成模块加载问题。不要为了继续改模型重写整个前端框架。

## 4. 文件地图

| 文件 / 目录 | 用途 |
| --- | --- |
| README.md | 各阶段功能、制作方式与验证记录；早期段落不一定代表最新样板的状态 |
| dist/index.html | 3D 庭院页面入口 |
| dist/app3d.js | UI、猫咪卡片、互动、第三人称、日夜、暂停、档案与地图等逻辑 |
| dist/world.js | 三维场景、模型加载、镜头、猫咪状态与动画控制 |
| dist/three-ui.css | 3D 庭院 UI |
| dist/software-renderer.js | 无 WebGL 时的 Canvas 软件渲染兼容层 |
| dist/cat-review/ | 最新静态猫咪评审页、样式、脚本及四张实模渲染图 |
| dist/models/ | 运行用 GLB 与 CREDITS.md 授权说明 |
| dist/vendor/ | Three.js、GLTFLoader、OrbitControls、工具与许可证 |
| dist/classic/ | 保留的早期 2.5D 庭院 |
| source-assets/ | Blender 可编辑源文件、原始模型与贴图 |
| tools/ | Blender 制作脚本和模型验证脚本 |

亲密度保存在浏览器 localStorage（3D 版本键名 catonline-town-3d），不是账号数据。

## 5. 三类猫咪必须分清

| 版本 | 文件 | 实际能力与限制 |
| --- | --- | --- |
| 最新圆脸橘白猫 | round-cat-static.glb | 新建静态网格；无骨骼、无动画，当前用于外观评审 |
| 四足猫「栗子」 | chestnut-rigged-cat.glb | 32 关节，保留 Idle / Walk / Trot / Run / Sit / Meow；可在庭院控制，但造型是用户此前不满意的版本 |
| 坐姿猫「团子」 | tabby-house-cat-refined.glb | 坐姿 morph 动画：呼吸、转头、点头、摆尾、动耳；不能当四足行走模型使用 |

普通庭院还保留早期程序化猫咪。最新静态猫不会自动替换全部居民，仅在 ?review=round 模式加入；UI 使用 staticReview 标记禁用其抚摸和跟随，不能把它说成已经会走路。

栗子基础资产来自 vinish.dev 的 Orange Tabby，CC BY 4.0；团子基础资产来自 Mint 的 Tabby House Cat，项目记录为 CC0。继续修改或发布时保留 dist/models/CREDITS.md 及页面已有署名。正式使用前如更换素材，重新确认许可。

## 6. 最新猫咪具体怎么做的

制作脚本：tools/build_round_cat.py  
编辑源文件：source-assets/round-cat-static.blend  
运行模型：dist/models/round-cat-static.glb  
贴图：source-assets/round-cat-coat.png、round-cat-normal.png

流程：
1. 在 Blender 内以基础体块搭出躯干、头部、面颊、肩胯、四肢、脚掌和尾巴。
2. 合并身体，通过体素重建、平滑、细分和减面形成连续表面。
3. 眼窝内凹，单独制作杏仁眼、虹膜、瞳孔、眼睑和微小高光；补耳廓、鼻口、胡须与趾缝。
4. 以物体空间生成橘白色块和虎斑，再烘焙颜色与短毛法线到贴图，导出嵌入贴图的 GLB。
5. 用同一模型渲染 hero / front / side / back 四张图；独立网页同时提供真实 GLB 旋转查看。

当前约 181,038 三角面，GLB 约 6.46 MB（十进制）。这是单猫评审资产，不能直接据此假定适合十几只同屏；批量替换前需减面、纹理预算与性能评估。

GitHub 中 round-cat-static.blend 使用 Blender 支持的无损 gzip 压缩以满足上传限制，文件名仍为 .blend。解压内容已与原始源文件核对一致。其他源文件正常保留。

注意：该建模方法仍包含较多程序化体块和规则花纹。新版本是待验收成果，不应承诺已经达到参考游戏的美术质量；如轮廓、眼神或花纹仍僵硬，需要实际雕形和材质调整。

## 7. 制作与验证命令

先确认 Blender 与 Python / NumPy 可用；仓库未提供锁定的完整美术工具环境。

```sh
# 最新静态猫：会覆盖模型、贴图、Blender 文件和四张评审渲染图
blender -b -t 4 --python tools/build_round_cat.py
python3 tools/verify_round_cat.py

# 旧坐姿猫：如确实需要继续维护该版本
blender -b -t 4 --python tools/refine_cat.py
python3 tools/verify_cat.py

# 旧四足骨骼猫
blender -b -t 4 --python tools/build_walking_cat.py
python3 tools/verify_walking_cat.py
```

不要在手工精修 .blend 后直接重跑建模脚本而丢失修改；先保存工作副本或提交，再明确使用脚本重建还是手工编辑。

最新静态验证脚本检查：没有 skins / animations、顶点和法线数值有限、三角面预算、嵌入贴图、评审图片存在、导出不含摄影棚地面。它不能证明造型、UV 或实际画面质量，也不证明四张图与最新 GLB 已自动同步。

此前已做 JS 语法、模型结构及浏览器交互检查。原验证环境无法创建 WebGL，上述浏览器检查主要使用软件兼容渲染；完整 GPU 材质、阴影和性能仍需在支持 WebGL 的设备实测。本交接轮仅核对仓库文档与关键源码，没有重新完成全部视觉验收。

## 8. 建议下一轮工作

优先级 1：评审最新静态猫。
- 先看 /cat-review/ 四个角度和实时旋转，再看 /?review=round 庭院尺度与光线。
- 重点检查圆脸是否自然、眼球是否突出、口鼻是否像猫、肩背是否平顺、四足比例和落地是否可信、尾巴是否过长、背部花纹是否像规则条码或马鞍。
- 别只换贴图掩盖体态问题；形体有问题先改网格。
- 每次造型修改同时更新 GLB 和四个角度，交付真实模型截图供用户判断。

优先级 2：外观得到认可后制作骨骼动作。
- 先整理可变形拓扑，再绑定脊柱、颈头、四肢、尾巴；保留自然关节方向。
- 首先做 Idle 和 Walk，验证足部接地、步幅与位移速度；再补 Sit 和互动动作。
- 骨骼变形不能靠整体上下晃动冒充；不要把静态猫直接设为可跟随。
- 当前 verify_round_cat.py 明确禁止 skins / animations，进入动画阶段必须另建或更新验证方案，并同步状态文案。
- 接入现有 world.js / app3d.js 的动作与暂停逻辑，避免另起一套冲突控制。

优先级 3：同屏性能与场景品质。
- 确定少量可复用的高质量猫咪资产、合理面数和纹理尺寸，再扩大居民数量。
- 检查 WebGL 与软件回退、桌面与触屏、模型加载失败、选择/定位、暂停/恢复、第三人称、截图等。
- 场景仍是布局和交互原型，与用户参考图的美术丰富度存在差距。

以上是接手建议，不代表用户已经授权采购模型、合并 PR、公开预览或部署新版本。继续根据用户下一条指令落实范围。

## 9. 版本与环境注意事项

完整源代码保存时核对了 44 个文件的 Git blob SHA；本交接文档是新增第 45 个文件。不要只拉 main 后误以为项目仍为空。

之前的本地路径为 /workspace/sites/catonline-town/.sites-checkout，属于旧执行环境，下一位 agent 不应假定它一定存在。以 GitHub 分支为可迁移基线。

若继续维护现有 Sites 预览：
- 项目 ID：appgprj_6b0d4758da6c819183fb0bc53fcf2cbd
- 原 Sites 源快照：4ff254dfd88b2c69b65aa5475982a2c985323823
- GitHub 与 Sites 使用不同的源仓库和提交历史；GitHub 保存不会自动更新该预览。
- GitHub 快照有意排除了原服务专属 .openai/hosting.json；不能直接假定仓库携带有效部署绑定。
- 如需更新预览，先检查当前 Sites 状态并按其工作流操作。不要保存或传播任何旧的短期凭证。

## 10. 可直接给下一位 agent 的开场任务

请接手 Cat Online Club。先拉取 prototype/static-cat-review 分支，阅读 HANDOFF.md、README.md 和 dist/models/CREDITS.md，运行 dist/。当前重点是最新 round-cat-static.glb 的外观质量：请在四个角度和实际庭院中检查体态、眼睛、背部花纹、尾巴及四肢，沿用已有成果继续优化。最新猫尚无骨骼动画；先展示真实模型的外观改进，得到确认后再做自然步行。保留已有庭院交互与历史样板，不擅自合并 PR、改变访问权限或发布生产。
