# 中亚旅行攻略

> **哈萨克斯坦 → 吉尔吉斯斯坦 → 乌兹别克斯坦**（不含塔吉克）
> **出发日期见 [meta/anchor.toml](meta/anchor.toml)，约30天（含咸海）**
> 阿克套移至行程终点（希瓦→跨国火车→阿克套→阿拉木图→北京）

---

## ✅ 签证只需办1个

| 国家 | 状态 |
|------|------|
| 哈萨克斯坦 | 免签30天，无需操作 |
| 乌兹别克斯坦 | 免签30天，无需操作 |
| **吉尔吉斯斯坦** | **电子签，D-8前申请** → [evisa.e-gov.kg](https://www.evisa.e-gov.kg) |

---

## 💰 机票

| 航段 | 价格 | 说明 |
|------|------|------|
| 去程 北京→ALA | ¥1,717 | 长龙航空杭州中转 |
| **回程 ALA→北京** | **¥1,122** | **HH867直飞 ⭐** |
| FRU→TAS | ¥500 | 乌兹别克航空HY778 |
| 阿克套→阿拉木图 | ¥658~788 | DV729/FS7176（单程） |
| **国际总计** | **约¥3,997~4,127** | |

→ 航班详情见 [`flights.md`](library/flights/)

---

## 📍 行程总览

<!-- OVERVIEW_START -->
| 天数 | 地点 | 晚数 | 亮点 |
|------|------|------|------|
| D1-3 | 阿拉木图 | 3 | 升天教堂+绿色巴扎+大阿拉木图湖管道徒步 |
| D4-12 | 比什凯克+伊塞克湖环线 | 9 | 伊塞克湖环线+松克尔湖+明库什鬼镇 |
| D13-25 | 塔什干→阿克套 | 13 | 撒马尔罕+布哈拉+希瓦+咸海+跨国火车 |
| D26-30 | 阿克套+返回 | 5 | Boszhira 2日团+里海+HH867返程 |
<!-- OVERVIEW_END -->

→ 每日详情见 [`days/`](days/) 目录下各段文件
→ 希瓦→阿克套详细攻略见 [`khiva-to-aktau.md`](library/routes/khiva-aktau.md)

---

## 🆕 变更说明

- **v4.1**: 灵活段落系统 — 段内本地编号 + 全局 D-day 自动派生 + 航班/火车集中管理 → 见 [`CHANGELOG.md`](CHANGELOG.md)
- 日期变更：改 `meta/anchor.toml` 后运行 `python meta/sync_dates.py`

---

## ⚠️ 为什么去掉塔吉克

塔吉克签证对中国公民太难：电子签随机拒签率高，贴纸签只给3~7天停留。
→ 签证详情见 [`library/logistics/visas.md`](library/logistics/visas.md)

---

## 🎒 行前准备

**只需要办的事**：
1. ⏰ 吉尔吉斯电子签（D-8前申请）→ [evisa.e-gov.kg](https://www.evisa.e-gov.kg)
2. 💵 美元现金$500~900（新版无折痕）— 行程延长，多带现金
3. 📱 阿拉木图机场买SIM卡（Beeline/Kcell）
4. 🗺️ 离线地图（OsmAnd/Maps.me三国覆盖）
5. 🎫 到塔什干后立刻买全程高铁票（eticket.railway.uz）
   - TAS→SKD→BUH→UGC/希瓦，**高铁票难抢，提前60天可订**
6. 🏨 提前订阿拉木图前2晚+撒马尔罕/布哈拉/希瓦住宿
7. 🔋 充电宝+离线地图（跨国火车段无信号）

必带物品：护照+电子签PDF+唇膏+保湿霜+防晒霜+冲锋衣+运动鞋+转换插头（欧标圆孔）
→ 完整清单见 [`packing.md`](library/logistics/packing-list.md) | 住宿推荐见 [`accommodation.md`](library/logistics/accommodation-tips.md)

---

## 📄 文件导航

```
travel_to_central_asia/
├── README.md                 ← 入口总览
├── STATE.md                  ← 旅行实时状态追踪
├── CHANGELOG.md              ← 版本变更记录
├── meta/                     ← 元数据（日期、行程、脚本）
│   ├── anchor.toml           ← 出发日期（唯一手动改）
│   ├── plan.toml             ← 行程段+航班+火车+事件
│   ├── dates.toml            ← 脚本生成的日期映射
│   └── sync_dates.py         ← 日期同步脚本
├── days/                     ← 行程段（本地Day编号，引用知识库）
│   ├── kazakhstan-almaty.md          ← 阿拉木图 Day 1-3
│   ├── kyrgyzstan.md                 ← 吉尔吉斯 Day 1-9
│   ├── uzbekistan.md                 ← 乌兹别克 Day 1-13
│   ├── kazakhstan-aktau.md           ← 阿克套+返回 Day 1-5
│   └── tajikistan.md         ← 已归档（v2.0旧版）
├── library/                  ← ★ 经验/信息数据库（可复用知识条目）
│   ├── _index.md             ← 索引+分类导航
│   ├── flights/              ← 航线知识
│   │   ├── pek-ala.md        ← 北京→阿拉木图
│   │   ├── ala-pkx.md        ← 阿拉木图→北京
│   │   ├── fru-tas.md        ← 比什凯克→塔什干
│   │   └── sco-ala.md        ← 阿克套→阿拉木图
│   ├── trains/               ← 火车知识
│   │   ├── nukus-aktau.md    ← 跨国火车（希瓦→阿克套）
│   │   ├── uz-highspeed.md   ← 乌兹别克高铁
│   │   └── bishkek-balykchy.md ← 吉尔吉斯铁路
│   ├── borders/              ← 口岸知识
│   │   └── korday.md         ← Korday/Ak-Zhol口岸
│   ├── destinations/         ← 目的地知识
│   │   ├── kz/almaty.md      ← 阿拉木图
│   │   ├── kg/bishkek.md     ← 比什凯克
│   │   └── uz/               ← 塔什干/撒马尔罕/布哈拉/希瓦
│   ├── logistics/            ← 通用后勤
│   │   └── visas.md          ← 签证总览
│   ├── routes/               ← 多段路线攻略
│   │   └── khiva-aktau.md       ← 希瓦→阿克套
│   └── platforms/            ← 工具平台经验
└── guides/                   ← （已迁移至 library/ 和 meta/plan-details.md）
```

→ 日常看 **README** + **days/** 行程段 + **library/** 知识条目
→ 行前准备看 **meta/plan-details.md**

---

