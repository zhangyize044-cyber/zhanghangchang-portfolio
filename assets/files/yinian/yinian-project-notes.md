# 一念 · 云水间

> 一座由水墨粒子生成、由小墨灵陪伴、由路过的人互相留灯的安静小山。

不必注册，不必倾诉，也不必表现得很好。接一盏陌生人的灯，在山里坐一会儿，再为下一个人留一盏。

本项目不是宗教服务、医疗服务、心理治疗或 AI 陪聊。核心体验不依赖 AI；声音默认关闭；纸船内容只留在本地；没有在线人数、点赞、排行榜和私聊。

---

## 当前状态

第一至第四阶段的开发模块已经跑通：

- 43 / 43 Playwright 测试通过（Edge / Chromium）
- axe-core WCAG 2.1 A/AA：山门、接灯、选景、场景、共坐、睡前安抚、一扇窗与投稿表单、公共共坐池均无 serious / critical 违规
- 生产构建通过（Next.js 15.5.6）
- 真实匿名留灯 A → B 传递测试通过
- 真实 PNG 分享卡：1080 × 1440，非网页截图
- 三场景、十种小墨灵动作、十五层环境声、纸船、山水档案、删除与撤回均已接入
- 25 / 45 分钟共坐、夜灯模式、松涛 / 竹叶 / 雪落三层新音景
- 双人同坐：真实链接、最多两人、同步听雨 / 倒茶 / 点灯；没有聊天、语音、视频
- 公共共坐池：默认最多 8 人，坐满真实排队，离开后按顺序递补；没有聊天、没有假人数
- 场景 dock 收为 4 项（山声 / 纸船 / 留灯 / 更多），档案、一扇窗、分享卡、帮助收进“更多”
- 分享卡支持下载 PNG，并可打开打印窗口“打印 / 另存 PDF”
- 非医疗睡前安抚：慢呼吸 50 秒，明确不承诺治疗失眠
- 山中一扇窗：4 扇编辑窗、二十四节气窗、审核制投稿；待审内容不公开
- 帮助 / 状态 / 支持 / 服务条款 / 更新日志 / 匿名反馈已可访问；匿名反馈不收集联系方式
- 浏览器未捕获错误会自动进入审核台；手动反馈可附 ≤1MB 截图与诊断
- 提供单实例 `Dockerfile` / `docker-compose.yml` 与 GitHub Actions CI（Docker 本机未实跑）
- Windows 本地预览通过计划任务/启动项自启，日志在 `logs/`
- 分享卡六构图有视觉基线，200% 等效宽度下帮助与共坐面板无横向溢出
- 灯、窗、反馈、房间快照、公共池座位/队列写入 SQLite WAL；`pnpm backup` / `pnpm restore`
- 一扇窗的雨、雪、雾、星光、鸟与灯是实时动画；三张选景预览也会动；减少动态效果时静止
- 场景停留 35 秒后出现墨灵呼吸光晕、纸上浮尘和更柔的纸面淡出；留灯回执也有墨色浮现与灯印呼吸
- “更多”里新增 15 秒循环信片《云朵上的小镇》：云鲸、风精灵、茶杯公交、蒲公英电梯、星星农场、邮局、船头小花
- 移动端、断线、无音频、减少动态效果均有降级路径
- 30 秒合成研究：真实浏览器 22.2s / 21.7s 路径 + 5 位 AI 模拟受访者；**明确不计入真人验收**

> 30 秒合成研究不是真人访谈。它只用于发现下一轮真人测试该问什么，不能勾掉验收第 12 条。详见 [`docs/SYNTHETIC-30S-STUDY.md`](docs/SYNTHETIC-30S-STUDY.md)。

预览地址（本地生产服务）：

**http://127.0.0.1:3100**

分享回流链接：`http://127.0.0.1:3100/?from=lamp`（直接进入接灯，不经过介绍页）

> 这里没有远程部署链接。项目没有可用的云端存储凭据，因此没有伪造一个“已上线”地址。部署方式与需要的存储替换见下文。

真实分享卡示例（Canvas 重新绘制并导出的 PNG，不是网页截图）：

