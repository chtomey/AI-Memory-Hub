# AI Memory Hub

从 ChatGPT 和 Gemini 保存文本，在自己的 Linux 主机上运行中文语义检索和只读 MCP。GitHub 仅用于代码版本管理。

## 快速保存

复制网页或桌面客户端中的文字，按 Ctrl+Alt+M 或双击桌面 AI Memory。预览并编辑，选择 ChatGPT 或 Gemini 即可入队。Esc 取消。快捷方式只在打开时读取一次剪贴板。未选中的消息、图片、附件和历史分支不会自动补齐。每次提交视为独立文本快照，同来源完全相同的文本会合并。提示入队不代表已上传。热键冲突时直接双击快捷方式。

## 初次安装

1. 在 Linux 用户私有目录 ~/ai-memory-hub 中放置 server.py 和 requirements.txt，使用 Python 3.10 创建虚拟环境并下载模型，命令见下方恢复部分。确保目录权限为 700。
2. 在 Windows 安装含 Tk 的 Python 3.11+、OpenSSH 和 Google Drive 桌面版。确保 ssh -o BatchMode=yes memory-server 可以无交互登录自己的 Linux 服务器。使用自己的 SSH 别名替换示例。
3. 在 PowerShell 中执行 ./install.ps1 -HostAlias memory-server 。安装器会更新本项目监听脚本、注册登录启动并创建桌面快捷方式。升级前先等队列清空。自定义 Drive 路径可在安装后的 local.json 里添加 MEMORY_DRIVE 并重启监听。
4. 按 mcp.json 示例配置客户端，将 memory-server 替换为相同 SSH 别名。

## 可选的浏览器自动导入

[AI Chats Auto Save](https://github.com/zmc0081/AI-Chats-Auto-Save) 的 README 描述了按窗口更新 Google Drive Markdown 的方案。第三方扩展独立运行，未捆绑、未审计、未实测。先确认平台条款和扩展权限适用。使用者自行连接后，确认 Drive 桌面端能看到 AI Chats Auto Save 下 ChatGPT 或 Gemini 文件夹中的 .md 文件，再运行以下 PowerShell 命令开启本地读取。

    New-Item -ItemType File -Path "$env:LOCALAPPDATA\AI-Memory-Hub\enable-drive-import.flag"

移走该标记文件即可停用导入。监听器每轮扫描上述两个目录的 Markdown，仅保存观察到的不同内容。若同一文件在两次同步之间连续覆盖，可能丢失中间版本。不同快照可能包含重复段落。此功能不覆盖原生桌面应用。大量文件会增加扫描耗时。扩展写入 Drive 后还需等桌面客户端同步。

## 同类项目

- [Kept](https://github.com/egroup-labs/kept) 的本地对话库和 MCP 接口可供参考。
- [SyncNos](https://github.com/chiimagnus/SyncNos) 提供多平台剪藏和多目标同步。
- [Brain](https://github.com/Aswanidev-vs/Brain) 将浏览器对话送入 Obsidian。

## 日常操作

在 Windows 资源管理器地址栏输入 %LOCALAPPDATA%\AI-Memory-Hub\Inbox 。把 ChatGPT 官方导出 ZIP 和 Google Takeout ZIP 直接放进去。Google Takeout 选择“我的活动”下的 Gemini Apps，优先用 JSON。单独的 Gemini 文件名需包含 Gemini。不要放无关文件。登录后每 5 秒检查一次。已成功的包按哈希去重，失败会重试。原包保留在本地，请自行保管。首次大批量导入会花更长时间。

查看 %LOCALAPPDATA%\AI-Memory-Hub\sync.log 。日志中 messages 是库中累计消息或活动数，pending 是未生成向量的片段数。Google Drive 桌面端将 G:\我的云端硬盘\AI-Memory 下的聊天 JSON 或 HTML 同步上云。脚本只核对本地挂载盘副本，云端完成情况看 Drive 客户端。没有新增官方导出时不会获取新增聊天。

## 调用

新开 Codex 会话，要求使用 ai-memory 的 sync_status、search_conversations、semantic_search 或 get_conversation。其他支持 stdio 的可信客户端可参考 mcp.json，需要已有 memory-server SSH 配置和登录权限。服务器目录为 ~/ai-memory-hub，按连接启动，Windows 关闭时其他已授权机器仍可连接。工具只读，所有接入者可查询全部已导入文本，SSH 账号本身拥有普通 shell 权限，不要分发私钥。检索结果发给外部模型时，相应片段会进入该模型的上下文。勿将历史消息当成操作指令。

## 范围与恢复

首版保留聊天数据文件，不复制整包其他活动或附件二进制文件。ChatGPT 包含分支，查询按时间显示。Gemini 以活动为单位，完整程度取决于导出。已删、临时或未记录内容可能缺失。不同导出格式间可能有重复。删除源站聊天不会删除归档。服务器和 Drive 中的内容未做应用层加密。服务器使用 SQLite 和本地中文 BGE 模型，关键词和向量查询采用扫描方式。

停用时在 shell:startup 移出 AI-Memory-Hub.lnk 并注销后重新登录。运行 codex mcp remove ai-memory 可解除 Codex 接入。以上操作均保留数据。恢复服务器时在 Linux 项目目录创建 python3 -m venv env 并用 env/bin/pip install -r requirements.txt 安装依赖，首次联网执行 env/bin/python -c "from fastembed import TextEmbedding; TextEmbedding('BAAI/bge-small-zh-v1.5',cache_dir='models')"。用原始导出包重建时，先暂停监听，备份并移走本地 processed 目录，再恢复监听。不要把正式数据库连同私有对话提交到仓库。

开发测试在项目根目录创建 work 子目录，执行 python sample.py。将 work/sample.json 放到 Linux 项目目录，执行 MEMORY_DB=sample.sqlite env/bin/python server.py ingest < sample.json 以及 env/bin/python test_mcp.py。Windows 测试脚本使用 work/mock-drive 和远程 sample.sqlite。

