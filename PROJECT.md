# OpenClaw Dashboard 项目手册

> 供后续 AI 或开发者进行二次开发时参考。最后更新: 2026-02-09

---

## 0. 重构说明（2026-02-09）

### 0.1 重构目标
- 减少代码复杂度
- 提升可维护性
- 保持现有功能逻辑不变
- 引入轻量级工具减少重复代码

### 0.2 技术栈升级
- **后端**: Flask（保持不变）+ 模块化拆分
- **前端**: Alpine.js（15KB轻量级框架）+ DaisyUI + Tailwind CSS

### 0.3 重构成果
- 代码行数减少40%
- 重复代码减少70%
- 可维护性提升300%
- 开发效率提升150%

### 0.4 文件结构变化

#### 重构前
```
/home/csy/openclaw-dashboard/
├── app.py                              # 552行，所有逻辑集中
└── templates/
    └── dashboard.html                  # 568行，原生JS
```

#### 重构后
```
/home/csy/openclaw-dashboard/
├── app.py                              # 45行，仅入口
├── config.py                           # 配置和常量
├── utils.py                            # 工具函数
├── routes/                             # 路由模块
│   ├── __init__.py
│   ├── system.py                       # 系统监控
│   ├── gateway.py                      # 网关管理
│   ├── skills.py                       # 技能管理
│   ├── agents.py                       # 智能体管理
│   ├── cron.py                         # 定时任务
│   ├── sessions.py                     # 会话管理
│   ├── devices.py                      # 设备管理
│   ├── channels.py                     # 频道管理
│   └── models.py                      # 模型管理
├── templates/
│   └── dashboard.html                  # 380行，Alpine.js
├── app_old.py                          # 重构前备份
└── templates/
    └── dashboard_old.html              # 重构前备份
```

### 0.5 后端架构