![分享卡示例](docs/share-card-example.png)

---

## 为什么它不只是“一个水墨风页面”

### 1. 一笔入山

首次进入时，用户可以留下一笔。这一笔会被归一化成一组坐标，只留在本地，之后成为远山中的一线墨，也会出现在分享卡里。它不是为了“生成一张画”，而是让这座山真的记住一个不想说话的人来过。

### 2. 灯有来路

陌生人留下的灯不是从数据库里弹出来的一句文案。它会以灯、叶、纸船或小星的方式从山门到达，接收页会说明它“从哪一处风景的方向来”。没有真实灯时，明确标注“云水间欢迎灯”，不伪装真人。

### 3. 留白会呼吸

场景 35 秒无操作后，工具条和说明退到雾里，小墨灵自己趴下休息，画面继续轻微呼吸。它不会弹提醒、不会催促、不会用“你已停留 N 分钟”制造压力。

### 4. 声从物来

声音不是一排漂浮的滑块，而是绑定在画中物件上：

- 推窗改变雨声远近和滤波
- 搅茶让炉火与水声起来
- 拨水触发水纹与短促水声
- 摇风铃改变铃声频次
- 点灯、留灯触发一记颂钵余音

十五层声音独立可调，默认全部静音，最多保存三套“我的山声”。

### 5. 山会记得，但不催

“山水档案”只记录真实的本地行为：坐过多久、去过哪些风景、折过哪些船、留过哪些灯。没有连续签到、没有断签惩罚、没有“你已 N 天未回来”。纸船可以逐只永久删除，留灯可以撤回。

### 6. 分享卡不是截图

分享卡由 Canvas 重新绘制，六种构图、三种色纸、三种季节纹样，真实导出 1080 × 1440 PNG。画面来自真实场景、时间、天气和视觉种子。没有“AI 分析了你的情绪”。

### 7. 同一座山，两种真实

- 有真实匿名留灯：显示“一位真实匿名访客留下的灯”，并说明“这句由匿名访客从 24 句审核短句里选出”
- 没有真实留灯：显示“云水间欢迎灯 · 来自山”
- 断线：显示系统山灯与清楚的错误说明
- 留灯回执只显示真实接收次数；没有接收就写“还没有人接过”

### 8. 克制的边界

没有自由文本公开、没有私聊、没有关注、没有私信入口、没有付费加速、没有“疗愈承诺”。留灯只允许从 24 条审核短句中选一句。

---

## 体验流程

```text
BOOT
  → INTRO（真实水墨粒子，可跳过，2.5–3 秒）
  → HOME（唯一主按钮“进来坐一会儿”）
  → TRACE（首次可留一笔；可跳过）
  → RECEIVE_LAMP（接真实匿名灯 / 明确标注的系统灯）
  → SELECT_SCENE（三幅活的景，不是功能卡片）
  → IMMERSE（自由停留、六处画中互动、声景）
      ├─ PAPER_BOAT（可选，本地）
      ├─ SOUND（默认静音）
      ├─ ARCHIVE（本地档案）
      ├─ SHARE（真实 PNG）
      └─ LEAVE_LAMP（24 条预设短句 + 4 种载体）
  → KEEPSAKE（留灯回执 / 分享卡）
  → RETURN（回到场景，9 秒后自动收束）
  → IMMERSE
```

异常分支：`INTRO_SKIPPED`、`NO_REAL_LAMP`、`OFFLINE`、`AUDIO_BLOCKED`、`REDUCED_MOTION`、`LOW_PERFORMANCE`、`RATE_LIMITED`、`SAFETY_FALLBACK`。`AI_UNAVAILABLE` 在本版本中是无操作：没有 AI 依赖，所以不会阻断流程。

---

## 三个场景

