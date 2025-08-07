# -*- coding: UTF-8 -*-
import tkinter as tk
from tkinter import scrolledtext, messagebox
from tkinter import ttk
import subprocess
import threading
import queue
import os
import sys
import locale
import ctypes
import time
import os
import re
from datetime import datetime

# 定义Windows API常量
PROCESS_TERMINATE = 0x0001
WAIT_OBJECT_0 = 0

class BATRunner(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MOJANG MINECRAFT LAUNCHER")
        self.geometry("800x600")
        self.output_queue = queue.Queue()
        
        # 获取系统默认编码
        self.system_encoding = locale.getpreferredencoding() or 'gbk'
        
        # 设置主题和样式
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.configure_style()
        
        # 自动检测start.bat文件
        self.find_bat_file()
        
        self.process = None  # 存储当前运行的进程
        self.running = False  # 标记是否正在运行
        
        self.create_widgets()
        
    def configure_style(self):
        # 自定义样式
        self.style.configure('Title.TLabel', 
                            font=('Arial', 16, 'bold'),
                            background='#333',
                            foreground='white',
                            padding=10)
        
        self.style.configure('Run.TButton', 
                            font=('Arial', 10, 'bold'),
                            background='#2196F3',
                            foreground='white',
                            width=15)
        
        self.style.configure('Stop.TButton', 
                            font=('Arial', 10, 'bold'),
                            background='#F44336',
                            foreground='white',
                            width=12)
        
        self.style.configure('Clear.TButton', 
                            background='#FF9800',
                            foreground='white',
                            width=12)
        
        self.style.configure('Exit.TButton', 
                            background='#9E9E9E',
                            foreground='white',
                            width=12)
        
        self.style.configure('Info.TLabel', 
                            font=('Arial', 10),
                            background='#f0f0f0',
                            padding=5)
        
        self.output_style = {
            'background': 'black',
            'foreground': 'white',
            'insertbackground': 'white',
            'font': ('Consolas', 10),
            'wrap': tk.WORD
        }
        
    def find_bat_file(self):
        """查找同目录下的start.bat文件"""
        try:
            # 获取程序所在目录
            base_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
            bat_path = os.path.join(base_dir, "start.bat")
            
            if os.path.isfile(bat_path):
                self.bat_file_path = bat_path
                self.bat_file_status = "找到 start.bat 文件"
                self.bat_file_dir = base_dir
            else:
                self.bat_file_path = None
                self.bat_file_status = "错误: 未找到 start.bat 文件"
                self.bat_file_dir = None
                
        except Exception as e:
            self.bat_file_path = None
            self.bat_file_status = f"错误: {str(e)}"
            self.bat_file_dir = None
    
    def create_widgets(self):
        # 创建标题栏
        title_frame = ttk.Frame(self)
        title_frame.pack(fill=tk.X)
        
        title_label = ttk.Label(
            title_frame, 
            text="MOJANG MINECRAFT LAUNCHER", 
            style='Title.TLabel'
        )
        title_label.pack(fill=tk.X)
        
        # 创建信息栏
        info_frame = ttk.Frame(self, padding=10)
        info_frame.pack(fill=tk.X)
        
        self.file_label = ttk.Label(
            info_frame, 
            text=f"默认文件: {self.bat_file_path or '无'}", 
            style='Info.TLabel'
        )
        self.file_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.status_label = ttk.Label(
            info_frame, 
            text=self.bat_file_status, 
            style='Info.TLabel'
        )
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # 创建按钮栏
        button_frame = ttk.Frame(self, padding=10)
        button_frame.pack(fill=tk.X)
        
        # 执行按钮
        self.run_button = ttk.Button(
            button_frame,
            text="执行MINECRAFT",
            command=self.run_bat_file,
            style='Run.TButton'
        )
        self.run_button.pack(side=tk.LEFT, padx=5, ipadx=5, ipady=3)
        
        # 停止按钮
        self.stop_button = ttk.Button(
            button_frame,
            text="关闭命令行",
            command=self.stop_bat_file,
            style='Stop.TButton',
            state=tk.DISABLED
        )
        self.stop_button.pack(side=tk.LEFT, padx=5, ipadx=5, ipady=3)
        
        # 清除按钮
        self.clear_button = ttk.Button(
            button_frame,
            text="清除输出",
            command=self.clear_output,
            style='Clear.TButton'
        )
        self.clear_button.pack(side=tk.LEFT, padx=5, ipadx=5, ipady=3)
        
        # 退出按钮
        self.exit_button = ttk.Button(
            button_frame,
            text="退出程序",
            command=self.destroy,
            style='Exit.TButton'
        )
        self.exit_button.pack(side=tk.RIGHT, padx=5, ipadx=5, ipady=3)
        
        # 创建日志区域框架
        log_frame = ttk.Frame(self)
        log_frame.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)
        
        # 添加说明标签
        self.encoding_label = ttk.Label(
            log_frame,
            text=f"系统编码: {self.system_encoding} - 输出中 � 表示无法解码的字符",
            style="Info.TLabel"
        )
        self.encoding_label.pack(fill=tk.X, pady=(0, 5))
        
        # 输出显示区域
        self.output_area = scrolledtext.ScrolledText(
            log_frame, 
            **self.output_style
        )
        self.output_area.pack(expand=True, fill=tk.BOTH)
        
        # 配置标签颜色
        self.output_area.tag_configure("success", foreground="#8BC34A")
        self.output_area.tag_configure("error", foreground="#F44336")
        self.output_area.tag_configure("warning", foreground="#FFC107")
        self.output_area.tag_configure("encoding_issue", foreground="#FF9800")
        self.output_area.tag_configure("stopped", foreground="#9C27B0")
        
        # 状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        status_bar = ttk.Label(
            self, 
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 添加初始消息
        self.output_area.insert(tk.END, "==== BAT文件执行工具 ====\n\n", "success")
        if self.bat_file_path:
            self.output_area.insert(tk.END, f"已找到：{self.bat_file_path}\n", "success")
            self.output_area.insert(tk.END, "点击上方 '执行' 按钮运行程序\n", "success")
            self.output_area.insert(tk.END, f"系统默认编码: {self.system_encoding}\n\n", "warning")
        else:
            self.output_area.insert(tk.END, f"{self.bat_file_status}\n", "error")
            self.output_area.insert(tk.END, "请在程序同目录下放置'start.bat'文件\n", "warning")
    
    def run_bat_file(self):
        self.log()
        if not self.bat_file_path:
            self.output_area.insert(tk.END, "错误：未找到start.bat文件\n", "error")
            return
        
        # 禁用执行按钮，启用停止按钮
        self.run_button.state(['disabled'])
        self.stop_button.state(['!disabled'])
        self.clear_button.state(['disabled'])
        
        # 清空输出区域
        self.output_area.delete(1.0, tk.END)
        self.output_area.insert(tk.END, f">>> 开始执行: {self.bat_file_path}\n", "success")
        self.output_area.insert(tk.END, f">>> 使用编码: {self.system_encoding}\n", "success")
        self.output_area.insert(tk.END, ">>> 如果出现 � 可能是无法解码的字符\n", "warning")
        self.output_area.insert(tk.END, ">>> 点击 '停止执行' 按钮可终止当前进程\n", "warning")
        self.output_area.insert(tk.END, "-" * 80 + "\n")
        
        self.status_var.set("正在执行批处理文件...")
        self.running = True
        
        # 在新线程中执行BAT文件
        threading.Thread(
            target=self.execute_bat_thread,
            daemon=True
        ).start()
        
        # 开始检查输出队列
        self.after(100, self.read_output_queue)
    
    def execute_bat_thread(self):
        try:
            # 设置工作目录为bat文件所在目录
            working_dir = self.bat_file_dir
            
            # 启动子进程执行批处理文件（使用系统默认编码）
            self.process = subprocess.Popen(
                self.bat_file_path,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.PIPE,
                cwd=working_dir,
                bufsize=1,  # 行缓冲
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
            )
            
            # 实时读取输出
            while True:
                # 读取原始字节输出
                output_line = self.process.stdout.readline()
                
                # 检查是否被停止
                if not self.running:
                    break
                
                # 没有更多输出时退出循环
                if not output_line and self.process.poll() is not None:
                    break
                
                if output_line:
                    try:
                        # 尝试使用系统默认编码解码
                        decoded_line = output_line.decode(self.system_encoding)
                    except UnicodeDecodeError:
                        try:
                            # 尝试备份编码GBK
                            decoded_line = output_line.decode('gbk', errors='replace')
                        except:
                            # 所有尝试失败则替换所有字符
                            decoded_line = output_line.decode(errors='replace')
                        
                        # 标记编码问题
                        self.output_queue.put(("encoding", decoded_line))
                    else:
                        self.output_queue.put(("normal", decoded_line))
            
            # 获取退出代码
            return_code = self.process.poll() if self.running else -1
            
            if self.running:
                if return_code == 0:
                    self.output_queue.put(("success", f"\n>>> 执行成功，退出码: {return_code}\n"))
                else:
                    self.output_queue.put(("error", f"\n>>> 执行失败，退出码: {return_code}\n"))
            else:
                self.output_queue.put(("stopped", f"\n>>> 执行已被手动终止\n"))
                
            # 重置运行标志
            self.running = False
                
        except Exception as e:
            self.output_queue.put(("error", f"\n错误: {str(e)}\n"))
            self.running = False
    
    def stop_bat_file(self):
        if self.running and self.process:
            self.running = False
            
            # 添加停止信息
            self.output_queue.put(("stopped", ">>> 正在终止进程...\n"))
            
            try:
                # 尝试终止进程
                self.process.terminate()
                
                # 设置超时，如果进程没有及时退出则强制终止
                try:
                    self.process.wait(timeout=2.0)
                except subprocess.TimeoutExpired:
                    self.process.kill()
                    self.process.wait()
                    self.output_queue.put(("stopped", ">>> 进程已被强制终止\n"))
                else:
                    self.output_queue.put(("stopped", ">>> 进程已终止\n"))
                    
            except Exception as e:
                self.output_queue.put(("error", f">>> 终止进程时出错: {str(e)}\n"))
    
    def read_output_queue(self):
        try:
            while True:
                # 获取队列中的所有输出
                output_type, output = self.output_queue.get_nowait()
                if output:
                    if output_type == "encoding":
                        self.output_area.insert(tk.END, output, "encoding_issue")
                    elif output_type == "success":
                        self.output_area.insert(tk.END, output, "success")
                        self.status_var.set("执行完成 - 成功退出")
                        self.update_button_states()
                    elif output_type == "error":
                        self.output_area.insert(tk.END, output, "error")
                        self.status_var.set("执行完成 - 异常退出")
                        self.update_button_states()
                    elif output_type == "stopped":
                        self.output_area.insert(tk.END, output, "stopped")
                        self.status_var.set("进程已终止")
                        self.update_button_states()
                    else:
                        self.output_area.insert(tk.END, output)
                    
                    self.output_area.see(tk.END)  # 滚动到底部
        except queue.Empty:
            pass
        
        # 如果仍在运行则继续检查队列
        if self.running:
            self.after(100, self.read_output_queue)
        else:
            self.update_button_states()
    
    def update_button_states(self):
        """根据当前状态更新按钮状态"""
        if self.running:
            self.run_button.state(['disabled'])
            self.stop_button.state(['!disabled'])
            self.clear_button.state(['disabled'])
        else:
            self.run_button.state(['!disabled'])
            self.stop_button.state(['disabled'])
            self.clear_button.state(['!disabled'])
    
    def clear_output(self):
        self.output_area.delete(1.0, tk.END)
        self.output_area.insert(tk.END, "输出已清除\n", "warning")
        self.output_area.insert(tk.END, f"系统默认编码: {self.system_encoding}\n", "warning")
        self.status_var.set("就绪")
        
        # 添加提示信息
        if self.bat_file_path:
            self.output_area.insert(tk.END, f"点击 '执行 start.bat' 按钮可运行程序\n")
        else:
            self.output_area.insert(tk.END, "请在程序同目录下放置'start.bat'文件\n", "warning")

    def on_closing(self):
        """窗口关闭时的处理"""
        if self.running and self.process:
            if messagebox.askyesno("确认关闭", "批处理文件仍在运行，是否强制终止进程？"):
                try:
                    self.process.kill()
                except:
                    pass
        self.destroy()
    
    def log(event=None):
        # 日志目录和文件路径
        log_dir = os.path.join(os.path.dirname(__file__), 'log')
        log_file = os.path.join(log_dir, 'log.txt')
    
        # 创建日志目录（如果不存在）
        os.makedirs(log_dir, exist_ok=True)
    
        # 尝试读取现有日志获取最大计数（非线程安全）
        max_count = 0
        log_pattern = re.compile(r'^\[\d{6}:\d{2}:\d{2}\] (\d+)$')

        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
               for line in f:
                   match = log_pattern.match(line.strip())
                   if match:
                        try:
                            count = int(match.group(1))
                            max_count = max(max_count, count)
                        except ValueError:
                            continue
    
        # 准备新日志条目
        next_count = max_count + 1
        timestamp = datetime.now().strftime("%y%m%d:%H:%M")  # 格式: YYMMDD:小时:分钟

        # 写入日志（追加模式）
        with open(log_file, 'a') as f:
           f.write(f"[{timestamp}] {next_count}\n")

if __name__ == "__main__":
    app = BATRunner()
    # 设置窗口关闭事件处理
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