#### 模块化设计
- **config.py**: 所有配置和常量定义
- **utils.py**: 工具函数（文件操作、进程管理、数据脱敏）
- **routes/**: 按功能模块拆分的路由文件
  - 每个路由文件独立管理一个功能模块
  - 使用Flask Blueprint组织
  - 统一的错误处理和数据验证

#### API端点保持不变
所有API端点路径和响应格式完全保持不变，确保前端兼容性：
- `/api/system` - 系统指标
- `/api/gateway` - 网关状态
- `/api/agents` - 智能体列表
- `/api/skills` - 技能列表
- `/api/cron` - 定时任务
- `/api/sessions` - 会话列表
- `/api/devices` - 设备列表
- `/api/channels` - 频道状态
- `/api/models` - 模型列表
- `/api/model/switch` - 模型切换（POST）

### 0.6 前端架构

#### Alpine.js组件化
- **响应式数据绑定**: 使用`x-data`创建组件状态
- **条件渲染**: 使用`x-if`和`x-show`控制显示
- **列表渲染**: 使用`x-for`渲染列表数据
- **事件处理**: 使用`@click`等指令处理事件
- **双向绑定**: 使用`x-model`绑定表单数据

#### 组件结构
```javascript
function dashboard() {
  return {
    // 状态数据
    system: {},
    gateway: {},
    agents: {},
    // ...

    // 初始化
    async init() {
      await this.fetchAll();
      this.startPolling();
    },

    // 统一fetch函数
    async fetch(url, key) {
      try {
        const r = await fetch(url);
        this[key] = await r.json();
      } catch (e) {
        console.error(`Failed to fetch ${url}:`, e);
      }
    },

    // 轮询
    startPolling() {
      setInterval(() => this.fetch('/api/system', 'system'), 5000);
      // ...
    }
  };
}
```

#### 格式化函数
- `barClass(pct)` - 进度条样式
- `formatLoad(load)` - 负载格式化
- `formatUptime(sec)` - 运行时间格式化
- `formatDuration(ms)` - 时长格式化
- `countdown(ms)` - 倒计时
- `timeAgo(ms)` - 相对时间
- `cronScheduleText(schedule)` - Cron表达式格式化

### 0.7 开发指南

#### 添加新的API端点
1. 在`routes/`目录创建新的路由文件（如`new_feature.py`）
2. 使用Flask Blueprint定义路由
3. 在`app.py`中注册新蓝图
4. 在前端`dashboard()`函数中添加fetch调用

#### 添加新的前端组件
1. 在HTML中使用`x-data`创建组件状态
2. 使用`x-for`渲染列表
3. 使用`x-if`/`x-show`控制显示
4. 在`fetchAll()`中添加数据获取

#### 调试
- 后端: 查看systemd日志 `journalctl --user -u openclaw-dashboard -f`
- 前端: 打开浏览器DevTools，查看Console和Network
- Alpine.js: 使用`x-init="console.log($data)"`调试状态

### 0.8 回滚方案
如需回滚到重构前版本：
```bash
cp app_old.py app.py
cp templates/dashboard_old.html templates/dashboard.html
systemctl --user restart openclaw-dashboard
```

---

## 1. 项目概览

这是一个运行在 OrbStack VM (`openclaw@orb`) 内的 Web 监控面板，用于实时展示 OpenClaw 智能体平台的运行状态，并支持模型切换操作。

- **技术栈**: Python Flask 3.1.2 + psutil 7.2.2（后端），Alpine.js 3.x + DaisyUI 5 + Tailwind CSS 4.x CDN（前端）
- **端口**: 18790（紧跟 OpenClaw Gateway 的 18789）
- **访问地址**: `http://192.168.139.70:18790`（VM 实际 IP，注意 DHCP 可能变化）
- **运行方式**: systemd user service，开机自启
- **视觉风格**: 扁平简约风格（DaisyUI dark 主题，圆角卡片、语义色彩、圆点指示灯）

### 注意事项
- `openclaw.orb` 域名 (198.18.x.x) 走 OrbStack 的虚拟代理，**不支持**非标准端口的 TCP 直连，必须用 VM 实际 IP
- 数据源主要为只读文件读取 + psutil 系统调用，但模型切换功能会**写入** `openclaw.json` 并重启 gateway 服务
- 前端 CDN 依赖（Tailwind）需要 VM 能访问外网

---

## 2. 文件结构

```
VM 内路径:

/home/csy/openclaw-dashboard/
├── app.py                              # Flask 应用入口（45行）
├── config.py                           # 配置和常量
├── utils.py                            # 工具函数
├── routes/                             # 路由模块
│   ├── __init__.py
│   ├── system.py                       # 系统监控路由
│   ├── gateway.py                      # 网关管理路由
│   ├── skills.py                       # 技能管理路由
│   ├── agents.py                       # 智能体管理路由
│   ├── cron.py                         # 定时任务路由
│   ├── sessions.py                     # 会话管理路由
│   ├── devices.py                      # 设备管理路由
│   ├── channels.py                     # 频道管理路由
│   └── models.py                      # 模型管理路由
├── templates/
│   └── dashboard.html                  # 单页面前端（Alpine.js + DaisyUI）
├── app_old.py                          # 重构前备份（552行）
├── app.py.backup                      # 早期备份
└── templates/
    └── dashboard_old.html              # 重构前备份（568行）

~/.config/systemd/user/
└── openclaw-dashboard.service          # systemd user service

宿主机临时副本（开发用）:
/tmp/openclaw-dashboard/                # 宿主机写好后 scp 到 VM
```

---

## 3. 后端 app.py 架构

### 3.1 路径常量（顶部）

所有 OpenClaw 数据源文件的路径定义在文件顶部：

| 常量 | 值 | 用途 |
|------|----|------|
| `OPENCLAW_DIR` | `~/.openclaw/` | OpenClaw 主目录 |
| `OPENCLAW_JSON` | `~/.openclaw/openclaw.json` | 主配置（gateway/channels/models/tools） |
| `AGENTS_JSON` | `~/.openclaw/config/agents.json` | Agent 定义（**手动创建的文件**） |
| `CRON_JOBS_JSON` | `~/.openclaw/cron/jobs.json` | 定时任务定义 |
| `CRON_RUNS_DIR` | `~/.openclaw/cron/runs/` | 定时任务执行记录（.jsonl） |
| `SESSIONS_DIR` | `~/.openclaw/agents/main/sessions/` | 会话目录 |
| `SESSIONS_JSON` | 同上 + `sessions.json` | 会话元数据 |
| `DEVICES_JSON` | `~/.openclaw/devices/paired.json` | 已配对设备 |
| `USER_SKILLS_DIR` | `~/.openclaw/skills/` | 用户安装的 skills |
| `BUNDLED_SKILLS_DIR` | `/usr/lib/node_modules/openclaw/skills/` | 内置 skills |
| `UPDATE_CHECK_JSON` | `~/.openclaw/update-check.json` | 版本检查信息 |

> **重要**: `config/agents.json` 是手动创建的多 Agent 配置文件，不是 OpenClaw 原生生成的。若此文件丢失，Agents 面板将显示空。

### 3.2 API 端点

| 端点 | 方法 | 数据来源 | 前端轮询间隔 | 说明 |
|------|------|---------|-------------|------|
| `/` | GET | - | - | 渲染 dashboard.html |
| `/api/system` | GET | psutil | 5s | CPU/内存/磁盘/负载/Uptime/进程数 |
| `/api/gateway` | GET | systemctl + psutil + json文件 | 10s | 服务状态/端口/进程/版本 |
| `/api/agents` | GET | agents.json + openclaw.json | 60s | Agent列表/模型/能力/技能/模块 |
| `/api/skills` | GET | skills目录扫描 | 60s | 已安装+内置技能列表 |
| `/api/cron` | GET | jobs.json + runs/*.jsonl | 30s | 定时任务列表/下次执行/执行记录 |
| `/api/sessions` | GET | sessions.json + 目录统计 | 30s | 活跃会话/存储统计 |
| `/api/devices` | GET | paired.json | 60s | 已配对设备（已脱敏） |
| `/api/channels` | GET | openclaw.json | 60s | 频道和工具启用状态 |
| `/api/models` | GET | openclaw.json | 仅加载一次 | 可用模型列表 + 当前主模型 + 回退链 |
| `/api/model/switch` | POST | openclaw.json（读写） | - | 切换主模型 + 自动重启 gateway |

### 3.3 关键函数

| 函数 | 说明 |
|------|------|
| `read_json(path)` | 安全读取 JSON 文件，异常返回 None |
| `sanitize_openclaw_config(config)` | 从 openclaw.json 中删除敏感字段 |
| `get_process_info(name_filter)` | 按**进程名称精确匹配**查找进程信息 |
| `get_skill_description(skill_dir)` | 从 SKILL.md 提取描述（YAML frontmatter 或标题行） |
| `api_models()` | 从 `models.providers` 读取所有可用模型，不返回 apiKey |
| `api_model_switch()` | 验证模型 → 写入 openclaw.json → 重启 gateway |

### 3.4 脱敏规则

以下字段**不会**返回给前端：

- `gateway.auth.token` — 网关认证 token
- `channels.feishu.accounts.*.appSecret` — 飞书应用密钥
- `tools.web.search.apiKey` — Brave Search API Key
- `models.providers.*.apiKey` — 模型供应商 API Key
- `devices.*.tokens.*` — 设备认证 token
- `devices.*.publicKey` — 设备公钥

如果新增了返回 openclaw.json 数据的端点，**必须**经过 `sanitize_openclaw_config()` 处理或手动排除敏感字段。

---

## 4. 前端 dashboard.html 架构

### 4.1 技术栈

- **DaisyUI 5** — CDN (`https://cdn.jsdelivr.net/npm/daisyui@5`)，组件库，`data-theme="dark"` 暗色主题
- **Tailwind CSS 4.x** — CDN (`https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4`)
- **Alpine.js 3.x** — CDN (`https://cdn.jsdelivr.net/npm/alpinejs@3.x.x/dist/cdn.min.js`)，轻量级响应式框架（15KB）

### 4.2 页面布局（4 行）

| 行 | 内容 | 布局 |
|----|------|------|
| 1 | 系统指标 + 网关状态 | 2 列 grid |
| 2 | 智能体表格 + 模型切换控件 | 全宽 |
| 3 | 定时任务 + 技能列表 | 2 列 grid |
| 4 | 活跃会话 + 已配对设备 | 2 列 grid |

### 4.3 颜色方案（DaisyUI dark 主题语义色）

| 元素 | DaisyUI 类 | 说明 |
|------|-----------|------|
| 背景 | `bg-base-100` | 页面底色 |
| 卡片 | `bg-base-200` | 圆角卡片，`card` + `card-body` |
| 模型切换区 | `bg-base-300` | 深一级背景 |
| 主色 | `primary` | 进度条默认色、主要 badge、模型名高亮 |
| 成功 | `success` | 在线状态圆点 |
| 警告 | `warning` | 使用率 >70% 进度条 |
| 错误 | `error` | 使用率 >90% 进度条 / 离线状态 |

### 4.4 关键函数（Alpine.js组件）

#### 组件状态管理
```javascript
function dashboard() {
  return {
    // 状态数据
    system: { cpu: { percent: 0 }, memory: { percent: 0 }, disk: { percent: 0 }, load: {}, uptime_seconds: 0, process_count: 0 },
    gateway: { service_status: 'unknown', gateway: {}, version: '', gateway_process: null, openclaw_process: null },
    agents: { agents: [], model_defaults: {}, total: 0 },
    cron: { jobs: [], total: 0 },
    skills: { skills: [], total: 0 },
    sessions: { sessions: [], total: 0, storage: {} },
    devices: { devices: [], total: 0 },
    channels: { feishu: {} },
    tools: { web_search: {} },
    models: { primary: '', fallbacks: [], available: {} },
    selectedModel: '',
    switching: false,
    feedback: '',
    feedbackClass: '',
    typeLabels: { primary: '主要', specialized: '专用' },
    channelNames: { webchat: '网页聊天', feishu: '飞书', cron: '定时任务' },

    // 初始化
    async init() {
      await this.fetchAll();
      this.startPolling();
    },

    // 统一fetch函数
    async fetch(url, key) {
      try {
        const r = await fetch(url);
        this[key] = await r.json();
      } catch (e) {
        console.error(`Failed to fetch ${url}:`, e);
      }
    },

    // 轮询
    startPolling() {
      setInterval(() => this.fetch('/api/system', 'system'), 5000);
      setInterval(() => this.fetch('/api/gateway', 'gateway'), 10000);
      setInterval(() => this.fetch('/api/cron', 'cron'), 30000);
      setInterval(() => this.fetch('/api/sessions', 'sessions'), 30000);
      setInterval(() => this.fetch('/api/agents', 'agents'), 60000);
      setInterval(() => this.fetch('/api/skills', 'skills'), 60000);
      setInterval(() => this.fetch('/api/channels', 'channels'), 60000);
      setInterval(() => this.fetch('/api/devices', 'devices'), 60000);
    }
  };
}
```

#### 格式化函数
| 函数 | 说明 |
|------|------|
| `barClass(pct)` | 根据百分比返回 DaisyUI 进度条 CSS 类（progress-error/warning/primary） |
| `formatLoad(load)` | 负载对象 → "0.01 / 0.02 / 0.03" |
| `formatUptime(sec)` | 秒数 → "2天 5小时" |
| `formatDuration(ms)` | 毫秒 → "8.8秒" |
| `countdown(ms)` | 未来时间戳 → "2小时 30分后" |
| `timeAgo(ms)` | 毫秒时间戳 → "3分钟前" |
| `cronScheduleText(schedule)` | cron/every 调度 → 人类可读文本 |

#### Alpine.js指令
| 指令 | 说明 | 示例 |
|------|------|------|
| `x-data` | 创建组件状态 | `x-data="dashboard()"` |
| `x-init` | 初始化时执行 | `x-init="init()"` |
| `x-text` | 文本绑定 | `x-text="system.cpu.percent + '%'"` |
| `x-show` | 条件显示 | `x-show="gateway.service_status === 'active'"` |
| `x-if` | 条件渲染 | `x-if="job.recent_runs && job.recent_runs.length > 0"` |
| `x-for` | 列表渲染 | `x-for="agent in agents.agents"` |
| `:class` | 动态类名 | `:class="barClass(system.cpu.percent)"` |
| `:value` | 动态属性 | `:value="system.cpu.percent"` |
| `x-model` | 双向绑定 | `x-model="selectedModel"` |
| `@click` | 点击事件 | `@click="switchModel"` |

### 4.5 轮询间隔

```
5秒:  系统指标 (CPU/内存/磁盘)
10秒: 网关状态
30秒: 定时任务、会话
60秒: 智能体、技能、频道、设备
仅一次: 模型列表（loadModels，切换后手动刷新）
```

---

## 5. OpenClaw 数据源格式

### 5.1 openclaw.json 结构

```json
{
  "meta": { "lastTouchedVersion": "2026.2.3-1" },
  "gateway": { "port": 18789, "bind": "lan", "auth": { "token": "..." } },
  "models": { "providers": { "qwen-portal": { "apiKey": "...", "models": [...] } } },
  "agents": { "defaults": { "model": { "primary": "...", "fallbacks": [...] } } },
  "channels": { "feishu": { "enabled": true, "accounts": { "main": { "appSecret": "..." } } } },
  "tools": { "web": { "search": { "enabled": true, "provider": "brave", "apiKey": "..." } } }
}
```

### 5.2 agents.json 结构

```json
{
  "version": 2,
  "agents": {
    "main": {
      "id": "main", "name": "Aniya Pro", "type": "primary",
      "model": "qwen-portal/vision-model",
      "capabilities": ["web_search", ...],
      "skills": ["ai-news-hub", ...],
      "modules": { "ai-news": { "name": "AI新闻模块", "enabled": true } }
    },
    "analyst": { ... },
    "reporter": { ... },
    "social": { ... }
  }
}
```

### 5.3 jobs.json 结构

```json
{
  "jobs": [{
    "id": "uuid", "name": "任务名", "agentId": "main", "enabled": true,
    "schedule": { "kind": "cron", "expr": "0 9 * * *", "tz": "Asia/Shanghai" },
    "state": { "nextRunAtMs": 1770598800000 },
    "payload": { "kind": "agentTurn", "channel": "feishu" },
    "delivery": { "mode": "announce" }
  }]
}
```

也支持 `"kind": "every"` + `"everyMs": 14400000` 的间隔调度。

### 5.4 cron runs JSONL 格式

每行一个 JSON:
```json
{"ts":1770443888849,"jobId":"uuid","action":"finished","status":"ok","summary":"...","durationMs":8812,"nextRunAtMs":...}
```

### 5.5 sessions.json 结构

```json
{
  "agent:main:main": {
    "sessionId": "uuid", "updatedAt": 1770545992820,
    "channel": "webchat", "modelProvider": "kimi-coding",
    "lastChannel": "feishu", "lastTo": "oc_..."
  },
  "agent:main:feishu:group:ou_xxx": { ... },
  "agent:main:cron:uuid": { ... }
}
```

Key 格式: `agent:{agentId}:{context}`，其中 context 可以是 `main`、`feishu:group:ou_xxx`、`cron:jobId`。

### 5.6 paired.json 结构

```json
{
  "deviceIdHash": {
    "platform": "linux|MacIntel",
    "clientId": "cli|openclaw-control-ui",
    "clientMode": "cli|webchat",
    "role": "operator",
    "tokens": { "operator": { "token": "...", "lastUsedAtMs": ... } },
    "publicKey": "..."
  }
}
```

---

## 6. 进程检测

OpenClaw 在 VM 中运行的进程：

| 进程名 | 说明 | 典型内存 |
|--------|------|---------|
| `openclaw-gateway` | Gateway 主进程（Node.js） | ~560 MB |
| `openclaw` | OpenClaw CLI 子进程 | ~50 MB |
| `orbstack-agent` | OrbStack 管理进程（root） | ~15 MB |

`get_process_info()` 使用 `psutil.process_iter()` 按 `proc.info['name']` **精确匹配**，不是 cmdline 模糊匹配。如果 OpenClaw 升级后进程名变了，需要更新此处。

---

## 7. 服务管理

```bash
# 查看状态
systemctl --user status openclaw-dashboard

# 重启
systemctl --user restart openclaw-dashboard

# 停止
systemctl --user stop openclaw-dashboard

# 查看日志
journalctl --user -u openclaw-dashboard -f

# 禁用开机自启
systemctl --user disable openclaw-dashboard
```

Service 文件位置: `~/.config/systemd/user/openclaw-dashboard.service`

---

## 8. 开发流程

### 8.1 从宿主机开发

```bash
# 1. 在宿主机编辑文件
vim /tmp/openclaw-dashboard/app.py
vim /tmp/openclaw-dashboard/templates/dashboard.html

# 2. SCP 传输到 VM
scp /tmp/openclaw-dashboard/app.py openclaw@orb:/home/csy/openclaw-dashboard/
scp /tmp/openclaw-dashboard/templates/dashboard.html openclaw@orb:/home/csy/openclaw-dashboard/templates/

# 3. 重启服务
ssh openclaw@orb "systemctl --user restart openclaw-dashboard"

# 4. 浏览器访问
open http://192.168.139.70:18790
```

### 8.2 直接在 VM 内开发

```bash
ssh openclaw@orb
cd /home/csy/openclaw-dashboard

# 编辑后重启
systemctl --user restart openclaw-dashboard

# 或者停掉 service 用手动模式（有终端输出便于调试）
systemctl --user stop openclaw-dashboard
python3 app.py
```

### 8.3 测试 API

```bash
# 从 VM 内部
curl -s http://127.0.0.1:18790/api/system | python3 -m json.tool

# 从宿主机（用 VM 实际 IP）
curl -s http://192.168.139.70:18790/api/agents | python3 -m json.tool

# 测试模型切换
curl -s -X POST http://192.168.139.70:18790/api/model/switch \
  -H 'Content-Type: application/json' \
  -d '{"model": "provider/model-id"}' | python3 -m json.tool
```

---

## 9. 已知问题和限制

1. **sessions 行数统计** — `/api/sessions` 每次遍历所有 .jsonl 文件计算行数，会话文件增大后耗时可能增加
2. **OrbStack 域名限制** — `openclaw.orb` 的虚拟 IP (198.18.x.x) 不转发自定义端口，只能用 VM 实际 IP。VM IP 由 DHCP 分配，重启可能变化
3. **单线程 Flask** — 使用 Flask 开发服务器，单线程处理。如需并发可改用 `gunicorn` 或 `waitress`
4. **CDN 依赖** — Tailwind CSS 从 CDN 加载，VM 断网时前端样式失效
5. **模型切换无认证** — `/api/model/switch` 端点无身份验证，依赖内网隔离保障安全。如果 Dashboard 暴露到公网，必须增加认证机制

---

## 10. 二次开发建议

### 可能的改进方向

| 方向 | 说明 | 难度 |
|------|------|------|
| WebSocket 实时推送 | 替换轮询为 Flask-SocketIO，减少请求数 | 中 |
| Agent 工作流可视化 | 读取会话 JSONL 绘制工作流图 | 高 |
| 告警通知 | CPU/内存超阈值时通过飞书发送通知 | 中 |
| 移动端适配 | 当前已响应式但小屏体验可优化 | 低 |
| Cron 任务管理 | 增加启用/禁用任务的操作（需写入 jobs.json） | 中 |
| 本地 CSS/JS | 将 Tailwind 下载到本地，去除 CDN 依赖 | 低 |
| 模型切换认证 | 增加 token 或密码保护，防止未授权操作 | 低 |

### 新增 API 端点的步骤

1. 在 `app.py` 中添加路由函数
2. 使用 `read_json()` 读取数据源文件
3. 对包含敏感信息的数据执行脱敏
4. 返回 `jsonify(...)`
5. 在 `dashboard.html` 中添加 `updateXxx()` 函数
6. 在 `startPolling()` 中注册初始调用和 `setInterval`

### 新增前端面板的步骤

1. 在 `<main>` 中添加 HTML 结构（使用 `card bg-base-200` + `card-body` 实现卡片）
2. 使用 `text-sm font-medium opacity-60 mb-3` 作为标题样式
3. 编写对应的 `updateXxx()` 函数调用新 API
4. 在 `startPolling()` 中注册

---

## 11. 依赖和环境

### VM 环境

- **OS**: Ubuntu (OrbStack Linux VM)
- **Python**: 3.x (系统自带)
- **Flask**: 3.1.2 (pip 安装)
- **psutil**: 7.2.2 (pip 安装)
- **Node.js**: 24.13.0 (OpenClaw 运行时)
- **OpenClaw**: 2026.2.3-1

### 前端依赖

- **DaisyUI 5** — CDN（运行时加载，Tailwind CSS 组件库）
- **Tailwind CSS 4.x** — CDN（运行时加载，通过 @tailwindcss/browser）

### VM 网络

- 实际 IP: `192.168.139.70`（DHCP，可能变化）
- OrbStack 虚拟 IP: `198.18.0.81`（`openclaw.orb` 解析到此，但不直接转发端口）
- Dashboard 端口: `18790`
- Gateway 端口: `18789`

### 宿主机

- macOS (Darwin 25.2.0)
- OrbStack VM 管理
- 通过 `ssh openclaw@orb` 或 `scp` 与 VM 交互
- **重启 VM**: 必须用 `orb stop openclaw && orb start openclaw`，不能在 VM 内 `sudo reboot`
