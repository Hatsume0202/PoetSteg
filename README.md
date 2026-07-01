# PoetSteg · 代码诗歌隐写术

> 将秘密信息隐藏在可运行的代码诗歌中——代码即诗，诗即代码。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Deployed-success)](https://yourusername.github.io/PoetSteg)

## 📖 项目简介

PoetSteg 是一个创新的隐写术工具，它将秘密信息隐藏在"代码诗歌"中。所谓代码诗歌，是指代码的结构（函数、循环、变量）与注释一起构成一首现代诗，同时代码本身可以正常运行。

### 工作原理

PoetSteg 使用 6 种隐写通道来编码信息：

| 通道 | 技术 | 容量 |
|------|------|------|
| 尾随空格 | 代码行末尾的空格数量（0/1/2/3）编码 2 比特 | 2 bits/line |
| 变量命名 | camelCase vs snake_case 编码 1 比特 | 1 bit/variable |
| 操作符间距 | 操作符周围有无空格编码 1 比特 | 1 bit/operator |
| 空行数量 | 代码块之间单空行/双空行编码 1 比特 | 1 bit/block |
| 引号风格 | 单引号 vs 双引号编码 1 比特 | 1 bit/string |
| 注释缩进 | 注释的不同缩进级别编码 1 比特 | 1 bit/comment |

信息经过 Base64 编码、添加 CRC16 校验和、长度前缀后，通过轮询方式分配到各个通道。

## ✨ 特性

- 🎭 **6 种隐写通道**：多种编码方式组合，信息容量更大
- 📝 **10 首原创代码诗歌**：涵盖月光、大海、星空、记忆等主题
- 🔐 **CRC16 校验**：确保信息完整性
- 🌐 **纯前端 Web 界面**：无需服务器，部署在 GitHub Pages
- 🐍 **Python 库**：可作为模块导入使用
- 🌓 **暗色模式**：Web 界面支持亮色/暗色主题切换
- 📱 **响应式设计**：完美适配移动端

## 🚀 快速开始

### 在线使用

访问 GitHub Pages: `https://yourusername.github.io/PoetSteg`

### Python 库安装

```bash
pip install poetsteg
# 或
git clone https://github.com/yourusername/PoetSteg.git
cd PoetSteg
pip install -e .
```

### 基本用法

```python
from poetsteg import encode, decode, generate_poem, list_themes

# 查看可用主题
print(list_themes())
# ['moonlight', 'ocean', 'code', 'silence', 'time', 'starlight', 'memory', 'dream', 'city', 'freedom']

# 生成一首包含秘密信息的代码诗歌
poem = generate_poem("moonlight", "Hello, Secret World!")
print(poem)

# 从代码诗歌中提取隐藏信息
message = decode(poem)
print(message)  # "Hello, Secret World!"
```

### 输出示例

```python
# 月光洒在键盘上
# 像一场无声的雪
def moonlight():  # 覆盖了所有的沉默
    quiet = True  # 而我在等
    shadowDepth = 0
    echoCount = 0
    while quiet:  # 时间是圆形的
        echoCount = echoCount + 1
        if echoCount > 3:
            quiet = False  # 破碎在回车键上
    whisper = "sleep"
    secretWord = "dream"
    return shadowDepth

# 调用月光的人
# 并不知道自己是月光的一部分
result = moonlight()
finalAnswer = result
# 光标的闪烁中我们完成了一次
# 完整的呼吸
```

## 📚 API 文档

### `poetsteg.encode(message, poem_template, code_type='python')`
将消息编码到诗歌模板中。
- `message` (str): 要隐藏的秘密信息
- `poem_template` (dict): 诗歌模板对象
- `code_type` (str): 代码类型，'python' 或 'javascript'
- 返回 (str): 编码后的完整代码诗歌

### `poetsteg.decode(code)`
从代码诗歌中提取隐藏信息。
- `code` (str): 代码诗歌字符串
- 返回 (str): 提取的原始消息
- 抛出 ValueError: 如果 CRC 校验失败

### `poetsteg.generate_poem(theme, message, code_type='python')`
便捷函数：一步生成包含隐藏信息的代码诗歌。
- `theme` (str): 诗歌主题
- `message` (str): 秘密信息
- 返回 (str): 完整代码诗歌

### `poetsteg.list_themes()`
返回所有可用诗歌主题列表。

## 🎨 诗歌主题

| 主题 | 英文名 | 意境 |
|------|--------|------|
| 🌙 月光 | moonlight | 算法与月光、键盘上的沉默 |
| 🌊 大海 | ocean | 潮汐般的代码、深海的回声 |
| 💻 代码 | code | 代码中的诗、无限循环的春天 |
| 🤫 沉默 | silence | 等待输入、沉默作为回应 |
| ⏰ 时间 | time | 递归的时间、无终止条件的循环 |
| ⭐ 星空 | starlight | 变量如星辰、宇宙命名空间 |
| 🧠 记忆 | memory | 堆上的对象、无法回收的回忆 |
| 💭 梦境 | dream | 解释型梦境、栈上溢出的意识 |
| 🏙️ 城市 | city | 分布式城市、每个人是节点 |
| 🕊️ 自由 | freedom | 无类型变量、跳出作用域 |

## 🧪 测试

```bash
cd PoetSteg
python -m pytest tests/ -v
# 或
python -m unittest discover tests -v
```

## 📁 项目结构

```
PoetSteg/
├── poetsteg/           # Python 核心库
│   ├── __init__.py
│   ├── encoder.py      # 编码引擎
│   ├── decoder.py      # 解码引擎
│   ├── poem_generator.py # 诗歌生成器
│   └── utils.py        # 工具函数
├── web/                # Web 前端
│   ├── index.html
│   ├── style.css
│   └── app.js
├── tests/              # 测试
│   ├── test_encoder.py
│   ├── test_decoder.py
│   └── test_integration.py
├── .github/workflows/
│   └── deploy.yml      # GitHub Pages 自动部署
├── setup.py
├── requirements.txt
└── README.md
```

## 🛠️ 技术栈

- **Python**: 核心编码/解码引擎
- **JavaScript (Vanilla)**: Web 前端隐写算法实现
- **HTML/CSS**: Web 界面
- **GitHub Actions**: CI/CD 自动部署

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可

MIT License - 详见 [LICENSE](LICENSE) 文件

## ⚠️ 免责声明

本工具仅供教育和创意用途。隐写术不是加密——任何了解编码方案的人都可以提取隐藏信息。如果需要保护信息机密性，请使用真正的加密算法。
