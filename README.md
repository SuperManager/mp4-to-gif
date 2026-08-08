# MP4 转 GIF（Windows 轻量转换器）

一个零依赖、双击即用的 Windows 小工具：把 MP4（及常见视频格式）转换成高质量的 GIF。

- 🎯 **开箱即用**：打包后的 `MP4转GIF.exe` 已内置 ffmpeg，目标电脑**无需安装任何软件**。
- 🎨 **高质量**：默认采用 FFmpeg `palettegen` + `paletteuse` 调色板方案（lanczos 缩放 + bayer 抖动），色彩更准、文件不盲目膨胀。
- 🖱️ **图形界面 + 命令行**：既有点界面，也支持 `--cli` 无界面批量调用。
- 🪶 **轻量**：单个 exe 文件，ffmpeg 二进制一并打包在内。

## 功能

- 支持输入：MP4 / MOV / AVI / MKV / WEBM / FLV
- 可调参数：帧率 FPS、输出宽度（0 = 保持原尺寸）、起始时间、截取时长
- 高质量 / 普通直转两种模式
- 进度条 + 运行日志 + 一键打开输出目录

## 快速开始（直接用现成 exe）

如果你已经拿到了 `MP4转GIF.exe`：

1. 双击打开，点击「浏览…」选择视频文件（输出路径会自动填好）。
2. 按需调整帧率、宽度、起止时间，建议保持勾选「高质量调色板」。
3. 点击「开始转换」，完成后可「打开输出文件夹」。

> 没有现成 exe？按下面的「自行打包」步骤生成一个。

## 自行打包（从源码生成 exe）

需要 Windows + Python 3.10+（官方安装包自带 tkinter）。

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 获取 ffmpeg 二进制到 ./ffmpeg/ffmpeg.exe（复用 imageio-ffmpeg 自带，无需联网）
python get_ffmpeg.py

# 3. 打包为独立窗口程序（单文件，ffmpeg 内置）
pyinstaller --onefile --windowed --name "MP4转GIF" --add-binary "ffmpeg/ffmpeg.exe;." main.py
```

生成的 `dist/MP4转GIF.exe` 即为最终产物，可复制到任意 Windows 直接使用。

> 提示：本仓库**不**把 80MB 的 `ffmpeg.exe` 和打包产物纳入版本库（见 `.gitignore`）。
> 想分发 exe，建议把它作为 GitHub Release 附件上传，而不是提交进 git。

## 命令行用法

适合脚本 / 批量处理：

```bash
MP4转GIF.exe --cli -i 输入.mp4 -o 输出.gif -f 15 -w 480
```

| 参数 | 含义 | 默认值 |
| --- | --- | --- |
| `-i/--input` | 输入视频（必填） | — |
| `-o/--output` | 输出 GIF（必填） | — |
| `-f/--fps` | 帧率 | 15 |
| `-w/--width` | 宽度 px（0=原尺寸） | 480 |
| `--start` | 起始秒 | 0.0 |
| `--dur` | 时长秒（0=全部） | 0.0 |
| `--no-hq` | 关闭高质量调色板 | 关 |

示例（截取第 2~5 秒、普通模式）：

```bash
MP4转GIF.exe --cli -i demo.mp4 -o clip.gif -f 12 -w 360 --start 2 --dur 3 --no-hq
```

## 项目结构

```
MP4转GIF/
├── main.py            # GUI 界面 + 命令行入口
├── core.py            # 核心转换逻辑（不依赖 tkinter，便于测试复用）
├── get_ffmpeg.py      # 获取 ffmpeg.exe 到本地（打包用）
├── requirements.txt   # 依赖
├── .gitignore
├── LICENSE            # MIT
└── README.md
```

## 实现说明

转换核心在 `core.py`：

- `get_ffmpeg()` 按优先级定位 ffmpeg：exe 同目录 → PyInstaller 临时目录 → imageio-ffmpeg → 系统 PATH。
- 高质量模式用单条滤镜链完成 `fps → scale(lanczos) → split → palettegen → paletteuse`，
  避免生成中间调色板文件，兼顾画质与体积。
- 普通模式直接 `fps → scale` 直转，速度更快但可能出现色彩断层。

## 许可证

[MIT](./LICENSE)
