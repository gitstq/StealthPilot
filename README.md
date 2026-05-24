<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Version-1.0.0-orange.svg" alt="Version 1.0.0">
  <img src="https://img.shields.io/badge/Playwright-Supported-purple.svg" alt="Playwright">
</p>

<h1 align="center">🦞 StealthPilot</h1>

<p align="center">
  <strong>Lightweight Anti-Detection Browser Automation Engine</strong><br>
  轻量级反检测浏览器自动化引擎
</p>

<p align="center">
  <a href="#-项目介绍">简体中文</a> •
  <a href="#-簡體中文-繁體中文">繁體中文</a> •
  <a href="#-project-introduction">English</a>
</p>

---

<a id="-项目介绍"></a>

## 🎉 项目介绍

**StealthPilot** 是一款纯 Python 实现的轻量级反检测浏览器自动化引擎，基于 Playwright 构建。它通过 **指纹轮换**、**行为模拟** 和 **多层检测规避** 三大核心能力，帮助开发者在自动化测试、数据采集等场景中有效绕过常见的机器人检测机制。

### 🔥 解决的核心痛点

- **浏览器指纹暴露**：传统自动化工具（Selenium、Puppeteer）容易被 Canvas、WebGL、Audio 等指纹技术识别
- **行为模式异常**：机器人操作缺乏鼠标轨迹、打字节奏、滚动模式等人类行为特征
- **WebDriver 标记泄露**：`navigator.webdriver` 等标记直接暴露自动化身份
- **环境一致性差**：User-Agent、时区、屏幕分辨率、GPU 信息等属性缺乏关联性

### ✨ 自研差异化亮点

| 特性 | StealthPilot | 传统方案 |
|------|-------------|---------|
| 指纹生成 | 🧬 内置关联性指纹引擎，GPU/字体/UA 自动匹配 | ❌ 需手动配置或使用第三方 |
| 行为模拟 | 🎭 贝塞尔曲线鼠标轨迹 + 变速打字 + 自然滚动 | ❌ 无或仅简单随机延迟 |
| 部署难度 | 📦 纯 Python，pip 安装即用 | 🔧 需编译 C++ 或配置复杂环境 |
| 检测验证 | 🔍 内置 9 项检测测试 + 评分报告 | ❌ 需手动访问检测网站 |

---

<a id="-核心特性"></a>

## ✨ 核心特性

### 🧬 智能指纹引擎
- **关联性指纹生成**：GPU 型号自动匹配操作系统，字体列表匹配平台，硬件配置符合真实设备
- **多浏览器支持**：Chromium、Firefox、WebKit 三大引擎全覆盖
- **多平台模拟**：Windows、macOS、Linux 三大操作系统指纹库
- **指纹轮换**：每次启动自动生成全新指纹，支持种子复现

### 🎭 人类行为模拟
- **贝塞尔曲线鼠标轨迹**：自然弯曲的鼠标移动路径，带微抖动和压力变化
- **变速打字模拟**：基于 WPM 的打字速度，大写/数字/特殊字符有不同延迟
- **自然滚动模式**：变速滚动 + 偶尔回滚 + 随机停顿（模拟阅读）
- **点击行为模拟**：点击前鼠标移动 + 随机延迟 + 偶发双击

### 🛡️ 多层检测规避
- **Canvas 指纹保护**：对 Canvas 数据注入微噪声，每次会话指纹唯一
- **WebGL 指纹保护**：伪装 GPU 厂商和渲染器信息
- **Audio 指纹保护**：修改 AudioContext 输出特征
- **字体枚举保护**：限制字体探测数量
- **WebRTC IP 泄露防护**：阻止 WebRTC 泄露真实 IP
- **WebDriver 标记移除**：清除 `navigator.webdriver` 和 Chrome 自动化标记
- **Navigator 属性覆写**：统一覆写所有可被探测的浏览器属性
- **时区一致性保障**：时区名称与偏移量保持一致

### 🔍 内置检测测试
- 9 项自动化检测测试覆盖所有常见检测向量
- 0-1 评分系统量化"机器人概率"
- 详细的改进建议报告

