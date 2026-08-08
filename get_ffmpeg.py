#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""获取 ffmpeg.exe 到 ./ffmpeg/ 目录（用于本地打包或开发调试）。

优先复用已安装的 imageio-ffmpeg 自带的二进制，无需联网下载。
若尚未安装 imageio-ffmpeg，请先执行： pip install -r requirements.txt
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    target_dir = os.path.join(here, "ffmpeg")
    target = os.path.join(target_dir, "ffmpeg.exe")

    if os.path.isfile(target):
        print("ffmpeg.exe 已存在：%s" % target)
        return

    try:
        import imageio_ffmpeg
    except ImportError:
        print("未找到 imageio-ffmpeg，请先执行：pip install -r requirements.txt")
        sys.exit(1)

    src = imageio_ffmpeg.get_ffmpeg_exe()
    if not src or not os.path.isfile(src):
        print("未找到 ffmpeg 二进制，请手动下载 Windows 静态版并放到：%s" % target)
        sys.exit(1)

    os.makedirs(target_dir, exist_ok=True)
    shutil.copy(src, target)
    print("已将 ffmpeg.exe 复制到：%s" % target)


if __name__ == "__main__":
    main()
