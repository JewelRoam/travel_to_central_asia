# SophHub 商店技能搜索记录

> 搜索时间：2026-04-25 00:09 GMT+8
> 命令：npx sophhub list --type store --json

---

## 旅行相关技能

| 技能名 | 版本 | 描述 | 状态 |
|--------|------|------|------|
| **flyai** | 1.0.10 | 飞猪旅行：机票、酒店、景点门票、旅行搜索与预订 | ✅ 已安装 |
| **google-maps** | 1.0.0 | 谷歌地图：搜索、路线规划、地点推荐与实时交通信息 | 待安装 |
| **didi-ride** | 1.0.0 | 滴滴出行：打车、路线规划、周边搜索、订单查询 | 国内专用，不适用于中亚 |
| **xiaohongshu** | 1.0.0 | 小红书创作助手：笔记创建、读取、更新、删除与搜索 | 已内置(不同版本) |

---

## flyai 安装记录

```bash
# 搜索商店技能
npx -y sophhub list --type store --json

# 安装flyai到/app/skills/
npx -y sophhub download flyai -o /app/skills/
# 输出: ✓ flyai (1.0.10) → /app/skills/flyai

# CLI测试（无需全局安装，用npx直接运行）
npx @fly-ai/flyai-cli search-flight --origin "北京" --destination "阿拉木图" --dep-date 2026-05-22 --sort-type 3
# 成功返回JSON数据 ✅

# 首次搜索返回酒店数据（自然语言搜索解析为酒店）
npx @fly-ai/flyai-cli fliggy-fast-search --query "北京 阿拉木图 航班 2026年5月"
# 返回阿拉木图10家酒店数据（非航班）
```

---

## flyai-cli 使用方法

### 搜索航班（结构化）
```bash
npx @fly-ai/flyai-cli search-flight \
  --origin "北京" \
  --destination "阿拉木图" \
  --dep-date 2026-05-22 \
  --sort-type 3  # 价格低→高
```

### 搜索直飞航班
```bash
npx @fly-ai/flyai-cli search-flight \
  --origin "北京" \
  --destination "阿拉木图" \
  --dep-date 2026-05-22 \
  --journey-type 1  # 仅直飞
```

### 搜索酒店
```bash
npx @fly-ai/flyai-cli search-hotels \
  --query "阿拉木图酒店"
```

### 搜索景点/POI
```bash npx @fly-ai/flyai-cli search-poi \
  --query "阿拉木图景点"
```

### 综合搜索（自然语言）
```bash
npx @fly-ai/flyai-cli fliggy-fast-search \
  --query "阿拉木图旅游攻略"
```

---

## 体验模式限制

飞猪flyai-cli当前为体验模式，有以下限制：
1. 部分搜索结果可能受限（数据不完整）
2. 6月9日CZ6052直飞查不到（可能就是体验模式数据缺失）
3. 酒店搜索不返回价格数据（price: null）
4. 需正式API Key解锁完整服务：https://flyai.open.fliggy.com/

---

## google-maps 技能（待评估）

google-maps技能可用于中亚路线规划，但需要评估是否支持中亚地区的数据覆盖。
安装命令：
```bash
npx -y sophhub download google-maps -o /app/skills/
```

---

## 其他可能有用的技能

| 技能名 | 描述 | 对行程的用处 |
|--------|------|------------|
| weather | 天气查询 | 中亚6月天气查询 |
| sophnet-tts | 语音合成 | 生成塔吉克/乌兹别克常用短语语音 |
| web-scraper | 网页抓取 | 抓取小红书游记内容 |

*更新: 2026-04-25*