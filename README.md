# AI 工作任务看板（AI Task Board）

一个只在你本机跑的网页看板，用来回答一个问题：**我手上到底有几个 AI 在干活、哪些任务在等、哪些卡住了。**

现在的编码 agent 越装越多（pi、Claude Code、Codex、Gemini CLI、Qwen、OpenCode、DeepSeek Harness…），任务散落在各自的会话里，人根本记不住。这个看板把这些任务收成一张卡片墙：每个任务是卡片，有状态、有进度、有"交给哪个 agent 做"，点一下就能进那个 agent 的对话窗口。

只监听 `127.0.0.1`，不联网、不要账号、没有云。

---

## 它长什么样

- 顶部：`+ 新建任务`（选好 agent，建完直接进对话）
- 按状态分组：新建 / 每天更新中 / 定时执行中 / 进行中 / 等待外部 / 卡住 / 无法完成 / 未开始 / 已完成（可自建类别）
- 每张卡片：
  - 进度 / 今天做了什么 / 下一步 / 截止（≤2 天标红）
  - 星标（同类排第一、不可删除）
  - 归类（手动选类别，也能就地新建类别，还有"按内容自动判断"）
  - 打开对话 / 换 AGENT / 删除

## 支持的 agent

**能直接进对话（命令行）**

| agent | 启动方式 |
|---|---|
| pi | `pi "…"` |
| Claude Code | `claude "…"` |
| Codex | `codex "…"` |
| Gemini CLI | `gemini -i "…"` |
| Qwen Code | `qwen -i "…"` |
| OpenCode | `opencode --prompt "…"` |
| aider | `aider --message "…"` |
| DeepSeek Harness | `node <dsh>/lib/bin.js headless "…"` |

**每次双击 `dash-open.cmd` 都会重新扫一遍本机**，新装上的工具（哪怕是这里没列过的）会自动出现在"换 AGENT"里；卸掉的会变灰。对话框里会写"本机扫描于 xx:xx"，就是这份列表的新鲜度。

没装的会自动灰掉，不会让你点了报错。

**只能打开应用（GUI）**：豆包工作、WorkBuddy、Trae、TRAE SOLO… 这类没有命令行入口的，选中后只帮你启动应用，并把任务说明复制到剪贴板（进去 Ctrl+V 就贴上）。要加自己的应用，见下面"配置"。

## 安装

需要 Windows + Python 3.10+（`py` 启动器），Node.js 可选（只给 Codex/Gemini 这些 CLI 用）。

```bash
git clone https://github.com/<you>/ai-taskboard
cd ai-taskboard
```

双击 `dash-open.cmd` 即可：重启服务 → 打开 `http://127.0.0.1:8765/`。**服务启动后会在后台把本机 AI agent 重扫一遍**（约 5 秒），点"换 AGENT"时拿到的就是最新列表。

也可以手动：

```bash
py -X utf8 dash_server.py     # 起服务
py -X utf8 agent_scan.py      # 只扫 agent，输出这张表
```

想要桌面图标：右键 `dash-open.cmd` → 发送到 → 桌面快捷方式。

## 配置

第一次运行会自动生成 `~/.taskboard/config.json`：

```json
{
  "data_dir": "~/.taskboard/data",
  "tmp_dir": "~/.taskboard/tmp",
  "port": 8765,
  "dsh_bin": "~/.dsh/app/node_modules/@deepseek-ai/dsh/lib/bin.js",
  "apps": {
    "doubao": { "label": "豆包工作", "exe": "C:/path/to/DoubaoWork.exe" }
  }
}
```

- `data_dir`：`tasks.json`（任务台账）、`agents.json`（扫描结果）、`dashboard.html` 都放这里
- `tmp_dir`：打开对话时生成的说明文件 `open-<id>.txt` 和启动脚本 `open-<id>.cmd`
- `apps`：你自己的 GUI agent，键名随便起，看板里会用 `label` 显示；`exe` 不存在就不显示
- `dsh_bin`：DeepSeek Harness 的入口，没有就不出现

改完双击一次快捷方式生效。

## 任务数据长什么样

`tasks.json` 是这个项目唯一的状态源，纯 JSON，坏了也不怕（服务会把它改名成 `.broken.json` 再用空台账继续）：

```json
{
  "updated": "2026-12-05 16:40",
  "categories": ["每周更新"],
  "tasks": [
    {
      "id": "letterlux-novel",
      "title": "Letterlux 更新小说",
      "platform": "Letterlux",
      "status": "每天更新中",
      "progress": "已更 17 章 / 35,359 词",
      "today": "CH17 已发布",
      "next": "明天发 CH18",
      "deadline": "2026-12-07",
      "files": "D:/work/novel",
      "agent": "pi",
      "star": true
    }
  ],
  "archived": []
}
```

可以直接手改，也可以让 agent 改。`files` 支持多个路径（中文逗号分隔），"打开对话"会用第一个存在的目录作为工作目录。

## 换 AGENT 之后，工作能接上吗？

能，但靠的是**文件交接**，不是会话记忆搬家——不同 agent 之间没有共享上下文，这一点任何工具都做不到。

具体怎么接上：

1. 每张卡片的 `进度 / 今天 / 下一步 / 相关文件 / 日志` 就是交接单，写在 `tasks.json` 里；
2. 点"打开对话"时，会在 `tmp_dir` 生成 `open-<id>.txt`，内容是这份交接单 + 一句"先读说明再继续"；
3. 新 agent 在窗口里会看到这个文件路径（窗口里也打印出来了），读一下就知道干到哪、下一步做什么；
4. 它干完把 `progress/today/next/status` 更新回 `tasks.json`，看板一刷新就同步。

所以换 agent 不丢进度，但**丢的是原 agent 会话里的推理过程**。想让交接更准，就在 `next` 里写具体动作（"写完 CH20 存到 ch020.md，先别发布"），而不是写"继续推进"。

## 安全说明

- 服务只绑 `127.0.0.1`，不对局域网开放
- 所有 POST 校验 `Host` 与 `Origin`，跨站页面无法调你的接口
- 任务文本进 HTML 前统一转义（防 XSS）
- 拼进 `.cmd` 的任务内容会剔除 `& | < > ^ % " \` 等字符（防命令注入），标题长度受限
- `tasks.json` 写入用"临时文件 + 原子替换"，并加锁，多个请求并发也不会写坏
- DeepSeek Harness 的 key 从 `~/.pi/agent/auth.json` 读出来只放进进程环境，不落盘、不写日志；不需要就别用它

## 已知限制

- 只支持 Windows（用了 cmd / schtasks / PowerShell）
- GUI 类 agent 无法自动喂 prompt，只能开应用 + 复制说明
- "机器细节"面板要现场跑 `schtasks` / `tasklist`，点开要等几秒
- 看板不做多设备同步；要同步就把 `data_dir` 放网盘目录

## License

MIT
