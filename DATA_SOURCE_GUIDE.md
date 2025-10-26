# 数据源选择使用指南 📊

## 概述

本系统支持**分离执行**不同的数据源，您可以选择：
- 🏢 **只收集公司高层交易** (SEC Form 4)
- 🏛️ **只收集国会议员交易**
- 📊 **同时收集两者**

---

## 配置文件设置

在 `config.py` 中：

```python
# 预设要收集的数据来源
# 'both': 同时收集议员和公司高层交易
# 'congress': 只收集议员交易
# 'insider': 只收集公司高层交易
DEFAULT_DATA_SOURCE = 'both'

# 国会数据是否使用模拟资料
USE_MOCK_CONGRESS_DATA = True
```

---

## 手动执行 (`manual_collect.py`)

### 基本用法

```bash
# 收集两种数据（默认）
python manual_collect.py

# 只收集公司高层交易
python manual_collect.py --source insider

# 只收集国会议员交易
python manual_collect.py --source congress

# 明确指定收集两者
python manual_collect.py --source both
```

### 进阶用法

```bash
# 只收集公司高层，回溯3天的SEC数据
python manual_collect.py --source insider --sec-days 3

# 只收集国会议员，使用真实数据（需实作爬取逻辑）
python manual_collect.py --source congress --real-congress

# 收集指定日期的公司高层数据
python manual_collect.py --source insider --date 2025-10-20

# 批量收集最近7天的国会数据
python manual_collect.py --source congress --days 7
```

### 完整参数说明

| 参数 | 选项 | 说明 |
|------|------|------|
| `--source` | both / insider / congress | 数据来源选择 |
| `--date` | YYYY-MM-DD | 指定收集日期 |
| `--days` | 数字 | 往回推几天收集 |
| `--sec-days` | 数字 | SEC 数据回溯天数 |
| `--real-congress` | 标志 | 使用真实国会数据 |

---

## 自动排程 (`main.py`)

自动排程会使用 `config.py` 中的 `DEFAULT_DATA_SOURCE` 设置。

### 修改排程默认行为

编辑 `config.py`：

```python
# 示例 1: 只收集公司高层
DEFAULT_DATA_SOURCE = 'insider'

# 示例 2: 只收集国会议员
DEFAULT_DATA_SOURCE = 'congress'

# 示例 3: 同时收集（默认）
DEFAULT_DATA_SOURCE = 'both'
```

然后运行：

```bash
python main.py
```

---

## 输出文件说明

### 数据文件夹结构

```
data_archive/
└── 2025-10-25/
    ├── insider_trades_20251025.csv    # 公司高层交易
    └── congress_trades_20251025.csv   # 国会议员交易
```

### 数据源选择对文件的影响

#### 选择 `--source insider`（只收集公司高层）
- ✅ 创建 `insider_trades_YYYYMMDD.csv`
- ⊘ 跳过 `congress_trades_YYYYMMDD.csv`
- 日志显示："⊘ 跳过国会议员交易收集"

#### 选择 `--source congress`（只收集国会议员）
- ⊘ 跳过 `insider_trades_YYYYMMDD.csv`
- ✅ 创建 `congress_trades_YYYYMMDD.csv`
- 日志显示："⊘ 跳过公司高层交易收集"

#### 选择 `--source both`（收集两者）
- ✅ 创建 `insider_trades_YYYYMMDD.csv`
- ✅ 创建 `congress_trades_YYYYMMDD.csv`

---

## 使用场景示例

### 场景 1: 每日只关注公司高层交易

```bash
# 方式 A: 手动执行
python manual_collect.py --source insider

# 方式 B: 设置排程（修改 config.py）
DEFAULT_DATA_SOURCE = 'insider'
python main.py
```

### 场景 2: 每周收集一次国会数据

```bash
# 手动执行，收集过去7天
python manual_collect.py --source congress --days 7
```

### 场景 3: 分时段收集不同数据

```bash
# 早上收集公司高层数据
python manual_collect.py --source insider

# 下午收集国会议员数据
python manual_collect.py --source congress
```

### 场景 4: 测试单一数据源