| 场景 | 六层视觉 | 六处互动 | 声音 |
|---|---|---|---|
| 檐下听雨 | 宣纸纹理 / 远山 / 屋檐窗框 / 雨帘石阶 / 茶炉与小墨灵 / 雨雾与季节粒子 | 推窗、接雨滴、搅茶、点灯、数檐滴、摸小墨灵 | 细雨、檐滴、炉火、远雷、颂钵 |
| 溪边看水 | 宣纸纹理 / 远山倒影 / 溪岸与石桥 / 溪水、水草、石头 / 纸船与小墨灵 / 水雾与飞鸟 | 拨水、放纸船、移叶子、跳石、看倒影、摸小墨灵 | 溪流、夜虫、鸟鸣、纸张、颂钵 |
| 云上等风 | 宣纸纹理 / 远岛与天光 / 云海与浮石 / 风铃、纸鸢、飞鸟 / 小墨灵与灯 / 云气与风迹 | 拖云、摇风铃、放纸鸢、跟飞鸟、调天光、摸小墨灵 | 风、风铃、鸟鸣、远笛、颂钵 |

每个场景都有三套天气色调、四种自然光景、季节植物、独立分享卡构图与低性能降级；不是换背景、换标题和换颜色。

---

## 小墨灵

小墨灵是一团有笔尖尾巴的湿墨，不是弹窗助手。它有十种可辨识状态：

`待机`、`眨眼`、`招手`、`走动`、`坐下`、`呼吸`、`趴着休息`、`接收灯`、`递出灯`、`挥手告别`

每种状态包含进入、循环、退出；不同场景有不同随身物：檐下抱茶碗、溪边拿小桨、云上牵纸鸢线。它不频繁说话，不遮挡内容，不反复索要点击。用户离开时它只挥手。

---

## 技术栈

| 层 | 实现 |
|---|---|
| 前端 | Next.js 15 App Router、TypeScript、React 19 |
| 场景与粒子 | Canvas 2D 实时绘制（真正逐帧生成） |
| UI 动效 | CSS + 原生动画，尊重 `prefers-reduced-motion` |
| 状态机 | XState 5 |
| 声音 | Web Audio API 程序化声景（无外部音频素材） |
| 数据 | Next.js Route Handlers + 匿名 HTTP-only Cookie + SQLite WAL 持久化 |
| 分享卡 | 原生 Canvas → `toBlob('image/png')` |
| 测试 | Playwright + axe-core |
| 样式 | 手写 CSS 设计系统（无 Tailwind 依赖） |

### 与原推荐栈的差异

原规格给出 PixiJS / Motion / Lottie / Howler / Supabase / Satori 等推荐。本项目有意选择更小、更可控的实现：

- **Canvas 2D 替代 PixiJS**：所有山水、粒子、小墨灵都是实时程序化绘制；没有用静态图假装粒子。减少了一层运行时和资源加载。
- **Web Audio 替代 Howler.js**：九种以上声景全部程序化合成，避免版权音频素材与自动播放；声音可以绑定到画中物件实时变化。
- **程序化小墨灵替代 Lottie**：十种动作由代码绘制，保证原创且可随场景道具变化；没有第三方动画资产。
- **客户端 Canvas 导出替代 Satori + Sharp**：产生真实 1080×1440 PNG，部署不需要服务端字体或图像二进制。
- **SQLite WAL 持久化替代纯内存/JSON**：灯、窗、反馈、房间快照、公共池座位与队列写入 `data/yunshui.db`，重启不丢；单机内测可备份/恢复。多实例仍需 PostgreSQL / Supabase + PartyKit / Durable Objects。
- **XState** 保留，用于显式管理完整状态机。

---

## 本地运行

需要 Node.js 20+。推荐 pnpm。

```bash
pnpm install
pnpm dev
```

打开 `http://127.0.0.1:3000`。

生产构建：

```bash
pnpm build
pnpm start
```

本项目当前预览运行在 `http://127.0.0.1:3100`（生产构建）。

### 数据位置

匿名灯、窗、反馈与房间快照默认写入 `data/yunshui.db`，已被 `.gitignore` 忽略。想清空做一次干净演示：

```bash
rm -f data/yunshui.db data/yunshui.db-wal data/yunshui.db-shm
```

Windows PowerShell：

```powershell
Remove-Item data/yunshui.db, data/yunshui.db-wal, data/yunshui.db-shm -ErrorAction SilentlyContinue
```

备份/恢复：

