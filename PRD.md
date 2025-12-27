# 无意义打卡系统 PRD (Product Requirements Document)

## 1. 项目概述

### 1.1 项目名称
Meaningless Check-in System (无意义打卡系统)

### 1.2 项目定位
一个极简主义的打卡系统，故意去除所有gamification元素和额外激励机制，只保留最基础的打卡、积分累积和排名功能。

### 1.3 核心理念
- **无额外奖励**：没有连续登录奖励、时间段奖励、排名奖励等任何激励机制
- **纯粹的数字累积**：用户打卡只是为了看数字增长
- **简单的竞争**：只有一个排行榜，展示谁的积分更高

---

## 2. 核心功能

### 2.1 用户系统
- **注册**：用户输入用户名即可注册（无需密码）
- **登录**：输入用户名即可登录
- **用户唯一性**：用户名全局唯一

### 2.2 打卡机制
- **打卡频率**：每天只能打卡一次（基于UTC+8时区，每天0点重置）
- **积分获得**：每次打卡固定获得 10 分
- **打卡记录**：记录用户最新一次打卡时间

### 2.3 排行榜系统
- **显示规则**：
  - Top 50：显示积分最高的前50名用户
  - 自己周围：显示自己排名前后各5名用户（如果不在Top 50内）
- **排名信息**：
  - 排名序号
  - 用户名
  - 总积分
  - 最后打卡时间

### 2.4 实时统计
- **过去1分钟签到人数**：显示最近60秒内有多少人完成了打卡
- **今日已打卡人数**：显示今天（UTC+8时区）内已完成打卡的总人数

---

## 3. 技术架构

### 3.1 技术栈
- **后端框架**：Python + FastAPI
- **数据库**：SQLite
- **CLI框架**：Click 或 Typer
- **HTTP客户端**：httpx 或 requests

### 3.2 架构设计
```
┌─────────────────┐
│   CLI Client    │  (命令行工具)
└────────┬────────┘
         │ HTTP/REST
         ↓
┌─────────────────┐
│  FastAPI Server │  (后端服务)
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  SQLite DB      │  (数据存储)
└─────────────────┘
```

### 3.3 部署方式
- **开发环境**：本地运行服务器 + CLI客户端
- **生产环境**：服务器部署FastAPI，用户通过CLI连接

---

## 4. 数据模型

### 4.1 用户表 (users)
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    total_score INTEGER DEFAULT 0,
    last_checkin_time TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 4.2 打卡记录表 (checkins)
```sql
CREATE TABLE checkins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    checkin_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    score_earned INTEGER DEFAULT 10,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### 4.3 索引设计
```sql
CREATE INDEX idx_users_score ON users(total_score DESC);
CREATE INDEX idx_checkins_time ON checkins(checkin_time DESC);
CREATE INDEX idx_checkins_user ON checkins(user_id);
```

---

## 5. API设计

### 5.1 用户相关

#### POST /api/users/register
注册新用户
```json
Request:
{
    "username": "string"
}

Response:
{
    "user_id": 1,
    "username": "string",
    "message": "User registered successfully"
}
```

#### POST /api/users/login
用户登录（验证用户名是否存在）
```json
Request:
{
    "username": "string"
}

Response:
{
    "user_id": 1,
    "username": "string",
    "total_score": 0,
    "last_checkin_time": "2025-12-27T10:30:00"
}
```

#### GET /api/users/{username}
获取用户信息
```json
Response:
{
    "user_id": 1,
    "username": "string",
    "total_score": 100,
    "last_checkin_time": "2025-12-27T10:30:00",
    "created_at": "2025-12-01T08:00:00"
}
```

### 5.2 打卡相关

#### POST /api/checkin
用户打卡
```json
Request:
{
    "username": "string"
}

Response (成功):
{
    "success": true,
    "score_earned": 10,
    "total_score": 110,
    "checkin_time": "2025-12-27T10:30:00",
    "message": "Check-in successful!"
}

Response (今日已打卡):
{
    "success": false,
    "message": "You have already checked in today",
    "next_checkin_available": "2025-12-28T00:00:00"
}
```

### 5.3 排行榜相关

#### GET /api/leaderboard
获取排行榜
```json
Query Parameters:
- username: string (可选，用于获取用户周围排名)

Response:
{
    "top_50": [
        {
            "rank": 1,
            "username": "user1",
            "total_score": 1000,
            "last_checkin_time": "2025-12-27T10:30:00"
        },
        ...
    ],
    "current_user": {
        "rank": 123,
        "username": "current_user",
        "total_score": 500,
        "last_checkin_time": "2025-12-27T09:00:00"
    },
    "around_user": [
        {
            "rank": 118,
            "username": "user_above_5",
            "total_score": 510,
            "last_checkin_time": "2025-12-27T08:00:00"
        },
        ...
        {
            "rank": 128,
            "username": "user_below_5",
            "total_score": 490,
            "last_checkin_time": "2025-12-26T10:00:00"
        }
    ]
}
```

### 5.4 统计相关

#### GET /api/stats/recent-checkins
获取最近1分钟打卡人数
```json
Response:
{
    "count": 15,
    "time_window": "60 seconds",
    "timestamp": "2025-12-27T10:30:00"
}
```

#### GET /api/stats/today-checkins
获取今日已打卡人数
```json
Response:
{
    "count": 342,
    "date": "2025-12-27",
    "timezone": "UTC+8"
}
```

#### GET /api/stats
获取所有统计信息（综合接口）
```json
Response:
{
    "recent_checkins": {
        "count": 15,
        "time_window": "60 seconds"
    },
    "today_checkins": {
        "count": 342,
        "date": "2025-12-27"
    },
    "timestamp": "2025-12-27T10:30:00"
}
```

---

## 6. CLI命令设计

### 6.1 命令模式

支持两种使用方式：
1. **单命令模式**：直接执行命令并退出
2. **交互式模式**：进入交互式shell，可连续执行多个命令

### 6.2 命令列表

#### 注册用户
```bash
# 单命令模式
$ checkin register <username>

