"""
run_app.py - 论文笔记 macOS App 启动文件

这个文件的作用：
1. 在后台启动 Flask 服务器
2. 创建一个原生 macOS 窗口
3. 在窗口中显示我们的网页应用

双击这个文件（打包后是 .app）就能直接使用论文笔记软件
"""

import threading
import webview  # pywebview 库，用于创建原生窗口
import sys
import os

# 确保能找到我们的模块
# 打包后，文件会在 .app 包内部，需要设置正确的路径
if getattr(sys, 'frozen', False):
    # 如果是打包后的 App
    application_path = os.path.dirname(sys.executable)
    # 切换到资源目录
    os.chdir(os.path.join(application_path, '..', 'Resources'))
else:
    # 如果是直接运行 Python 脚本
    application_path = os.path.dirname(os.path.abspath(__file__))
    os.chdir(application_path)

# 导入我们的 Flask 应用
from app import app
from database import init_database


def start_server():
    """
    在后台线程中启动 Flask 服务器

    为什么用线程？
    - Flask 服务器会一直运行，等待请求
    - 如果不用线程，窗口就无法显示
    - 用线程让服务器在后台运行，窗口在前台显示
    """
    # 初始化数据库
    init_database()

    # 启动 Flask，关闭调试模式和重载器
    # use_reloader=False 很重要，否则会启动两次
    app.run(
        host='127.0.0.1',
        port=5001,
        debug=False,
        use_reloader=False,
        threaded=True
    )


def main():
    """
    主函数：启动应用
    """
    # 在后台线程启动服务器
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()

    # 等待服务器启动
    import time
    time.sleep(1)

    # 创建原生窗口，显示我们的网页应用
    # 参数说明：
    # - 第一个参数：窗口标题
    # - url：要显示的网址
    # - width/height：窗口大小
    # - min_size：最小窗口大小
    webview.create_window(
        '论文笔记',
        url='http://127.0.0.1:5001',
        width=1200,
        height=800,
        min_size=(800, 600)
    )

    # 启动窗口（这会阻塞，直到窗口关闭）
    webview.start()


if __name__ == '__main__':
    main()
