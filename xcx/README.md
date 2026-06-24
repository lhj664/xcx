# AI 使用情况小调查

这是一个使用 Python 和 Tkinter 编写的小程序，面向普通用户，用来收集和统计 AI 使用情况。

## 功能

- 填写并提交调查内容
- 查看调查结果列表
- 删除选中结果
- 导出 CSV
- 自动统计填写份数、累计时长、涉及工具数和平均满意度

## 运行方式

1. 安装 Python 3.10+。
2. 在项目目录中运行：

```bash
python app.py
```

程序首次运行后会自动生成本地数据文件 ai_survey_data.json。

这份调查不需要登录，普通用户可以直接填写。

## 发布到 GitHub

先在 GitHub 新建一个空仓库，例如 `ai-usage-survey`，不要勾选初始化 README、.gitignore 或 License。

然后在项目目录依次执行：

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/你的用户名/仓库名.git
git push -u origin main
```

如果你在 Windows 上想少敲命令，可以直接运行项目里的 `publish.ps1`，再传入仓库地址：

```powershell
.\publish.ps1 -RepoUrl "https://github.com/你的用户名/仓库名.git"
```

脚本会自动完成 `git init`、`git add .`、`git commit`、设置远程仓库并推送到 `main` 分支。

## 建议的仓库文件

- app.py：主程序
- README.md：项目说明
- .gitignore：忽略运行时生成的数据文件
- publish.ps1：一键发布脚本
