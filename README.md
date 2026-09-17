# 南京林业大学通知公告监测系统

自动监测南京林业大学官网、研究生院、教务处、学院等网站的通知公告，发现新内容时通过**企业微信机器人**推送。

运行在 **GitHub Actions** 上，无需自己开电脑或买服务器。

---

## 监测站点

| 监测任务 | 网址 | 备注 |
|---------|------|------|
| 学校官网-通知公告 | https://www.njfu.edu.cn/tzgg/ | 详情页需统一身份认证 |
| 研究生院-培养工作通知 | https://gsnfu.njfu.edu.cn/pygz/tzgg/index.html | |
| 研究生院-学位工作通知 | https://gsnfu.njfu.edu.cn/xwgz/tzgg/index.html | |
| 机电学院通知 | https://jidian.njfu.edu.cn/tzgg/index.html | |
| 教务处通知 | https://jwc.njfu.edu.cn/sy/tzgg/index.html | |

---

## 工作原理

```
GitHub Actions 定时触发（北京时间 8:00 / 12:00 / 16:00 / 20:00 / 22:00）
        ↓
1. 拉取代码
2. 恢复状态缓存（上次已推送的公告 URL 列表）
3. 运行 main.py：
     抓取各站点列表页 → 解析嵌入在 <script> 中的 dataList JSON
     → 与已推送记录对比 → 只推送新增公告到企业微信
     → 更新状态文件
4. 保存状态缓存
        ↓
容器销毁，等待下次触发
```

**关键点：** 每次运行都是全新容器，靠 **GitHub Actions Cache** 保存状态，因此：
- 首次运行 → 推送当前页面全部公告
- 之后每次 → 只推送真正新增的
- 状态与代码仓库解耦，不需要 git push 权限

---

## 部署步骤

### 1. 准备企业微信机器人

1. 在企业微信群 → 设置 → 群机器人 → 添加机器人
2. 复制生成的 Webhook 地址（形如 `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx`）

### 2. 上传代码到 GitHub

```bash
git add .
git commit -m "Update"
git push
```

### 3. 配置 Webhook 密钥

仓库页面 → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**

| Name | Value |
|------|-------|
| `WECHAT_WEBHOOK` | 你的企业微信机器人 Webhook 地址 |

### 4. 启用 Actions

进入 **Actions** 标签页 → 点击 **I understand my workflows, go ahead and enable them**

之后每 4 小时自动运行一次，也可以点 **Run workflow** 手动触发。

---

## 本地运行

```powershell
cd "E:\夏令营\网页检测\网页检测"
.\venv\Scripts\python.exe main.py
```

或先激活虚拟环境：

```powershell
.\venv\Scripts\activate
python main.py
```

本地运行需要 `.env` 文件（从 `.env.example` 复制并填入 Webhook）：

```env
WECHAT_WEBHOOK=https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=你的密钥
```

---

## 添加新站点

编辑 `monitors.yaml`，追加一条配置：

```yaml
monitors:
  - name: "某某学院通知"
    url: "https://xxx.njfu.edu.cn/tzgg/index.html"
    type: "js_data"
    interval_minutes: 360
```

| 字段 | 说明 |
|------|------|
| `name` | 推送消息里显示的站点名称 |
| `url` | 通知公告**列表页**地址（不是详情页） |
| `type` | 解析方式，南林各站点统一用 `js_data` |
| `interval_minutes` | 保留字段，实际调度由 workflow 的 cron 决定 |

改完后 `git push`，下次运行生效。

**判断站点是否适配：** 用浏览器打开列表页，查看源码搜索 `dataList`，如果有 `var dataList=[{"infolist":[...]}]` 就通用。

---

## 状态管理

### 清空状态，重新推送全部公告

**方法一：删除 Actions 缓存（推荐）**

1. 打开 `https://github.com/Zzh-an/jiancegonggao/settings/actions/caches`
   （或从 **Actions** 页面的左侧 **Caches** 进入）
2. 删除所有 `monitor-state-` 开头的缓存
3. 手动触发一次 workflow

**方法二：修改 cache key 前缀**

编辑 `.github/workflows/monitor.yml`，把 `monitor-state-` 改成 `monitor-state-v2-`，旧缓存自动失效。以后每次重置递增版本号即可。

### 调整运行时间

编辑 `.github/workflows/monitor.yml` 的 cron 表达式（**UTC 时间**，北京时间 = UTC + 8）：

```yaml
- cron: '0 0,4,8,12,14 * * *'   # UTC 0/4/8/12/14 → 北京 8/12/16/20/22 点
```

---

## 项目结构

```
网页检测/
├── main.py                      # 单次运行入口：检查全部站点 → 推送 → 退出
├── monitor.py                   # 抓取与解析（dataList JSON、URL 补全、状态读写）
├── notifier.py                  # 企业微信 Markdown 推送
├── monitors.yaml                # 监测站点配置
├── requirements.txt             # Python 依赖
├── .env.example                 # 本地运行的环境变量示例
├── .github/workflows/monitor.yml # GitHub Actions 定时任务
├── GITHUB_SETUP.md              # 部署指南
└── README.md
```

---

## 常见问题

**Q：收不到推送？**

按顺序检查：
1. 仓库 **Settings → Secrets** 里 `WECHAT_WEBHOOK` 是否配置正确
2. **Actions** 页面看运行日志，确认 `推送成功`
3. 企业微信群里机器人是否被移出或禁用

**Q：推送的链接点不开？**

- 学校官网（`www.njfu.edu.cn`）的通知详情页需要**统一身份认证**，链接会跳转到 `uia.njfu.edu.cn` 登录页
- **列表页监测不受影响**，只是查看正文需要登录
- 建议：浏览器登录一次后，Cookie 通常可保持 1~2 周，期间点击链接自动免登录

**Q：Actions 运行失败说抓不到页面？**

- GitHub Actions 跑在境外服务器，若某站点限制校外 IP 会抓取失败
- 查看日志中该站点是否输出 `获取页面失败`
- 这种情况该站点只能改回本地运行

**Q：定时不准时？**

GitHub Actions 的 cron 在高负载时会排队延迟，通常延迟几分钟到几十分钟，属于正常现象。

**Q：怎么只让某个站点重新推送？**

删除全部缓存会重推所有站点。如果只想重推单个站点，可以修改该站点的 URL（加个无关紧要的查询参数），这样它对应的状态文件名会变化，等同于首次运行。