---

<a id="-快速开始"></a>

## 🚀 快速开始

### 📋 环境要求

- **Python** >= 3.9
- **操作系统**：Windows / macOS / Linux
- **浏览器**：通过 Playwright 自动管理

### 📦 安装

```bash
# 安装 StealthPilot
pip install stealthpilot

# 安装 Playwright 浏览器（首次使用需要）
playwright install chromium
```

> 💡 如仅需使用指纹生成功能（无需浏览器），可跳过 `playwright install` 步骤。

### 🏃 快速运行

```bash
# 查看版本
stealthpilot version

# 生成浏览器指纹
stealthpilot fingerprint --count 3

# 启动隐身浏览器访问网页
stealthpilot launch https://example.com

# 运行反检测测试
stealthpilot test --url https://bot.sannysoft.com/

# 快速检测检查
stealthpilot check https://arh.antoinevastel.com/bots/areyouheadless
```

### 💻 Python SDK 使用

```python
import asyncio
from stealthpilot import StealthBrowser, StealthConfig
from stealthpilot.fingerprint.models import BrowserType

async def main():
    # 创建配置
    config = StealthConfig(
        browser_type=BrowserType.CHROMIUM,
        headless=True,
        enable_fingerprint_rotation=True,
        enable_behavior_simulation=True,
    )

    # 启动隐身浏览器
    async with StealthBrowser(config) as browser:
        # 打开新页面
        page = await browser.new_page("https://example.com")

        # 获取页面信息
        title = await page.title()
        print(f"页面标题: {title}")

        # 模拟人类操作
        await page.click("button#submit")
        await page.type_text("input#search", "hello world")
        await page.scroll("down", 500)

        # 截图
        await page.screenshot(path="output.png")

asyncio.run(main())
```

---

<a id="-详细使用指南"></a>

## 📖 详细使用指南

### 🔧 高级配置

```python
from stealthpilot.fingerprint.models import StealthConfig, BrowserType

config = StealthConfig(
    # 浏览器设置
    browser_type=BrowserType.FIREFOX,    # 使用 Firefox
    headless=False,                       # 有头模式（可见浏览器）
    proxy="http://user:pass@proxy:8080",  # 代理服务器

    # 指纹设置
    enable_fingerprint_rotation=True,     # 每次启动自动轮换指纹

    # 行为模拟
    enable_behavior_simulation=True,      # 启用人类行为模拟
    human_delay_min=0.1,                  # 最小延迟（秒）
    human_delay_max=0.5,                  # 最大延迟（秒）
    typing_speed_wpm=60,                  # 打字速度（每分钟词数）
    mouse_movement_speed=5,               # 鼠标移动速度

    # 保护开关
    enable_canvas_protection=True,        # Canvas 指纹保护
    enable_webgl_protection=True,         # WebGL 指纹保护
    enable_audio_protection=True,         # Audio 指纹保护
    enable_font_protection=True,          # 字体枚举保护
    enable_webrtc_protection=True,        # WebRTC IP 泄露防护

    # 自定义请求头
    extra_headers={
        "Accept-Language": "zh-CN,zh;q=0.9",
    },
)
```

### 🧬 指纹生成器

```python
from stealthpilot.fingerprint import FingerprintGenerator, BrowserType

# 创建生成器（可指定种子确保可复现）
generator = FingerprintGenerator(seed=42)

# 生成单个指纹
fp = generator.generate(BrowserType.CHROMIUM)
print(f"指纹ID: {fp.get_fingerprint_id()}")
print(f"User-Agent: {fp.user_agent}")
print(f"平台: {fp.platform}")
print(f"GPU: {fp.webgl_renderer}")

# 批量生成唯一指纹
fingerprints = generator.generate_batch(10, BrowserType.CHROMIUM)
```

### 🎭 行为模拟器

