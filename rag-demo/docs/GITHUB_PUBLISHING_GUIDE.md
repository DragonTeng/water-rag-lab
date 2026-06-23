# GitHub 发布与隐私处理指南

## 推荐策略

本项目建议采用“公开仓库 + 本地私密材料”分离策略。

公开 GitHub 仓库只放：

- RAG Demo 代码
- 学习过程文档
- 脱敏后的项目说明
- 测试用公开样例资料

不要放：

- 简历原文
- 手机号、邮箱、身份证、地址等个人信息
- 求职投递表
- 未脱敏公司项目细节
- 客户名称、合同金额、内部数据
- 原始聊天全文

## 为什么不建议上传完整会话

完整会话里通常会包含：

- 个人求职方向和薪资预期
- 简历内容
- 真实联系方式
- 对公司项目的描述
- 对职业短板的分析

这些内容适合本地保存或放私有仓库，不适合公开。

## 替代方案：上传公开学习日志

本仓库已经提供公开版学习日志：

- `docs/LEARNING_JOURNAL_PUBLIC.md`

它保留了学习轨迹：

- 为什么做这个项目
- 每个阶段学了什么
- 当前 Demo 和真实 RAG 的区别
- 后续升级计划

但去掉了个人隐私和求职敏感信息。

## 推荐仓库结构

公开仓库只使用 `rag-demo/` 目录作为仓库根目录：

```text
water-rag-lab/
  app/
  data/
  docs/
  scripts/
  tests/
  README.md
  LEARNING_GUIDE.md
  pyproject.toml
  uv.lock
```

不要把上层工作区作为公开仓库根目录，因为上层包含 `career/`。

## 初始化公开仓库

```powershell
cd E:\workspace\incubate-workspace\智能问答\rag-demo
git init
git add .
git status
git commit -m "init water rag learning project"
```

在 GitHub 新建仓库：

```text
Repository name: water-rag-lab
Visibility: Public
不要勾选 Add README
不要勾选 Add .gitignore
不要勾选 License
```

然后推送：

```powershell
git branch -M main
git remote add origin https://github.com/<your-name>/water-rag-lab.git
git push -u origin main
```

## 每次更新流程

```powershell
git status
git add .
git commit -m "docs: update rag learning journal"
git push
```

## 提交信息建议

```text
docs: add public rag learning journal
docs: add phase 2 process notes
feat: add embedding retrieval prototype
feat: add vector store adapter
feat: add llm answer generation
test: add semantic retrieval cases
docs: update interview notes
```

## 公开前检查清单

每次 push 前先检查：

```powershell
git status
git diff --cached
```

确认没有出现：

- 手机号
- 邮箱
- 简历
- 薪资
- 投递记录
- 公司内部敏感描述
- `.venv`
- `.pytest_cache`
- `data/vector_store.json`

## 私密材料怎么保存

如果你确实想保存完整会话和求职材料，建议：

- 放本地目录，不上传
- 或新建 Private 仓库
- 或写入 `private/` 目录并加入 `.gitignore`

示例：

```gitignore
private/
career/
*.pdf
*.docx
```