```bash
# 先测试 SEC Form 4 解析是否正常
python manual_collect.py --source insider --sec-days 1

# 确认没问题后，再测试国会数据
python manual_collect.py --source congress
```

---

## 日志输出示例

### 只收集公司高层 (`--source insider`)

```
======================================================================
手動收集交易資料 - 目標日期: 2025-10-25
數據來源: insider
======================================================================

[SEC Form 4] 獲取公司高層交易資料 (回溯 1 天)...
✓ 獲取 15 筆內部人士交易

⊘ 跳過國會議員交易收集

[儲存] 儲存資料到 2025-10-25 資料夾...
✓ 儲存成功!
  資料夾: /path/to/data_archive/2025-10-25
  內部人士交易: 15 筆
  國會議員交易: 已跳過
```

### 只收集国会议员 (`--source congress`)

```
======================================================================
手動收集交易資料 - 目標日期: 2025-10-25
數據來源: congress
======================================================================

⊘ 跳過公司高層交易收集

[Congress] 獲取國會議員交易資料 (模擬模式: True)...
✓ 獲取 10 筆國會議員交易

[儲存] 儲存資料到 2025-10-25 資料夾...
✓ 儲存成功!
  資料夾: /path/to/data_archive/2025-10-25
  內部人士交易: 已跳過
  國會議員交易: 10 筆
```

---

## 常见问题

### Q1: 如何查看可用的参数选项？

```bash
python manual_collect.py --help
```

### Q2: 如何知道当前的默认数据源？

查看 `config.py` 中的 `DEFAULT_DATA_SOURCE` 值，或运行：

```bash
python -c "from config import DEFAULT_DATA_SOURCE; print(f'默认数据源: {DEFAULT_DATA_SOURCE}')"
```

### Q3: 跳过的数据源是否会创建空文件？

**不会**。如果跳过某个数据源，不会创建对应的 CSV 文件。

### Q4: 可以在同一天多次运行不同的数据源吗？

**可以**，但会覆盖同名文件。建议：
- 先收集全部数据 (`--source both`)
- 或确保每次运行指定不同的日期

### Q5: 如何批量补充历史数据？

```bash
# 补充过去30天的公司高层数据
python manual_collect.py --source insider --days 30

# 补充过去30天的国会数据
python manual_collect.py --source congress --days 30
```

---

## 性能优化建议

### 减少请求次数

```bash
# 只收集需要的数据源，减少不必要的请求
python manual_collect.py --source insider  # 节省国会数据请求
python manual_collect.py --source congress # 节省 SEC 请求
```

### 避免频繁请求 SEC

```bash
# SEC 有请求频率限制，建议：
# 1. 每次间隔至少2秒（已内建）
# 2. 每天只运行1-2次
# 3. 使用 --sec-days 一次性回溯多天
python manual_collect.py --source insider --sec-days 3
```

---

## 最佳实践

1. **生产环境建议**
   ```bash
   # 设置每日自动收集两种数据
   DEFAULT_DATA_SOURCE = 'both'
   USE_MOCK_CONGRESS_DATA = False  # 实作真实爬取后改为 False
   ```

2. **开发测试建议**
   ```bash
   # 分别测试各数据源
   python manual_collect.py --source insider
   python manual_collect.py --source congress
   ```

3. **数据补充建议**
   ```bash
   # 分批补充，避免过多请求
   python manual_collect.py --source insider --days 7
   # 等待几分钟后...
   python manual_collect.py --source congress --days 7
   ```

---

## 完整命令速查表

| 需求 | 命令 |
|------|------|
| 收集所有数据（默认） | `python manual_collect.py` |
| 只收集公司高层 | `python manual_collect.py --source insider` |
| 只收集国会议员 | `python manual_collect.py --source congress` |
| 公司高层（回溯3天） | `python manual_collect.py --source insider --sec-days 3` |
| 国会议员（真实数据） | `python manual_collect.py --source congress --real-congress` |
| 指定日期 | `python manual_collect.py --source both --date 2025-10-20` |
| 批量收集（7天） | `python manual_collect.py --source insider --days 7` |
| 查看帮助 | `python manual_collect.py --help` |

---

**祝使用愉快！** 📊✨

如有问题，请查看 `logs/tracker.log` 日志文件。

