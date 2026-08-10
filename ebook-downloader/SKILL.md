---
name: ebook-downloader
description: 从 GitHub 批量下载开源电子书（PDF/TXT），支持按主题/作者/语言搜索和批量下载。TRIGGER when: 用户想要下载电子书、"帮我找本书"、"批量下载电子书"、"download books github"。DO NOT TRIGGER when: 用户只是查询书籍信息而不需要下载。
origin: community
---

# eBook Downloader — GitHub 开源电子书批量下载

从 GitHub 上的开源电子书仓库批量搜索和下载 PDF/TXT 格式的电子图书。

## 设计理念

遵循 **"AI 是程序员，你是架构师和质检员"** 的原则：
- **战略目标**：低成本获取大量合法开源电子书
- **架构设计**：GitHub Search API → 筛选有效仓库 → 解析目录 → 批量下载
- **细节约束**：优先 PDF/TXT、限速防封、去重、断点续传

## 核心流程

```
用户输入关键词/主题
       │
       ▼
Phase 1: 搜索 GitHub 电子书仓库
  │  使用 GitHub Search API
  │  查询范围: 仓库名包含 book/ebook/library 且文件大小>100KB
  │  按 Stars 排序，取前 20 个活跃仓库
       │
       ▼
Phase 2: 筛选高质量仓库
  │  条件: Star > 50, 最近1年有更新, 包含 PDF 或 TXT 文件
  │  排除: 侵权内容、过期仓库、无 README 的
       │
       ▼
Phase 3: 解析仓库文件结构
  │  递归列出仓库中的 PDF/TXT 文件
  │  提取书名、作者、文件大小、更新时间
       │
       ▼
Phase 4: 批量下载
  │  限速: 每秒 2 个请求（防止被封）
  │  去重: 按文件名+大小 MD5 去重
  │  断点: 支持下载中断后继续
  │  输出: 保存到指定的本地目录
       │
       ▼
Phase 5: 生成报告
  │  成功下载数量 / 失败数量 / 跳过数量
  │  总大小统计
  │  失败原因分类
```

## 使用方法

### 方式一：一键批量下载

```
/ebook-download 主题关键词 保存路径

示例:
  /ebook-download "machine learning" ~/books/ml
  /ebook-download "python 编程" ~/books/python
  /ebook-download "计算机经典" ~/books/cs-classics
```

### 方式二：分步控制

```
1. /ebook-search "操作系统"          # 搜索并预览结果
2. /ebook-list                       # 列出所有找到的书
3. /ebook-select 1,3,5-10            # 选择要下载的书
4. /ebook-download                   # 开始下载
```

## 支持的 GitHub 电子书仓库类型

| 类型 | 示例 | 特点 |
|------|------|------|
| **PDF 集合** | freepdfbooks, awesome-pdf-books | 文件集中，下载快 |
| **分类整理** | EbookHub, free-programming-books | 按语言/领域分目录 |
| **中文资源** | github.com/justjavac/free-programming-books/blob/master/translations/zh/README.md | 有中文翻译版 |

## 配置选项

```
--format pdf,txt       文件格式过滤（默认: pdf,txt）
--max-results 100      最多下载多少本（默认: 100）
--rate-limit 2         每秒下载请求数（默认: 2，防封）
--output-dir ~/books   保存目录
--continue             支持断点续传
--verbose              显示详细日志
```

## 错误处理

| 错误类型 | 处理方式 |
|----------|----------|
| 403 Forbidden | 自动降低速率，等待后重试 |
| 404 Not Found | 记录到失败列表，跳过 |
| 文件大小为 0 | 跳过并标记为无效链接 |
| 网络中断 | 保存进度，支持 resume |
| 文件损坏 | 标记为 corrupted，不覆盖原文件 |

## 安全注意事项

- **不下载**涉及版权不明的付费书籍
- **仅下载** Apache/MIT/GPL 等开源许可证的内容
- 下载前显示仓库许可协议，让用户确认
- 不存储任何人的 GitHub Token（如需鉴权用环境变量传入）

## 输出示例

```
📚 eBook Download Report
━━━━━━━━━━━━━━━━━━━━━━━
搜索关键词: machine learning
仓库数量: 5
符合条件的书: 156

✅ 成功下载: 142 (总大小: 8.3 GB)
⏭️  跳过: 10 (已存在/重复)
❌ 失败: 4 (2个404, 1个网络超时, 1个文件损坏)

下载目录: ~/books/ml/
进度日志: ~/.ebook-downloader/logs/
━━━━━━━━━━━━━━━━━━━━━━━
```

## 参考项目

- awesome-free-programming-books: https://github.com/EbookFoundation/free-programming-books
- free-programming-books (中文版): https://github.com/justjavac/free-programming-books
- awesome-pdf-books: https://github.com/benbusby/awesome-pdf-books
