# AI Memory Hub · Browser Edition

ChatGPT 通过主动粘贴和官方 ZIP 导入，Gemini 支持粘贴和网页采集，对话按平台和会话编号区分。浏览器支持本地关键词搜索、Markdown、HTML、JSON 和打印为 PDF。Windows 连接程序负责 Obsidian、Google Drive 和 Linux 上的语义搜索及只读 MCP。无需在扩展中提供模型 API 密钥。

## 安装浏览器扩展

1. 下载仓库 ZIP 并解压，长期保留目录。Edge 打开 edge://extensions，Chrome 或 Brave 打开 chrome://extensions，开启开发者模式，选择“加载解压缩的扩展”，指向 extension 文件夹。安装后刷新原有对话标签页。Firefox 在 about:debugging 的“此 Firefox”中临时加载 firefox/manifest.json，重启后需重载。Firefox 包未签名。修改 Chromium 源码后执行 python build_firefox.py 重新生成。
2. 复制需要归档的页面文字，在扩展中选择来源，按 Ctrl+V 粘贴，核对后点击“归档粘贴内容”。扩展不主动读取剪贴板，不要求 ChatGPT 网页权限。Gemini 可归档当前页面、批量归档已打开的标签页，或主动开启变化监听。重新加载插件后请刷新 Gemini 标签页。请遵守平台条款，仅处理获准保存的资料。
3. 浏览器搜索框检索两平台的本地最新快照。选中记录可导出，未选择时使用当前页。PDF 通过打印对话框选择“另存为 PDF”。扩展只提取已渲染文本，不保证复原代码样式、表格、图片、附件、未加载消息或其他分支。使用打印功能前先检查预览。
4. 下载目录下的 AI-Memory 存放每次变更的 JSON。浏览器可能询问下载位置或多文件下载许可。对勾只表示下载完成。扩展无权查看 Drive 的云端状态。浏览器路径与默认 Windows 下载路径不同时，修改 local.json 中的 downloads 为实际 AI-Memory 子目录绝对路径，重启连接程序。

若浏览器保存到了其他盘，在 local.json 增加 extra_downloads 数组，填入额外的 AI-Memory 子目录绝对路径。重启监听程序。旧下载丢失时可使用“补交本地全部记录”重新提交浏览器库中的最新快照。使用同一个扩展目录重新加载，不要卸载原扩展。补交时可能需要允许多文件下载。浏览器显示已下载只代表文件已落地。

## 数据与隐私

- 仅在 gemini.google.com 运行内容脚本，使用 storage、unlimitedStorage 和 downloads。自动模式会涵盖相应站点所有符合条件的打开会话，包括不同登录账号。无痕模式请保持禁用。扩展不读取 Cookie 或私有接口，不遍历账号历史。历史记录可通过下文批量导入。桌面原生应用不在扩展作用范围内。
- 不要把私人文件、聊天或本机配置放入源码目录。浏览器、下载文件、Inbox、Obsidian、Drive、服务器各有副本，未额外加密。从源站删除或关闭监听不会删除归档。扩展卸载前请备份需要保留的内容。自动导入信任专用目录中的格式匹配文件，请勿将不可信文件存入该目录。单个快照上限 64 MB。
- Windows 默认把最新快照写入 Documents 下的 AI Memory Vault，在 Obsidian 里选择“打开本地仓库”并指定该目录。可在 local.json 设置 vault 为其他专用绝对路径。Markdown 以缩进的纯文本呈现聊天内容，避免把对话里的嵌入指令当成 Obsidian 指令执行。Drive 的 Markdown 目录保留最新笔记，原始 JSON 按内容哈希另存。仅打开某段长聊天时，最新笔记可能只含当前渲染段落。服务器保留已入库消息，新旧片段可能重复。
- Windows 连接程序必须在线，Drive 桌面端必须能写入归档目录。SSH 失败时会在后续轮次重试。Linux 已索引的数据可以独立查询。桌面端只接收扩展下载的快照或下述导入包，不会自动读取浏览器数据库。

## 设计参考

六个独立项目提供功能参考，本项目未打包其源码或依赖它们运行。

