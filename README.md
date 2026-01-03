# 地理编码和距离计算工具

这是一个Python工具，可以接收两个地名，获取它们的经纬度坐标，并计算两点之间的直线距离。

提供**命令行版本**和**图形界面版本**两种使用方式。

## 功能特点

- 支持使用高德地图API获取国内地名的经纬度
- 备选使用Nominatim API（OpenStreetMap）
- 使用Haversine公式计算两点间的直线距离（大圆距离）
- 友好的命令行交互界面
- 🎨 **图形界面版本**：使用 PyQt5 实现的现代化 GUI（推荐）

## 安装依赖

```bash
pip install -r requirements.txt
```

或者单独安装：

```bash
# 命令行版本
pip install requests

# GUI版本（包含命令行版本依赖）
pip install requests PyQt5
```

## 快速开始

### 🎨 图形界面版本（推荐）

**特点：**
- ✅ 现代化 GUI 界面，操作简单
- ✅ 实时显示计算进度
- ✅ 清晰的结果展示
- ✅ 自动读取配置文件中的 API key

**Windows:**
```bash
# 方式1: 双击启动脚本（最简单）
启动GUI.bat

# 方式2: 命令行启动
python geocode_gui.py
```

**Linux/Mac:**
```bash
chmod +x 启动GUI.sh
./启动GUI.sh

# 或直接运行
python3 geocode_gui.py
```

**使用步骤：**
1. 启动应用后，在两个输入框中分别输入地点名称
2. 点击"计算距离"按钮
3. 在结果区域查看坐标和距离信息
4. 在日志区域查看操作过程

**特点：**
- ✅ 可视化界面，操作简单
- ✅ 实时显示计算进度
- ✅ 清晰的结果展示
- ✅ 自动读取配置文件中的 API key

### 命令行版本

**方式1: 命令行参数（推荐）**
```bash
python geocode_distance.py 北京 上海
```

**方式2: 交互式输入**
```bash
python geocode_distance.py
```
然后按提示输入地名。

## API Key 配置

脚本支持多种方式配置 API key，按优先级：
1. 命令行参数 `--api-key`
2. 环境变量 `AMAP_API_KEY`
3. 配置文件 `config.ini`

### 配置文件方式（最简单）

已创建 `config.ini`，包含您的 API key，脚本会自动读取。

**配置文件格式：**
```ini
[amap]
api_key = YOUR_API_KEY_HERE
```

**注意：** 配置文件已添加到 `.gitignore`，不会被提交到 Git。

### 环境变量方式（最安全）

**Windows PowerShell:**
```powershell
# 临时设置
$env:AMAP_API_KEY="your_api_key_here"

# 永久设置
[System.Environment]::SetEnvironmentVariable('AMAP_API_KEY', 'your_api_key_here', 'User')
```

**Linux/Mac:**
```bash
export AMAP_API_KEY="your_api_key_here"
```

### 命令行参数方式

```bash
python geocode_distance.py 北京 上海 --api-key YOUR_API_KEY
```

### 获取高德地图API Key

1. 访问 [高德开放平台](https://console.amap.com/dev/key/app)
2. 注册/登录账号
3. 创建应用并获取API key
4. 将 API key 添加到 `config.ini` 或设置为环境变量

**注意：** 个人开发者有免费额度，通常足够日常使用。

## 使用示例

### 命令行版本示例

```bash
$ python geocode_distance.py 北京 上海

==================================================
地理编码和距离计算工具
==================================================
已从配置文件或环境变量加载 API key

正在获取坐标信息...
正在查询: 北京
  -> 坐标: 经度 116.397128, 纬度 39.903738
正在查询: 上海
  -> 坐标: 经度 121.487899, 纬度 31.239666

==================================================
计算结果
==================================================
地点1: 北京
  坐标: (116.397128, 39.903738)
地点2: 上海
  坐标: (121.487899, 31.239666)
直线距离: 1068.45 公里
==================================================
```

### GUI版本示例

启动GUI后：
1. 在"地点1"输入框输入：`北京天安门`
2. 在"地点2"输入框输入：`上海外滩`
3. 点击"计算距离"按钮
4. 查看结果区域显示的坐标和距离信息

## 项目结构

```
.
├── geocode_distance.py      # 命令行版本（核心功能模块）
├── geocode_gui.py           # GUI版本
├── config.ini               # API key配置文件（已添加到.gitignore）
├── config.ini.example       # 配置文件示例
├── requirements.txt         # Python依赖列表
├── .gitignore              # Git忽略配置
├── 启动GUI.bat             # Windows快速启动脚本
├── 启动GUI.sh              # Linux/Mac启动脚本
└── README.md               # 本文件
```

## 技术说明

- **地理编码API**: 主要使用高德地图API，备选Nominatim API
- **距离计算**: 使用Haversine公式计算地球表面两点间的大圆距离
- **单位**: 距离以公里为单位
- **GUI框架**: PyQt5

## 常见问题

### Q: GUI启动后看不到窗口？

**A:** 检查以下情况：
1. 查看任务栏是否有Python图标
2. 按 `Alt + Tab` 查看所有窗口
3. 检查是否有多个显示器，窗口可能在另一个屏幕
4. 在命令行中运行查看错误信息：`python geocode_gui.py`

### Q: 提示找不到模块？

**A:** 确保已安装依赖：
```bash
pip install -r requirements.txt
```

### Q: 在虚拟环境中运行提示缺少包？

**A:** 确保在虚拟环境中安装：
```bash
# 激活虚拟环境
.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate   # Linux/Mac

# 安装依赖
pip install -r requirements.txt
```

### Q: API调用失败？

**A:** 
1. 检查网络连接
2. 确认API key是否正确配置
3. 检查API key是否有效（访问高德开放平台控制台）

## 版本选择

| 使用场景 | 推荐版本 |
|---------|---------|
| 日常使用、新手用户 | GUI版本 |
| 脚本集成、批量处理 | 命令行版本 |
| 自动化任务 | 命令行版本 |

## 注意事项

1. 如果不使用API key，高德地图的公开接口可能有访问限制
2. Nominatim API在国内可能访问不稳定
3. 建议申请并使用自己的高德地图API key以获得最佳体验
4. GUI版本需要安装 PyQt5
5. 配置文件 `config.ini` 包含敏感信息，已添加到 `.gitignore`，不要提交到Git仓库

## 打包为可执行文件

### 快速打包（Windows）

**方式1: 使用快速打包脚本（推荐）**
```bash
快速打包.bat
```

**方式2: 使用 Python 打包脚本**
```bash
python build_exe.py
```

**方式3: 手动打包**
```bash
# 1. 安装 PyInstaller
pip install pyinstaller

# 2. 打包 GUI 版本
pyinstaller --name=地理编码距离计算工具 --onefile --windowed --add-data="config.ini.example;." geocode_gui.py
```

打包完成后，可执行文件位于 `dist/` 目录。

### 打包选项说明

- `--onefile`: 打包成单个 .exe 文件
- `--windowed`: GUI应用，不显示控制台
- `--add-data`: 包含额外文件（如配置文件）

### 使用打包后的文件

1. 将 `dist/` 目录中的 .exe 文件复制到目标位置
2. 如需使用配置文件，将 `config.ini` 放在 .exe 同目录下
3. 或使用环境变量 `AMAP_API_KEY` 设置 API key
4. 直接双击运行，无需安装 Python 环境

**注意：**
- 首次运行可能需要几秒钟启动
- Windows 可能显示安全警告，选择"仍要运行"即可
- 文件大小约 50-100MB（包含 Python 解释器和所有依赖）

## 许可证

本项目仅供学习和个人使用。
