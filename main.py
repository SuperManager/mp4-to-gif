#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
MP4 -> GIF 轻量转换器（Windows 独立版）
依赖：tkinter（Python 自带）+ 内置 ffmpeg 二进制
转换质量：FFmpeg palettegen + paletteuse 高质控色板方案
"""
import os
import sys
import subprocess
import threading

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from core import get_ffmpeg, build_command, convert, human_size


# ----------------------------------------------------------------------------
# GUI
# ----------------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MP4 → GIF 转换器")
        self.resizable(True, False)
        try:
            self.iconbitmap()  # 无图标则忽略
        except Exception:
            pass
        self._build_widgets()
        # 启动检查 ffmpeg
        self.after(300, self._check_ffmpeg)

    def _check_ffmpeg(self):
        try:
            ff = get_ffmpeg()
            out = subprocess.run([ff, "-version"], capture_output=True, text=True, timeout=10)
            if out.returncode == 0:
                self.status_var.set("就绪 · ffmpeg: " + ff)
            else:
                self.status_var.set("警告：ffmpeg 不可用")
        except Exception:
            self.status_var.set("警告：未找到 ffmpeg")

    def _build_widgets(self):
        pad = {"padx": 10, "pady": 5}
        f = ttk.Frame(self)
        f.pack(fill="x", **pad)

        # 输入文件
        ttk.Label(f, text="输入视频：").grid(row=0, column=0, sticky="e")
        self.in_var = tk.StringVar()
        ttk.Entry(f, textvariable=self.in_var, width=55).grid(row=0, column=1, padx=5)
        ttk.Button(f, text="浏览…", command=self._browse_in).grid(row=0, column=2)

        # 输出文件
        ttk.Label(f, text="输出 GIF：").grid(row=1, column=0, sticky="e")
        self.out_var = tk.StringVar()
        ttk.Entry(f, textvariable=self.out_var, width=55).grid(row=1, column=1, padx=5)
        ttk.Button(f, text="另存为…", command=self._browse_out).grid(row=1, column=2)

        # 参数区
        p = ttk.LabelFrame(self, text="转换参数")
        p.pack(fill="x", **pad)

        # 帧率
        ttk.Label(p, text="帧率 FPS：").grid(row=0, column=0, sticky="e", padx=5, pady=3)
        self.fps_var = tk.IntVar(value=15)
        ttk.Spinbox(p, from_=1, to=30, textvariable=self.fps_var, width=8).grid(row=0, column=1, sticky="w", padx=5)

        # 宽度
        ttk.Label(p, text="宽度(px)：").grid(row=0, column=2, sticky="e", padx=5)
        self.width_var = tk.IntVar(value=480)
        ttk.Spinbox(p, from_=0, to=2000, textvariable=self.width_var, width=8,
                    increment=20).grid(row=0, column=3, sticky="w", padx=5)
        ttk.Label(p, text="(0=原始宽度)").grid(row=0, column=4, sticky="w", padx=5)

        # 起始 / 时长
        ttk.Label(p, text="起始(s)：").grid(row=1, column=0, sticky="e", padx=5, pady=3)
        self.start_var = tk.DoubleVar(value=0.0)
        ttk.Spinbox(p, from_=0, to=100000, textvariable=self.start_var, width=8,
                    increment=1).grid(row=1, column=1, sticky="w", padx=5)
        ttk.Label(p, text="时长(s)：").grid(row=1, column=2, sticky="e", padx=5)
        self.dur_var = tk.DoubleVar(value=0.0)
        ttk.Spinbox(p, from_=0, to=100000, textvariable=self.dur_var, width=8,
                    increment=1).grid(row=1, column=3, sticky="w", padx=5)
        ttk.Label(p, text="(0=全部)").grid(row=1, column=4, sticky="w", padx=5)

        # 质量
        self.hq_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(p, text="高质量调色板（推荐，色彩更准）", variable=self.hq_var).grid(
            row=2, column=0, columnspan=5, sticky="w", padx=5, pady=3)

        # 进度条
        self.prog = ttk.Progressbar(self, mode="indeterminate")
        self.prog.pack(fill="x", **pad)

        # 按钮
        btns = ttk.Frame(self)
        btns.pack(fill="x", **pad)
        self.convert_btn = ttk.Button(btns, text="开始转换", command=self._start)
        self.convert_btn.pack(side="left", padx=(0, 5))
        self.open_btn = ttk.Button(btns, text="打开输出文件夹", command=self._open_out, state="disabled")
        self.open_btn.pack(side="left")

        # 日志
        ttk.Label(self, text="运行日志：").pack(anchor="w", **pad)
        self.log = tk.Text(self, height=8, width=90, wrap="word")
        self.log.pack(fill="both", expand=True, **pad)

        # 状态栏
        self.status_var = tk.StringVar(value="初始化…")
        ttk.Label(self, textvariable=self.status_var, relief="sunken", anchor="w").pack(
            fill="x", side="bottom")

    # ---- 事件 ----
    def _browse_in(self):
        path = filedialog.askopenfilename(
            title="选择视频文件",
            filetypes=[("视频", "*.mp4 *.mov *.avi *.mkv *.webm *.flv"), ("全部", "*.*")],
        )
        if path:
            self.in_var.set(path)
            if not self.out_var.get():
                base, _ = os.path.splitext(path)
                self.out_var.set(base + ".gif")

    def _browse_out(self):
        path = filedialog.asksaveasfilename(
            title="保存 GIF", defaultextension=".gif",
            filetypes=[("GIF", "*.gif")],
        )
        if path:
            self.out_var.set(path)

    def _log(self, text):
        self.log.insert("end", text)
        self.log.see("end")

    def _start(self):
        infile = self.in_var.get().strip()
        outfile = self.out_var.get().strip()
        if not infile or not os.path.isfile(infile):
            messagebox.showerror("错误", "请先选择有效的输入视频文件。")
            return
        if not outfile:
            messagebox.showerror("错误", "请设置输出 GIF 路径。")
            return
        outdir = os.path.dirname(outfile)
        if outdir and not os.path.isdir(outdir):
            messagebox.showerror("错误", "输出目录不存在：%s" % outdir)
            return

        self.convert_btn.config(state="disabled")
        self.open_btn.config(state="disabled")
        self.prog.start(20)
        self.status_var.set("转换中…")
        self._log("\n=== 开始转换 ===\n")

        def worker():
            convert(
                infile, outfile,
                fps=self.fps_var.get(),
                width=self.width_var.get(),
                start=self.start_var.get(),
                duration=self.dur_var.get(),
                high_quality=self.hq_var.get(),
                log_callback=self._log,
                done_callback=self._finish,
            )

        threading.Thread(target=worker, daemon=True).start()

    def _finish(self, success, msg):
        self.prog.stop()
        self.after(0, lambda: self._log(msg + "\n"))
        if success:
            self.status_var.set("完成")
            self.open_btn.config(state="normal")
            self.after(0, lambda: messagebox.showinfo("完成", msg))
        else:
            self.status_var.set("失败")
            self.after(0, lambda: messagebox.showerror("失败", msg))
        self.convert_btn.config(state="normal")

    def _open_out(self):
        outfile = self.out_var.get().strip()
        if outfile and os.path.isfile(outfile):
            os.startfile(os.path.dirname(outfile))


def main():
    app = App()
    app.mainloop()


def cli():
    """命令行模式：MP4转GIF.exe --cli -i in.mp4 -o out.gif [-f 15] [-w 480] [--no-hq] [--start 0] [--dur 0]"""
    import argparse, traceback
    logfile = None
    try:
        p = argparse.ArgumentParser(description="MP4 转 GIF（高质量调色板）")
        p.add_argument("-i", "--input", required=True, help="输入视频")
        p.add_argument("-o", "--output", required=True, help="输出 GIF")
        p.add_argument("-f", "--fps", type=int, default=15)
        p.add_argument("-w", "--width", type=int, default=480, help="宽度(px)，0=原始")
        p.add_argument("--start", type=float, default=0.0, help="起始秒")
        p.add_argument("--dur", type=float, default=0.0, help="时长秒，0=全部")
        p.add_argument("--no-hq", action="store_true", help="关闭高质量调色板")
        args = p.parse_args(sys.argv[2:])

        logfile = args.output + ".log"

        def log(s):
            try:
                with open(logfile, "a", encoding="utf-8") as fh:
                    fh.write(s)
            except Exception:
                pass

        def done(ok, msg):
            log(msg + "\n")
            sys.exit(0 if ok else 1)

        log("FFMPEG=%s\nARGS=%s\n" % (get_ffmpeg(), args))
        convert(
            args.input, args.output, fps=args.fps, width=args.width,
            start=args.start, duration=args.dur, high_quality=not args.no_hq,
            log_callback=log, done_callback=done,
        )
    except SystemExit:
        raise
    except Exception as e:
        try:
            if logfile:
                with open(logfile, "a", encoding="utf-8") as fh:
                    fh.write("EXCEPTION: %s\n%s\n" % (e, traceback.format_exc()))
        except Exception:
            pass
        sys.exit(3)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("--cli", "-c"):
        cli()
    else:
        main()