```bash
pnpm backup
pnpm restore data/backups/yunshui-xxxx.db
```

详见 [`docs/OPERATIONS.md`](docs/OPERATIONS.md)。

### 审核台

本地预览需要自己设置一个 `YUNSHUI_CURATOR_TOKEN`：

```bash
YUNSHUI_CURATOR_TOKEN=<本地随机字符串> pnpm start -p 3100
```

- 入口：`http://127.0.0.1:3100/curator`
- 本地 token：由启动命令设置，不要提交到仓库
- 仅用于本机演示；不要把这个 token 用在公开部署

生产部署必须设置强随机 `YUNSHUI_CURATOR_TOKEN`。没有配置时，审核台明确显示未开启。

### 部署

当前代码只能先跑**单实例 + 持久磁盘**的内测；不要直接上 Vercel Serverless，否则公共池/房间会丢。

- 内测路线：Render / Railway / Fly.io 单实例 + 持久磁盘
- 正式上线：Vercel + Supabase + PartyKit / Durable Objects
- 完整步骤与成本：[`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md)
- 环境变量模板：[`.env.example`](.env.example)

### 测试

```bash
pnpm test
```

Playwright 配置会：

- 使用系统已安装的 Microsoft Edge（`channel: 'msedge'`）
- 在 `3102` 端口启动独立测试服务
- 通过 `YUNSHUI_DATA_DIR` 使用独立临时数据目录，避免污染演示数据
- 串行执行 18 个场景，输出 HTML 报告到 `playwright-report/`

如果环境没有 Edge，需要安装 Playwright Chromium 或修改 `playwright.config.ts` 的 `channel`。

---

## 目录

```text
app/
  page.tsx                体验入口
  layout.tsx              元信息与全局样式
  globals.css             视觉系统、响应式、动效降级
  privacy/page.tsx        隐私与删除说明
  error.tsx / not-found   异常兜底
  api/lamp/               接灯、留灯、状态、撤回
  api/room/               双人小院创建、SSE、同步动作
  api/windows/            编辑窗、投稿、审核
  api/pool/               公共池、真实排队、SSE
  help/ status/ support/  帮助、状态、支持
  feedback/               匿名反馈与审核台收件箱
  curator/                审核台（token 保护）
components/
  Experience.tsx          状态机接线、数据与声音协调
  OpeningScene.tsx        真实水墨粒子开屏
  BrushRitual.tsx         一笔入山
  LampReceive.tsx         接灯
  ScenePicker.tsx         选景
  SceneCanvas.tsx         场景画布、六处互动、十种动作、低性能降级
  LampLeave.tsx           留灯
  PaperBoatFlow.tsx       纸船输入、折叠、漂流、叶子回应、保存
  ShareStudio.tsx         分享卡工作台
  SoundPanel.tsx          十五层山声与三套预设
  ArchivePanel.tsx        本地档案、删除、撤回
  KeepsakeScreen.tsx      留灯回执
  QuietSitPanel.tsx       共坐 25/45 分钟与夜灯
  RoomExperience.tsx      双人同坐小院（SSE）
  SleepPacer.tsx          非医疗睡前安抚
  WindowDrawer.tsx        山中一扇窗、节气窗与投稿
  WindowView.tsx          程序化窗景
  PoolExperience.tsx      公共共坐池与真实排队
lib/
  content.ts              场景、24 条短句、49 条文案、植物、载体
  machine.ts              XState 状态机
  art.ts / sceneArt.ts    水墨绘制与六层场景
  sceneDynamic.ts         雨、水、云、风、互动
  inkling.ts              小墨灵十种动作
  audio.ts                程序化声景
  shareCard.ts            六种构图 / 三色纸 / 三纹样 / PNG
  windows.ts              编辑窗、节气、投稿规则
  windowArt.ts            四类窗景绘制
  storage.ts              本地档案、预设、删除
  server/store.ts         匿名灯存储、会话哈希、限流
docs/
  PRODUCT.md              产品、体验、内容、数据、动画、声音说明
  SCENE-LAYERS.md         场景分层图、互动坐标、动画分镜
  TEST-REPORT.md          测试报告与验收证据
  playwright-report.html  最新一次分组 Playwright 报告（43 条全通过）
  SYNTHETIC-30S-STUDY.md  30 秒计时 + 5 位 AI 模拟访谈（非真人）
  PHASE-2.md              共坐 / 夜灯 / 新音景说明
  PHASE-3.md              双人同坐小院与睡前安抚
  PHASE-4.md              山中一扇窗、节气窗与审核台
  LETTER-FILM.md          15 秒信片的镜头、元素与测试
  DEPLOYMENT.md           单实例内测与正式上线路线
  OPERATIONS.md           SQLite、备份、恢复、反馈与监控边界
  REVIEW-FIXES.md         11 位评委意见的真实修复对照
  FINAL-AUDIT.md           v0.6.0 最终审核与上线判断
  ACCEPTANCE.md           12 项验收对照
  LICENSES.md             许可证清单
  screenshots/            真实运行截图
  share-card-example.png  真实导出的 1080×1440 分享卡
```

---

## 隐私摘要

- 纸船内容只存在浏览器本地，不发送到服务端。
- 留灯服务端只保存：匿名会话哈希、短句编号、载体、场景、时间、传递状态。
- 不保存姓名、联系方式、精确位置、社交账号。
- 没有广告追踪、情绪画像、在线人数、点赞、排行、私聊。
- 本地内容可以逐只删除或全部清空；留灯可以撤回，服务端同步删除。
- 声音默认关闭，只有用户主动开启才会创建音频上下文。

完整说明见 [`docs/PRODUCT.md`](docs/PRODUCT.md) 和 `/privacy`。

---

## 已知限制

四个阶段与上线补齐代码已交付，但不是公开商用版本。以下是明确缺失：

- 第二阶段已交付：25 / 45 分钟共坐、夜灯模式、松涛 / 竹叶 / 雪落三层新音景。
- 第四阶段已交付：审核制“山中一扇窗”、二十四节气窗、审核台；不开放无审核 UGC。
- 灯、窗、反馈、房间快照、公共池座位/队列写入 SQLite WAL；重启不丢，但活跃 SSE 会断开，需重新连接。
- SQLite 只解决单机持久化；多实例仍需 PostgreSQL / Supabase + PartyKit / Durable Objects。
- 没有远程部署、云监控、定时云备份和真人验证；有本地备份/恢复脚本与手动反馈。
- Docker/CI 是交付骨架，Docker 未在本机实跑；多实例仍需 PostgreSQL + PartyKit/DO。
- 没有创作者主页、稿费、分成、付费置顶和节气推送；这是内容边界。
- 双人小院当前为单进程 SSE；多实例生产需换 PartyKit / Durable Objects 或 Redis pub/sub。
- 共坐 session 不跨刷新恢复；小院房间状态会持久化，但连接不跨实例迁移。
- 审查：分享卡字体仍依赖系统回退，未做字体子集；像素级视觉基线已做。
- 睡前安抚不是失眠治疗，不替代医生。
- 审核 token 是单 token，无多审核员、审计日志、角色权限。
- 限流是会话级，没有 IP 级滥用检测和分布式限流。
- 没有远程部署。预览为本地 `http://127.0.0.1:3100`。
- 字体使用系统 Noto Serif SC / Noto Sans SC / 宋体回退，没有随包分发字体文件；不同系统上字形会有差异。
- 只在 Edge/Chromium 自动化中验收；Safari、Firefox、真实 iOS/Android 设备仍需补测。
- 没有真人用户访谈，因此第 12 条验收中“用户自然说出那句话”仍属于待验证目标。
- 音频是程序化合成，不是录音素材；在不同扬声器上的听感需要进一步调音。
- 分享卡是客户端导出，字体加载失败时会回退系统宋体；没有服务端批量导出。

这些限制与未完成项在 [`docs/ACCEPTANCE.md`](docs/ACCEPTANCE.md) 中逐条列出。

---

## 许可证

项目代码为本项目原创。直接依赖的许可证见 [`docs/LICENSES.md`](docs/LICENSES.md)。没有使用外部图片、录音、字体文件或第三方动画资产。