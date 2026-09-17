# GitHub Actions 部署指南

## 第一步：创建 GitHub 仓库

1. 访问 https://github.com/new
2. 仓库名称：`jiancegonggao`（可自定义）
3. 选择 **Private**（私有仓库，代码保密）
4. 勾选 **Add a README file**
5. 点击 **Create repository**

## 第二步：上传代码

### 方法一：使用 Git 命令行

```bash
# 在项目目录执行
cd "E:\夏令营\网页检测\网页检测"

# 初始化 git（如果还没有）
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit"

# 关联远程仓库（替换为你的用户名）
git remote add origin https://github.com/Zzh-an/jiancegonggao.git

# 推送到 GitHub
git branch -M main        # 如需把默认分支改名为 main，可执行这行
git push -u origin master # 当前仓库默认分支是 master，用 master 即可
```

### 方法二：直接上传

1. 在 GitHub 仓库页面点击 **Add file** → **Upload files**
2. 拖拽所有文件（`.github` 文件夹也要上传）
3. 点击 **Commit changes**

## 第三步：配置 Webhook 密钥

1. 进入仓库 **Settings** → **Secrets and variables** → **Actions**
2. 点击 **New repository secret**
3. Name: `WECHAT_WEBHOOK`
4. Value: 填入你的企业微信机器人 Webhook 地址
5. 点击 **Add secret**

## 第四步：启用 Actions

1. 进入仓库 **Actions** 标签页
2. 点击 **I understand my workflows, go ahead and enable them**
3. 流程会自动运行，查看日志确认是否成功

## 定时说明

当前配置：每天 5 次
- UTC 时间：00:00, 04:00, 08:00, 12:00, 14:00
- 北京时间：08:00, 12:00, 16:00, 20:00, 22:00

如需调整，编辑 `.github/workflows/monitor.yml` 中的 cron 表达式（**注意是 UTC 时间**）。

## 状态持久化

程序运行产生的状态文件（`.state/` 目录）通过 **GitHub Actions Cache** 保存，无需 git push 权限。
首次运行会推送全部公告，之后只推送新增公告。

如需清空状态重新推送全部，见 README 的「状态管理」章节。

## 手动触发

在 Actions 页面点击 **Run workflow** 即可立即执行一次。

## 查看运行日志

1. 进入 **Actions** 标签页
2. 点击最新的运行记录
3. 查看步骤日志，确认推送是否成功