# 交互式模式
> register <username>
```

#### 登录
```bash
# 单命令模式
$ checkin login <username>

# 交互式模式
> login <username>
```

#### 打卡
```bash
# 单命令模式
$ checkin check

# 交互式模式
> check
```

#### 查看排行榜
```bash
# 单命令模式
$ checkin rank

# 交互式模式
> rank
```

#### 查看个人信息
```bash
# 单命令模式
$ checkin me

# 交互式模式
> me
```

#### 查看实时统计
```bash
# 单命令模式
$ checkin stats

# 交互式模式
> stats
```

#### 进入交互式模式
```bash
$ checkin shell
# 或直接运行
$ checkin
```

#### 退出交互式模式
```bash
> exit
# 或
> quit
```

### 6.3 输出示例

#### 打卡成功
```
✓ Check-in successful!
  Score earned: +10
  Total score: 110
  Time: 2025-12-27 10:30:00

  Recent activity: 15 people checked in during the last minute
```

#### 今日已打卡
```
✗ You have already checked in today
  Next check-in available: 2025-12-28 00:00:00
```

#### 排行榜显示
```
=== Leaderboard (Top 50) ===
Rank  Username        Score    Last Check-in
----  ------------    -----    ----------------
1     alice           1000     2025-12-27 10:30
2     bob             950      2025-12-27 09:15
3     charlie         920      2025-12-27 08:00
...
50    user50          500      2025-12-26 15:30

=== Your Ranking ===
Rank  Username        Score    Last Check-in
----  ------------    -----    ----------------
118   user_above_5    510      2025-12-27 08:00
...
123   YOU             500      2025-12-27 09:00  ← You are here
...
128   user_below_5    490      2025-12-26 10:00
```

#### 统计信息显示
```
=== Check-in Statistics ===

Today's Check-ins:     342 people
Recent Activity:       15 people (last 1 minute)

Updated at: 2025-12-27 10:30:00
```

---

## 7. 非功能性需求

### 7.1 性能要求
- **响应时间**：API响应时间 < 200ms（正常负载下）
- **并发支持**：支持至少100个并发用户
- **数据库查询**：排行榜查询优化，使用索引

### 7.2 数据一致性
- **打卡限制**：严格保证每天只能打卡一次（基于UTC+8时区）
- **积分准确性**：确保积分计算准确，无重复计分
- **排名实时性**：排名数据实时更新

### 7.3 可用性
- **错误处理**：友好的错误提示信息
- **日志记录**：记录关键操作日志（打卡、注册等）
- **数据备份**：定期备份SQLite数据库

### 7.4 安全性
- **输入验证**：用户名长度限制（3-20字符）、字符限制（字母数字下划线）
- **SQL注入防护**：使用参数化查询
- **频率限制**：防止恶意刷接口（可选）

---

## 8. 项目结构

```
meaningless-check-in/
├── server/                 # 后端服务
│   ├── main.py            # FastAPI应用入口
│   ├── models.py          # 数据模型
│   ├── database.py        # 数据库连接和操作
│   ├── api/               # API路由
│   │   ├── users.py       # 用户相关API
│   │   ├── checkin.py     # 打卡相关API
│   │   ├── leaderboard.py # 排行榜API
│   │   └── stats.py       # 统计API
│   └── utils.py           # 工具函数
├── cli/                   # CLI客户端
│   ├── main.py            # CLI入口
│   ├── commands.py        # 命令实现
│   ├── api_client.py      # API客户端
│   └── display.py         # 输出格式化
├── data/                  # 数据目录
│   └── checkin.db         # SQLite数据库
├── requirements.txt       # Python依赖
└── README.md             # 项目说明
```

---

## 9. 开发实施计划

### 9.1 第一阶段：后端基础
- 搭建FastAPI项目框架
- 设计并创建数据库表结构
- 实现用户注册和登录API
- 实现打卡核心逻辑（每日限制、积分计算）

### 9.2 第二阶段：排行榜和统计
- 实现排行榜查询逻辑（Top 50 + 周围排名）
- 实现实时统计功能（过去1分钟打卡人数）
- 优化数据库查询性能

### 9.3 第三阶段：CLI客户端
- 搭建CLI框架（支持单命令和交互式模式）
- 实现API客户端封装
- 实现各个命令功能
- 美化输出格式

### 9.4 第四阶段：测试和优化
- 功能测试
- 性能测试和优化
- 错误处理完善
- 文档编写

---

## 10. 技术依赖

### 10.1 后端依赖
```
fastapi>=0.104.0
uvicorn>=0.24.0
pydantic>=2.5.0
python-dateutil>=2.8.2
```

### 10.2 CLI依赖
```
typer>=0.9.0
rich>=13.7.0          # 美化CLI输出
httpx>=0.25.0         # HTTP客户端
```

---

## 11. 总结

这是一个"反设计"的极简打卡系统，核心特点：
- **无激励机制**：没有任何额外奖励，纯粹的数字累积
- **简单直接**：每天打卡+10分，仅此而已
- **基础竞争**：只有一个排行榜，展示谁的积分更高
- **实时感知**：显示最近1分钟的打卡活动

技术实现上采用：
- **后端**：FastAPI + SQLite（轻量级、易部署）
- **前端**：CLI命令行工具（极简交互）
- **架构**：前后端分离，RESTful API

这个系统的"无意义"正是它的意义所在 - 去除所有花哨的功能，回归最本质的打卡体验。