```python
from stealthpilot.behavior import BehaviorSimulator

simulator = BehaviorSimulator(typing_speed_wpm=60)

# 生成鼠标移动路径（贝塞尔曲线）
path = simulator.generate_mouse_path((0, 0), (500, 300))
for point in path:
    print(f"  x={point.x:.1f}, y={point.y:.1f}, t={point.timestamp:.3f}")

# 生成打字延迟
for char in "Hello World":
    delay = simulator.generate_typing_delay(char)
    print(f"  '{char}' -> {delay:.3f}s")

# 生成滚动序列
scroll_seq = simulator.generate_scroll_sequence(1000, "down")
```

### 🔍 检测测试

```python
import asyncio
from stealthpilot import StealthBrowser, StealthConfig
from stealthpilot.detectors import DetectionTester

async def test_stealth():
    config = StealthConfig(headless=True)
    tester = DetectionTester()

    async with StealthBrowser(config) as browser:
        page = await browser.new_page("https://example.com")
        results = await tester.run_all_tests(page)
        report = tester.generate_report(results)
        print(report)

asyncio.run(test_stealth())
```

---

<a id="-设计思路与迭代规划"></a>

## 💡 设计思路与迭代规划

### 🎯 设计理念

1. **零编译依赖**：纯 Python 实现，无需编译 C++ 或修改浏览器源码，pip 安装即用
2. **关联性优先**：指纹属性之间保持真实关联（GPU↔OS↔字体↔UA），而非随机组合
3. **分层架构**：指纹层 → 注入层 → 行为层 → 检测层，各层独立可配置
4. **可复现性**：支持种子控制，同一种子始终生成相同指纹

### 🗺️ 技术选型原因

| 技术 | 选型原因 |
|------|---------|
| **Python** | 生态丰富、开发效率高、社区活跃 |
| **Playwright** | 跨浏览器支持、API 现代、自动管理浏览器 |
| **Typer** | CLI 开发体验好、自动生成帮助文档 |
| **Pydantic** | 数据模型验证、类型安全 |

### 📅 后续迭代计划

- [ ] **v1.1**：添加 Cookie 隐身管理（自动清理/隔离）
- [ ] **v1.2**：支持自定义指纹配置文件导入/导出
- [ ] **v1.3**：添加页面交互录制与回放功能
- [ ] **v2.0**：支持分布式指纹池管理
- [ ] **v2.1**：集成更多检测网站自动化测试

---

<a id="-打包与部署指南"></a>

## 📦 打包与部署指南

### 🐍 从源码安装

```bash
git clone https://github.com/gitstq/StealthPilot.git
cd StealthPilot
pip install -e ".[dev]"
playwright install chromium
```

### 🧪 运行测试

```bash
# 运行全部测试
pytest tests/ -v

# 运行测试并生成覆盖率报告
pytest tests/ -v --cov=stealthpilot --cov-report=html
```

### 🐳 Docker 部署（规划中）

```dockerfile
FROM python:3.11-slim
RUN pip install stealthpilot && playwright install chromium --with-deps
WORKDIR /app
ENTRYPOINT ["stealthpilot"]
```

---

<a id="-贡献指南"></a>

## 🤝 贡献指南

我们欢迎所有形式的贡献！请遵循以下流程：

1. **Fork** 本仓库
2. 创建功能分支：`git checkout -b feat/your-feature`
3. 提交更改：`git commit -m "feat: 添加你的功能描述"`
4. 推送分支：`git push origin feat/your-feature`
5. 提交 **Pull Request**

### 📝 提交规范