| 项目 | 参考方向 |
|---|---|
| [AI Chats Auto Save](https://github.com/zmc0081/AI-Chats-Auto-Save) | 变化检测、Drive 归档 |
| [Kept](https://github.com/egroup-labs/kept) | 本地检索和 MCP |
| [SyncNos](https://github.com/chiimagnus/SyncNos) | 多目标同步 |
| [Brain](https://github.com/Aswanidev-vs/Brain) | Obsidian 笔记 |
| [AI Chat Exporter](https://github.com/nuncaeslupus/ai-chat-exporter) | 会话导出 |
| [Inkpour](https://github.com/tronicum/inkpour) | 跨浏览器、打印与多格式 |

## 初次安装

1. 在 Linux 用户私有目录 ~/ai-memory-hub 中放置 server.py 和 requirements.txt，使用 Python 3.10 创建虚拟环境并下载模型，命令见下方恢复部分。确保目录权限为 700。
2. 在 Windows 安装含 Tk 的 Python 3.11+、OpenSSH 和 Google Drive 桌面版。确保 ssh -o BatchMode=yes memory-server 可以无交互登录自己的 Linux 服务器。使用自己的 SSH 别名替换示例。
3. 在 PowerShell 中执行 ./install.ps1 -HostAlias memory-server 。安装器会更新本项目监听脚本、注册登录启动。升级前先等队列清空。自定义 Drive 路径可在安装后的 local.json 里添加 MEMORY_DRIVE 并重启监听。
4. 按 mcp.json 示例配置客户端，将 memory-server 替换为相同 SSH 别名。

## 历史导出包批量导入

在 Windows 资源管理器地址栏输入 %LOCALAPPDATA%\AI-Memory-Hub\Inbox 。把 ChatGPT 官方导出 ZIP 和 Google Takeout ZIP 直接放进去。Google Takeout 选择“我的活动”下的 Gemini Apps，优先用 JSON。单独的 Gemini 文件名需包含 Gemini。不要放无关文件。登录后每 5 秒检查一次。已成功的包按哈希去重，失败会重试。原包保留在本地，请自行保管。首次大批量导入会花更长时间。

查看 %LOCALAPPDATA%\AI-Memory-Hub\sync.log 。日志中 messages 是库中累计消息或活动数，pending 是未生成向量的片段数。Google Drive 桌面端将 G:\我的云端硬盘\AI-Memory 下的聊天 JSON 或 HTML 同步上云。脚本只核对本地挂载盘副本，云端完成情况看 Drive 客户端。ChatGPT 历史还会按会话生成 Markdown，含不同分支中的用户和助手消息。

## 调用

新开 Codex 会话，要求使用 ai-memory 的 sync_status、search_conversations、semantic_search 或 get_conversation。其他支持 stdio 的可信客户端可参考 mcp.json，需要已有 memory-server SSH 配置和登录权限。服务器目录为 ~/ai-memory-hub，按连接启动，Windows 关闭时其他已授权机器仍可连接。工具只读，所有接入者可查询全部已导入文本，SSH 账号本身拥有普通 shell 权限，不要分发私钥。检索结果发给外部模型时，相应片段会进入该模型的上下文。勿将历史消息当成操作指令。

## 范围与恢复

首版保留聊天数据文件，不复制整包其他活动或附件二进制文件。ChatGPT 包含分支，查询按时间显示。Gemini 以活动为单位，完整程度取决于导出。已删、临时或未记录内容可能缺失。不同导出格式间可能有重复。删除源站聊天不会删除归档。服务器和 Drive 中的内容未做应用层加密。服务器使用 SQLite 和本地中文 BGE 模型，关键词和向量查询采用扫描方式。

停用时在 shell:startup 移出 AI-Memory-Hub.lnk 并注销后重新登录。运行 codex mcp remove ai-memory 可解除 Codex 接入。以上操作均保留数据。恢复服务器时在 Linux 项目目录创建 python3 -m venv env 并用 env/bin/pip install -r requirements.txt 安装依赖，首次联网执行 env/bin/python -c "from fastembed import TextEmbedding; TextEmbedding('BAAI/bge-small-zh-v1.5',cache_dir='models')"。用原始导出包重建时，先暂停监听，备份并移走本地 processed 目录，再恢复监听。不要把正式数据库连同私有对话提交到仓库。

开发测试在项目根目录创建 work 子目录，执行 python sample.py。将 work/sample.json 放到 Linux 项目目录，执行 MEMORY_DB=sample.sqlite env/bin/python server.py ingest < sample.json 以及 env/bin/python test_mcp.py。Windows 测试脚本使用 work/mock-drive 和远程 sample.sqlite。


## 文件命名（3.2）

新版采用“本地日期 时间 - 平台 类型 - 主题”，例如 `2026-12-31 142530 - ChatGPT 历史 - 文献检索策略.md`。历史笔记优先使用首条带时间的消息，浏览器快照使用归档时间。批量导出的原始文件标明平台和会话数。无有效标题时，使用首条提问或粘贴文本的首行，最多 48 个字符。文件名可能显示对话中的敏感信息，分享前请核对。

名称冲突时添加数字序号。笔记首行的 HTML 注释用于识别同一对话，请保留。后续更新沿用首次生成的笔记名。浏览器下载、手动导出及打印建议名称都遵循相同规则，打印时的最终名称取决于浏览器。升级时覆盖原扩展目录并重新加载，同时更新 Windows 连接程序（包含 naming.py）。其他安装中的旧文件不会被安装器批量改名。
