# tobacco

> 烟草招聘信息采集工具 · Tobacco Recruitment Information Collector

本项目用于自动采集烟草行业（国家烟草专卖局等）公开发布的招聘信息。

## 功能

- 抓取烟草行业官方网站的公开招聘公告
- 将结果以 JSON 格式保存到本地文件（`tobacco_jobs.json`）

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行采集

```bash
python scraper.py
```

采集结果保存在 `tobacco_jobs.json`，每条记录包含：

| 字段 | 说明 |
|------|------|
| `title` | 招聘职位 / 公告标题 |
| `company` | 招聘单位 |
| `location` | 工作地点 |
| `deadline` | 报名截止日期 |
| `url` | 原文链接 |
| `source` | 数据来源站点 |
| `collected_at` | 采集时间 |

## 项目结构

```
tobacco/
├── scraper.py        # 主采集脚本
├── config.py         # 配置（输出文件、请求头等）
├── requirements.txt  # Python 依赖
└── README.md
```

## 许可证

[MIT](LICENSE)
