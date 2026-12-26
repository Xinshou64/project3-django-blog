# 琪建手记 · Django 个人博客

Python Project 3。访客可以按日期浏览或搜索全部文章。登录用户可以发布文章，作者可以编辑自己的原文。使用 Django 5.2.20、SQLite 和 Django 模板，插画和样式随项目一起提供。本机测试环境为 Windows、Python 3.14.0。

## 在 Windows 上运行

请先安装 Python。在包含 `manage.py` 的目录打开 PowerShell，依次执行以下命令。首次安装依赖需要联网。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

打开 [首页](http://127.0.0.1:8000/) 或 [管理后台](http://127.0.0.1:8000/admin/)。在终端按 Ctrl+C 停止。再次启动时只需执行最后一条命令。macOS 或 Linux 可用 `python3 -m venv .venv` 创建环境，并把命令里的解释器路径换成 `.venv/bin/python`。

## 从空数据库准备数据

1. 在管理后台用刚才创建的超级用户登录。在用户管理中创建两个普通用户 A 和 B，设置各自的密码，保留普通用户权限。个人信息中的名字可用作文章署名。留空时显示用户名。
2. 在后台的 Blogs → 博文里添加两篇短文，填写标题、正文，作者选择 A。保存后退出管理后台。
3. 打开首页，确认两篇文章按创建时间从新到旧排列。进入文章页时可从地址栏读取文章编号。
4. 站点昵称、个人介绍和关于页在 `blogs/profile.py` 中配置。文章署名来自作者账号，在后台用户资料里修改。示例内容需要根据个人情况调整。

## 验收流程

| 身份 | 操作 | 预期结果 |
| --- | --- | --- |
| 游客 | 看首页和文章，再访问 `/posts/new/` | 全文公开，发文需要登录 |
| A | 登录，发表一篇文章，记下页面网址 | 总数从 2 变成 3，作者为 A |
| A | 编辑标题，保存并刷新 | 标题更新，网址和总数不变 |
| B | 登录，在同一篇文章的网址末尾加 `edit/` | 收到 403，文章保持不变 |
| 游客 | 退出后再打开文章 | 可以读到 A 保存的新标题和正文 |

运行 `python manage.py test` 前请确保已激活虚拟环境，或使用上面的解释器完整路径。测试使用独立的临时数据库。

## 代码导读

- `Blog/urls.py` 连接后台、登录和博客路由。`blogs/urls.py` 将路径分配给视图。
- `blogs/models.py` 定义 BlogPost 的标题、正文、创建时间和作者。数据库迁移在 `blogs/migrations/`。
- `blogs/forms.py` 只允许输入标题和正文。新增、编辑使用两个页面，共用同一套字段验证。
- `blogs/views.py` 的 new_post 从当前会话获取作者。edit_post 先检查用户是否为作者，再用 `instance=post` 加载或更新原记录。
- `blogs/templates/` 存放页面模板，`blogs/static/blogs/` 存放 CSS 和本地 SVG 插画。归档支持按标题与正文搜索。
- `blogs/tests.py` 覆盖公开阅读、登录退出、发文、权限、编辑、输入校验、搜索及文本转义。

## 本地开发与提交

本项目开启 DEBUG 供本地课堂演示，首次运行自动生成本机密钥。Git 忽略本地数据库、密钥、缓存和虚拟环境。保留迁移文件，提交前检查仓库中没有账号密码。依照课程《Web Mechanics》《Django》《个人博客作业要求》中的个人博客示例和命名实现。
