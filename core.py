#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
MP4 -> GIF 核心转换逻辑（不依赖 tkinter，便于测试与复用）
依赖：内置 ffmpeg 二进制（由 get_ffmpeg 定位）
转换质量：FFmpeg palettegen + paletteuse 高质控色板方案
"""
import os
import sys
import subprocess

# ----------------------------------------------------------------------------
# ffmpeg 二进制定位
# 优先级：1) exe 同目录的 ffmpeg.exe  2) PyInstaller 临时目录  3) imageio-ffmpeg  4) 系统 PATH
# ----------------------------------------------------------------------------
def get_ffmpeg():
    # 1) 与脚本/可执行文件同目录
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    local = os.path.join(base, "ffmpeg.exe")
    if os.path.isfile(local):
        return local
    # 2) PyInstaller 解压目录
    meipass = getattr(sys, "_MEIPASS", "")
    if meipass:
        p = os.path.join(meipass, "ffmpeg.exe")
        if os.path.isfile(p):
            return p
    # 3) imageio-ffmpeg 自带
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and os.path.isfile(exe):
            return exe
    except Exception:
        pass
    # 4) 系统 PATH
    return "ffmpeg"


# ----------------------------------------------------------------------------
# 核心转换函数
# ----------------------------------------------------------------------------
def build_command(ffmpeg, infile, outfile, fps, width, start, duration, high_quality):
    """构造 ffmpeg 命令。high_quality 使用 palettegen+paletteuse 调色板方案。"""
    # 缩放滤镜：width 为 0 表示保持原始宽度；flags=lanczos 是 scale 的选项
    if width and width > 0:
        scale = "scale=%d:-2:flags=lanczos" % width
    else:
        scale = "scale=-2:-2:flags=lanczos"

    # 输入定位：-ss 放在 -i 前做快速定位；-t 放在 -i 后限制时长
    cmd = [ffmpeg]
    if start and start > 0:
        cmd += ["-ss", "%.3f" % start]
    cmd += ["-i", infile]
    if duration and duration > 0:
        cmd += ["-t", "%.3f" % duration]

    if high_quality:
        # 单命令：split -> palettegen -> paletteuse，高质量且无需临时文件
        vf = (
            "fps=%d,%s,"
            "split[s0][s1];"
            "[s0]palettegen=stats_mode=diff[p];"
            "[s1][p]paletteuse=dither=bayer"
        ) % (fps, scale)
        cmd += ["-vf", vf, "-y", outfile]
    else:
        # 普通直转：速度快、体积小，但可能出现色彩断层
        cmd += ["-vf", "fps=%d,%s" % (fps, scale), "-y", outfile]
    return cmd


def convert(infile, outfile, fps=15, width=480, start=0.0, duration=0.0,
            high_quality=True, log_callback=None, done_callback=None):
    """在子线程中执行转换。log_callback(line); done_callback(success, message)。"""
    ffmpeg = get_ffmpeg()
    cmd = build_command(ffmpeg, infile, outfile, fps, width, start, duration, high_quality)

    if log_callback:
        log_callback(">> " + " ".join(cmd) + "\n")

    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        # ffmpeg 进度信息在 stderr
        for line in proc.stderr:
            if log_callback:
                log_callback(line)
        proc.wait()
        if proc.returncode == 0 and os.path.isfile(outfile):
            size = os.path.getsize(outfile)
            msg = "转换完成：%s\n输出大小：%s" % (outfile, human_size(size))
            if done_callback:
                done_callback(True, msg)
        else:
            err = proc.stderr.read() if proc.stderr else ""
            msg = "转换失败（返回码 %d）\n%s" % (proc.returncode, err[:2000])
            if done_callback:
                done_callback(False, msg)
    except Exception as e:
        if done_callback:
            done_callback(False, "转换异常：%s" % e)


def human_size(n):
    for unit in ["B", "KB", "MB", "GB"]:
        if n < 1024:
            return "%.1f %s" % (n, unit)
        n /= 1024.0
    return "%.1f TB" % n
