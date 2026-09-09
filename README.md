# 南京林业大学通知公告监测系统

自动化检测南林研究生院、教务处、学院等网站的通知公告，有新内容时通过企业微信推送通知。

## 已配置监测站点

| 监测任务 | 网址 | 检测间隔 |
|---------|------|---------|
| 研究生院-培养工作通知 | https://gsnfu.njfu.edu.cn/pygz/tzgg/index.html | 120 分钟 |
| 研究生院-学位工作通知 | https://gsnfu.njfu.edu.cn/xwgz/tzgg/index.html | 120 分钟 |
| 机电学院通知 | https://jidian.njfu.edu.cn/tzgg/index.html | 180 分钟 |
| 教务处通知 | https://jwc.njfu.edu.cn/jxyj/tzgg/index.html | 180 分钟 |

## 快速开始

### 1. 配置企业微信机器人

1. 在企业微信群中添加「群组机器人」
2. 复制 Webhook 地址
3. 复制 `.env.example` 为 `.env`：
   ```bash
   copy .env.example .env
   ```
4. 编辑 `.env` 文件，填入你的 Webhook：
   ```env
   WECHAT_WEBHOOK=https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=你的密钥
   ```

### 2. 运行程序

```bash
cd E:\夏令营\网页检测\网页检测
python main.py
```

### 3. 查看效果

程序启动后会立即检查所有站点，有新通知时会推送到企业微信群。之后按设定的间隔自动检测。

## 项目结构

```
网页检测/
├── main.py          # 主程序入口（定时调度器）
├── monitor.py       # 网页监测核心模块
├── notifier.py      # 企业微信推送模块
├── monitors.yaml    # 监测任务配置
├── requirements.txt # Python 依赖
├── .env.example     # 环境变量示例
└── README.md        # 使用说明
```

## 技术说明

这些网站使用南林高校 CMS 系统，通知数据嵌入在页面的 JavaScript 变量中（`dataList`）。程序通过正则表达式提取并解析 JSON 数据，无需浏览器渲染。

## 注意事项

1. **网络环境**：确保能访问 `njfu.edu.cn` 域名
2. **Webhook 安全**：建议设置机器人 IP 白名单
3. **调整间隔**：可在 `monitors.yaml` 中修改 `interval_minutes`
4. **添加新站点**：参考现有配置格式添加到 `monitors.yaml`

## 常见问题

**Q: 收不到推送？**
- 检查 `.env` 文件是否正确配置
- 检查企业微信群是否允许机器人发送消息
- 查看控制台日志确认程序正常运行

**Q: 如何添加新的监测站点？**
编辑 `monitors.yaml`，添加新的监测任务即可。如果网站结构不同，可能需要修改 `monitor.py` 中的解析逻辑。

**Q: 如何在后台持续运行？**
- Windows: 使用任务计划程序设置开机启动
- Linux/Mac: 使用 systemd 或 nohup