使用 [Angular 提交规范](https://github.com/angular/angular/blob/master/CONTRIBUTING.md#commit)：

- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具变更

### 🐛 问题反馈

如发现 Bug 或有功能建议，请提交 [Issue](https://github.com/gitstq/StealthPilot/issues)，并附上：
- 问题描述
- 复现步骤
- 期望行为
- 实际行为
- 运行环境信息

---

<a id="-开源协议说明"></a>

## 📄 开源协议说明

本项目基于 **MIT License** 开源。

```
MIT License

Copyright (c) 2026 StealthPilot Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

<p align="center">
  Made with 🦞 by StealthPilot Team<br>
  <sub>⚠️ 本工具仅供合法用途，请遵守目标网站的使用条款和当地法律法规。</sub>
</p>

---

<a id="-簡體中文-繁體中文"></a>

## 🎉 專案介紹

**StealthPilot** 是一款純 Python 實作的輕量級反偵測瀏覽器自動化引擎，基於 Playwright 建構。透過 **指紋輪換**、**行為模擬** 和 **多層偵測規避** 三大核心能力，協助開發者在自動化測試、資料採集等場景中有效繞過常見的機器人偵測機制。

### 🔥 解決的核心痛點

- **瀏覽器指紋暴露**：傳統自動化工具容易被 Canvas、WebGL、Audio 等指紋技術識別
- **行為模式異常**：機器人操作缺乏滑鼠軌跡、打字節奏、滾動模式等人類行為特徵
- **WebDriver 標記洩露**：`navigator.webdriver` 等標記直接暴露自動化身份
- **環境一致性差**：User-Agent、時區、螢幕解析度、GPU 資訊等屬性缺乏關聯性

### ✨ 自研差異化亮點

| 特性 | StealthPilot | 傳統方案 |
|------|-------------|---------|
| 指紋生成 | 🧬 內建關聯性指紋引擎，GPU/字型/UA 自動匹配 | ❌ 需手動配置或使用第三方 |
| 行為模擬 | 🎭 貝茲曲線滑鼠軌跡 + 變速打字 + 自然滾動 | ❌ 無或僅簡單隨機延遲 |
| 部署難度 | 📦 純 Python，pip 安裝即用 | 🔧 需編譯 C++ 或配置複雜環境 |
| 偵測驗證 | 🔍 內建 9 項偵測測試 + 評分報告 | ❌ 需手動訪問偵測網站 |

---

<a id="-核心特性-繁體中文"></a>

## ✨ 核心特性

### 🧬 智慧指紋引擎
- **關聯性指紋生成**：GPU 型號自動匹配作業系統，字型列表匹配平台，硬體配置符合真實設備
- **多瀏覽器支援**：Chromium、Firefox、WebKit 三大引擎全覆蓋
- **多平台模擬**：Windows、macOS、Linux 三大作業系統指紋庫
- **指紋輪換**：每次啟動自動生成全新指紋，支援種子復現

### 🎭 人類行為模擬
- **貝茲曲線滑鼠軌跡**：自然彎曲的滑鼠移動路徑，帶微抖動和壓力變化
- **變速打字模擬**：基於 WPM 的打字速度，大寫/數字/特殊字元有不同延遲
- **自然滾動模式**：變速滾動 + 偶爾回滾 + 隨機停頓（模擬閱讀）
- **點擊行為模擬**：點擊前滑鼠移動 + 隨機延遲 + 偶發雙擊

### 🛡️ 多層偵測規避
- **Canvas 指紋保護**：對 Canvas 資料注入微噪聲，每次會話指紋唯一
- **WebGL 指紋保護**：偽裝 GPU 廠商和渲染器資訊
- **Audio 指紋保護**：修改 AudioContext 輸出特徵
- **字型列舉保護**：限制字型探測數量
- **WebRTC IP 洩露防護**：阻止 WebRTC 洩露真實 IP
- **WebDriver 標記移除**：清除 `navigator.webdriver` 和 Chrome 自動化標記
- **Navigator 屬性覆寫**：統一覆寫所有可被探測的瀏覽器屬性
- **時區一致性保障**：時區名稱與偏移量保持一致

---

<a id="-快速開始-繁體中文"></a>

## 🚀 快速開始

### 📋 環境需求

- **Python** >= 3.9
- **作業系統**：Windows / macOS / Linux
- **瀏覽器**：透過 Playwright 自動管理

### 📦 安裝

```bash
# 安裝 StealthPilot
pip install stealthpilot

# 安裝 Playwright 瀏覽器（首次使用需要）
playwright install chromium
```

### 🏃 快速執行

```bash
# 查看版本
stealthpilot version

# 生成瀏覽器指紋
stealthpilot fingerprint --count 3

# 啟動隱身瀏覽器訪問網頁
stealthpilot launch https://example.com

# 執行反偵測測試
stealthpilot test --url https://bot.sannysoft.com/
```

### 💻 Python SDK 使用

```python
import asyncio
from stealthpilot import StealthBrowser, StealthConfig
from stealthpilot.fingerprint.models import BrowserType

async def main():
    config = StealthConfig(
        browser_type=BrowserType.CHROMIUM,
        headless=True,
        enable_fingerprint_rotation=True,
    )

    async with StealthBrowser(config) as browser:
        page = await browser.new_page("https://example.com")
        title = await page.title()
        print(f"頁面標題: {title}")
        await page.screenshot(path="output.png")

asyncio.run(main())
```

---

<a id="-設計思路與迭代規劃-繁體中文"></a>

## 💡 設計思路與迭代規劃

### 🎯 設計理念

1. **零編譯依賴**：純 Python 實作，無需編譯 C++ 或修改瀏覽器原始碼
2. **關聯性優先**：指紋屬性之間保持真實關聯（GPU↔OS↔字型↔UA）
3. **分層架構**：指紋層 → 注入層 → 行為層 → 偵測層，各層獨立可配置
4. **可復現性**：支援種子控制，同一種子始終生成相同指紋

### 📅 後續迭代計畫

- [ ] **v1.1**：新增 Cookie 隱身管理
- [ ] **v1.2**：支援自訂指紋配置檔案匯入/匯出
- [ ] **v1.3**：新增頁面互動錄製與回放功能
- [ ] **v2.0**：支援分散式指紋池管理

---

<a id="-貢獻指南-繁體中文"></a>

## 🤝 貢獻指南

1. **Fork** 本倉庫
2. 建立功能分支：`git checkout -b feat/your-feature`
3. 提交變更：`git commit -m "feat: 新增你的功能描述"`
4. 推送分支：`git push origin feat/your-feature`
5. 提交 **Pull Request**

---

<a id="-開源協議說明-繁體中文"></a>

## 📄 開源協議說明

本專案基於 **MIT License** 開源。

<p align="center">
  Made with 🦞 by StealthPilot Team<br>
  <sub>⚠️ 本工具僅供合法用途，請遵守目標網站的使用條款和當地法律法規。</sub>
</p>

---

<a id="-project-introduction"></a>

## 🎉 Project Introduction

**StealthPilot** is a pure-Python lightweight anti-detection browser automation engine built on Playwright. It helps developers effectively bypass common bot detection mechanisms in scenarios like automated testing and web scraping through three core capabilities: **fingerprint rotation**, **behavior simulation**, and **multi-layer detection evasion**.

### 🔥 Core Problems Solved

- **Browser Fingerprint Exposure**: Traditional automation tools are easily identified by Canvas, WebGL, Audio fingerprinting
- **Abnormal Behavior Patterns**: Bots lack human-like mouse trajectories, typing rhythm, and scrolling patterns
- **WebDriver Flag Leakage**: `navigator.webdriver` and similar flags directly expose automation identity
- **Poor Environment Consistency**: User-Agent, timezone, screen resolution, GPU info lack correlation

### ✨ Differentiation Highlights

| Feature | StealthPilot | Traditional Solutions |
|---------|-------------|----------------------|
| Fingerprint Gen | 🧬 Built-in correlated fingerprint engine, auto-matching GPU/fonts/UA | ❌ Manual config or third-party |
| Behavior Sim | 🎭 Bézier curve mouse paths + variable typing + natural scrolling | ❌ None or simple random delay |
| Deployment | 📦 Pure Python, pip install and go | 🔧 C++ compilation or complex setup |
| Detection Test | 🔍 Built-in 9 detection tests + scoring report | ❌ Manual testing on detection sites |

---

<a id="-core-features"></a>

## ✨ Core Features

### 🧬 Intelligent Fingerprint Engine
- **Correlated Fingerprint Generation**: GPU matches OS, fonts match platform, hardware matches real devices
- **Multi-Browser Support**: Chromium, Firefox, WebKit
- **Multi-Platform Simulation**: Windows, macOS, Linux fingerprint databases
- **Fingerprint Rotation**: Auto-generate unique fingerprint per session, seed-based reproducibility

### 🎭 Human Behavior Simulation
- **Bézier Curve Mouse Trajectories**: Natural curved paths with micro-jitter and pressure variation
- **Variable Speed Typing**: WPM-based typing with different delays for uppercase/numbers/special chars
- **Natural Scrolling**: Variable speed + occasional back-scroll + random pauses (reading simulation)
- **Click Behavior**: Pre-click mouse movement + random delay + accidental double-clicks

### 🛡️ Multi-Layer Detection Evasion
- **Canvas Fingerprint Protection**: Injects subtle noise into Canvas data
- **WebGL Fingerprint Protection**: Masks GPU vendor and renderer info
- **Audio Fingerprint Protection**: Modifies AudioContext output characteristics
- **Font Enumeration Protection**: Limits font detection count
- **WebRTC IP Leak Protection**: Blocks WebRTC from revealing real IP
- **WebDriver Flag Removal**: Clears `navigator.webdriver` and Chrome automation flags
- **Navigator Property Override**: Overrides all detectable browser properties
- **Timezone Consistency**: Keeps timezone name and offset consistent

### 🔍 Built-in Detection Testing
- 9 automated detection tests covering all common vectors
- 0-1 scoring system quantifying "bot probability"
- Detailed improvement recommendation report

---

<a id="-quick-start"></a>

## 🚀 Quick Start

### 📋 Requirements

- **Python** >= 3.9
- **OS**: Windows / macOS / Linux
- **Browser**: Automatically managed by Playwright

### 📦 Installation

```bash
# Install StealthPilot
pip install stealthpilot

# Install Playwright browsers (first time only)
playwright install chromium
```

> 💡 If you only need fingerprint generation (no browser), skip the `playwright install` step.

### 🏃 Quick Run

```bash
# Check version
stealthpilot version

# Generate browser fingerprints
stealthpilot fingerprint --count 3

# Launch stealth browser
stealthpilot launch https://example.com

# Run detection tests
stealthpilot test --url https://bot.sannysoft.com/

# Quick detection check
stealthpilot check https://arh.antoinevastel.com/bots/areyouheadless
```

### 💻 Python SDK

```python
import asyncio
from stealthpilot import StealthBrowser, StealthConfig
from stealthpilot.fingerprint.models import BrowserType

async def main():
    config = StealthConfig(
        browser_type=BrowserType.CHROMIUM,
        headless=True,
        enable_fingerprint_rotation=True,
        enable_behavior_simulation=True,
    )

    async with StealthBrowser(config) as browser:
        page = await browser.new_page("https://example.com")

        title = await page.title()
        print(f"Page title: {title}")

        # Simulate human interactions
        await page.click("button#submit")
        await page.type_text("input#search", "hello world")
        await page.scroll("down", 500)

        # Take screenshot
        await page.screenshot(path="output.png")

asyncio.run(main())
```

---

<a id="-advanced-usage"></a>

## 📖 Advanced Usage

### 🔧 Configuration

```python
from stealthpilot.fingerprint.models import StealthConfig, BrowserType

config = StealthConfig(
    browser_type=BrowserType.FIREFOX,
    headless=False,
    proxy="http://user:pass@proxy:8080",
    enable_fingerprint_rotation=True,
    enable_behavior_simulation=True,
    human_delay_min=0.1,
    human_delay_max=0.5,
    typing_speed_wpm=60,
    mouse_movement_speed=5,
    enable_canvas_protection=True,
    enable_webgl_protection=True,
    enable_audio_protection=True,
    enable_font_protection=True,
    enable_webrtc_protection=True,
    extra_headers={
        "Accept-Language": "en-US,en;q=0.9",
    },
)
```

### 🧬 Fingerprint Generator

```python
from stealthpilot.fingerprint import FingerprintGenerator, BrowserType

generator = FingerprintGenerator(seed=42)

# Generate single fingerprint
fp = generator.generate(BrowserType.CHROMIUM)
print(f"Fingerprint ID: {fp.get_fingerprint_id()}")
print(f"User-Agent: {fp.user_agent}")
print(f"Platform: {fp.platform}")
print(f"GPU: {fp.webgl_renderer}")

# Batch generate unique fingerprints
fingerprints = generator.generate_batch(10, BrowserType.CHROMIUM)
```

### 🎭 Behavior Simulator

```python
from stealthpilot.behavior import BehaviorSimulator

simulator = BehaviorSimulator(typing_speed_wpm=60)

# Generate mouse movement path (Bézier curves)
path = simulator.generate_mouse_path((0, 0), (500, 300))
for point in path:
    print(f"  x={point.x:.1f}, y={point.y:.1f}, t={point.timestamp:.3f}")

# Generate typing delays
for char in "Hello World":
    delay = simulator.generate_typing_delay(char)
    print(f"  '{char}' -> {delay:.3f}s")
```

### 🔍 Detection Testing

```python
import asyncio
from stealthpilot import StealthBrowser, StealthConfig
from stealthpilot.detectors import DetectionTester

async def test_stealth():
    config = StealthConfig(headless=True)
    tester = DetectionTester()

    async with StealthBrowser(config) as browser:
        page = await browser.new_page("https://example.com")
        results = await tester.run_all_tests(page)
        report = tester.generate_report(results)
        print(report)

asyncio.run(test_stealth())
```

---

<a id="-design-philosophy"></a>

## 💡 Design Philosophy & Roadmap

### 🎯 Design Principles

1. **Zero Compilation Dependency**: Pure Python, no C++ compilation or browser source modification needed
2. **Correlation First**: Fingerprint properties maintain real-world correlations (GPU↔OS↔Fonts↔UA)
3. **Layered Architecture**: Fingerprint → Injection → Behavior → Detection, each layer independently configurable
4. **Reproducibility**: Seed-based control for deterministic fingerprint generation

### 🗺️ Technology Choices

| Technology | Reason |
|-----------|--------|
| **Python** | Rich ecosystem, high development efficiency, active community |
| **Playwright** | Cross-browser support, modern API, automatic browser management |
| **Typer** | Excellent CLI development experience, auto-generated help docs |
| **Pydantic** | Data model validation, type safety |

### 📅 Roadmap

- [ ] **v1.1**: Cookie stealth management (auto-cleanup/isolation)
- [ ] **v1.2**: Custom fingerprint profile import/export
- [ ] **v1.3**: Page interaction recording and playback
- [ ] **v2.0**: Distributed fingerprint pool management
- [ ] **v2.1**: Integration with more detection test sites

---

<a id="-packaging-and-deployment"></a>

## 📦 Packaging & Deployment

### 🐍 Install from Source

```bash
git clone https://github.com/gitstq/StealthPilot.git
cd StealthPilot
pip install -e ".[dev]"
playwright install chromium
```

### 🧪 Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ -v --cov=stealthpilot --cov-report=html
```

---

<a id="-contributing"></a>

## 🤝 Contributing

Contributions of all forms are welcome! Please follow this workflow:

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Commit your changes: `git commit -m "feat: add your feature description"`
4. Push the branch: `git push origin feat/your-feature`
5. Submit a **Pull Request**

### 📝 Commit Convention

Follow [Angular Commit Convention](https://github.com/angular/angular/blob/master/CONTRIBUTING.md#commit):

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test related
- `chore:` Build/tooling changes

### 🐛 Bug Reports

Please submit an [Issue](https://github.com/gitstq/StealthPilot/issues) with:
- Problem description
- Steps to reproduce
- Expected behavior
- Actual behavior
- Environment info

---

<a id="-license"></a>

## 📄 License

This project is licensed under the **MIT License**.

```
MIT License

Copyright (c) 2026 StealthPilot Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

<p align="center">
  Made with 🦞 by StealthPilot Team<br>
  <sub>⚠️ This tool is for legal purposes only. Please comply with target website terms of service and local regulations.</sub>
</p>
