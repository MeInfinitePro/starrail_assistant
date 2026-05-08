import os
import subprocess
import json
import time
from typing import Optional
import psutil
from pathlib import Path
import module.interface.InterfaceManager as interface
# 尝试导入Windows窗口操作库
try:
    import win32gui
    import win32con
    import win32process

    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False


class StarRailLauncherWithCache:
    """带路径缓存的崩坏：星穹铁道启动器"""

    def __init__(self, cache_file="starrail_config.json"):
        self.json_path = os.path.join(os.path.dirname(__file__), '../../assets/json')
        self.cache_file = os.path.join(self.json_path, cache_file)
        self.config = self.load_config()
        self.game_exe_path = self.config.get("game_path")
        self.game_process = None

    def load_config(self) -> dict:
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    print(f"✓ 加载配置文件: {self.cache_file}")
                    return config
            except Exception as e:
                print(f"加载配置文件失败: {e}")
                return {}
        else:
            print("未找到配置文件，将进行首次搜索")
            return {}

    def save_config(self):
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            print(f"✓ 配置已保存: {self.cache_file}")
        except Exception as e:
            print(f"保存配置失败: {e}")

    def search_game_on_drive(self, drive: str) -> Optional[str]:
        """在指定磁盘搜索 StarRail.exe"""
        print(f"正在搜索 {drive} 盘...")
        search_paths = [
            drive,
            os.path.join(drive, "\\"),
            os.path.join(drive, "\\Star Rail"),
            os.path.join(drive, "\\Games\\Star Rail"),
            os.path.join(drive, "\\Program Files\\Star Rail"),
            os.path.join(drive, "\\Program Files (x86)\\Star Rail"),
        ]

        for search_path in search_paths:
            if not os.path.exists(search_path):
                continue

            try:
                for root, dirs, files in os.walk(search_path):
                    depth = root.replace(drive, "").count(os.sep)
                    if depth > 5:
                        del dirs[:]
                        continue

                    if 'StarRail.exe' in files:
                        exe_path = os.path.join(root, 'StarRail.exe')
                        print(f"✓ 找到游戏: {exe_path}")
                        return exe_path

                    if 'Game' in dirs and depth < 3:
                        game_path = os.path.join(root, 'Game', 'StarRail.exe')
                        if os.path.exists(game_path):
                            print(f"✓ 找到游戏: {game_path}")
                            return game_path
            except (PermissionError, OSError):
                continue
        return None

    def full_disk_search(self, priority_drives: list = None) -> Optional[str]:
        """全盘搜索游戏路径"""
        if priority_drives is None:
            priority_drives = ['D:', 'E:', 'C:']

        print("=" * 60)
        print("首次启动，正在全盘搜索 StarRail.exe...")
        print("=" * 60)

        for drive in priority_drives:
            if os.path.exists(drive):
                exe_path = self.search_game_on_drive(drive)
                if exe_path:
                    return exe_path

        import string
        for letter in string.ascii_uppercase:
            drive = f"{letter}:"
            if drive not in priority_drives and os.path.exists(drive):
                exe_path = self.search_game_on_drive(drive)
                if exe_path:
                    return exe_path

        print("✗ 全盘搜索未找到 StarRail.exe")
        return None

    def get_game_path(self) -> Optional[str]:
        """获取游戏路径（优先使用缓存）"""
        if self.game_exe_path and os.path.exists(self.game_exe_path):
            print(f"✓ 使用缓存的路径: {self.game_exe_path}")
            return self.game_exe_path

        if self.game_exe_path and not os.path.exists(self.game_exe_path):
            print(f"⚠ 缓存的路径不存在: {self.game_exe_path}")
            print("将重新搜索...")

        exe_path = self.full_disk_search(priority_drives=['D:', 'E:', 'C:'])

        if exe_path:
            self.game_exe_path = exe_path
            self.config['game_path'] = exe_path
            self.save_config()
            return exe_path
        return None

    def launch_game(self, width: int = 1920, height: int = 1080, fullscreen: bool = False,
                    wait_for_window: bool = True) -> Optional[subprocess.Popen]:
        """启动游戏"""
        exe_path = self.get_game_path()
        if not exe_path:
            print("错误: 未找到游戏，请检查游戏是否已安装")
            return None

        if not os.path.exists(exe_path):
            print(f"错误: 游戏文件不存在 - {exe_path}")
            return None

        fullscreen_flag = "1" if fullscreen else "0"
        params = [
            exe_path,
            "-screen-fullscreen", fullscreen_flag,
            "-screen-width", str(width),
            "-screen-height", str(height)
        ]

        print("\n" + "=" * 60)
        print("启动游戏:")
        print(f"  程序: {exe_path}")
        print(f"  分辨率: {width}x{height}")
        print(f"  模式: {'全屏' if fullscreen else '窗口化/非全屏'}")
        print("=" * 60)

        try:
            self.game_process = subprocess.Popen(params)
            print(f"✓ 游戏进程已启动 (PID: {self.game_process.pid})")

            if wait_for_window:
                print("等待游戏窗口加载...")
                time.sleep(5)
                print("✓ 游戏窗口已加载")

            return self.game_process
        except Exception as e:
            print(f"启动失败: {e}")
            return None

    def close_game(self):
        """关闭游戏"""
        print("正在关闭游戏...")
        closed = False

        if self.game_process:
            try:
                self.game_process.terminate()
                self.game_process.wait(timeout=5)
                print("✓ 游戏已关闭（通过进程对象）")
                closed = True
            except:
                pass

        if not closed:
            try:
                for proc in psutil.process_iter(['pid', 'name']):
                    if proc.info['name'] == 'StarRail.exe':
                        proc.terminate()
                        proc.wait(timeout=5)
                        print(f"✓ 游戏已关闭（通过进程名）")
                        closed = True
            except Exception as e:
                print(f"关闭游戏时出错: {e}")

        if not closed:
            print("✗ 未找到运行中的游戏进程")

        self.game_process = None
        return closed

    def clear_cache(self):
        if os.path.exists(self.cache_file):
            os.remove(self.cache_file)
            print(f"✓ 已清除缓存: {self.cache_file}")
        self.game_exe_path = None
        self.config = {}

    def get_cached_path(self) -> Optional[str]:
        return self.game_exe_path

    def check_window_and_fix(self):
        """检查窗口分辨率，不符合则重启游戏"""
        try:
            import pygetwindow as gw
        except ImportError:
            print("请安装 pygetwindow: pip install pygetwindow")
            return False

        target_width, target_height = 1920, 1080
        game_windows = [w for w in gw.getAllWindows() if "星穹铁道" in w.title or "StarRail" in w.title]

        if not game_windows:
            print("未找到游戏窗口，正在启动游戏...")
            self.launch_game(width=1920, height=1080, fullscreen=False)
            return True

        game_win = game_windows[0]
        current_width = game_win.width
        current_height = game_win.height
        is_fullscreen = game_win.isMaximized

        if (current_width == target_width and current_height == target_height) and not is_fullscreen:
            print(f"✓ 游戏窗口设置正确 ({current_width}x{current_height}, 窗口模式)")
            return True

        print(f"⚠ 检测到窗口异常: {current_width}x{current_height}, 全屏:{is_fullscreen}")
        print("正在重启游戏以应用正确设置...")

        self.close_game()
        time.sleep(2)
        self.launch_game(width=1920, height=1080, fullscreen=False)
        return True

    # ========== 新增：基于进程切换窗口功能 ==========
    def switch_to_game(self, force: bool = False) -> bool:
        """通过进程查找游戏窗口并切换到前台"""
        if not HAS_WIN32:
            print("请安装 pywin32: pip install pywin32")
            return False

        # 查找游戏进程PID
        target_pids = []
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if proc.info['name'] in ["StarRail.exe", "崩坏星穹铁道.exe", "HonkaiStarRail.exe"]:
                    target_pids.append(proc.info['pid'])
            except:
                pass

        if not target_pids:
            print("✗ 未找到游戏进程")
            return False

        # 查找对应窗口
        def enum_callback(hwnd, hwnd_list):
            if win32gui.IsWindowVisible(hwnd) and win32gui.IsWindowEnabled(hwnd):
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                if pid in target_pids:
                    hwnd_list.append(hwnd)
            return True

        windows = []
        win32gui.EnumWindows(enum_callback, windows)

        if not windows:
            print("✗ 未找到游戏窗口")
            return False

        hwnd = windows[0]
        title = win32gui.GetWindowText(hwnd)
        print(f"找到窗口: {title}")

        # 恢复并激活窗口
        if win32gui.IsIconic(hwnd):
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            time.sleep(0.1)

        win32gui.SetForegroundWindow(hwnd)

        # 强制模式：模拟Alt键辅助激活
        if force:
            import win32api
            win32api.keybd_event(win32con.VK_MENU, 0, 0, 0)
            win32api.keybd_event(win32con.VK_MENU, 0, win32con.KEYEVENTF_KEYUP, 0)
            win32gui.SetForegroundWindow(hwnd)

        print("✓ 已切换到游戏窗口")
        return True

    def is_game_running(self) -> bool:
        """检查游戏是否正在运行"""
        for proc in psutil.process_iter(['name']):
            try:
                if proc.info['name'] in ["StarRail.exe", "崩坏星穹铁道.exe", "HonkaiStarRail.exe"]:
                    return True
            except:
                pass
        return False


class OpenOrClose:
    def __init__(self):
        self.launcher = StarRailLauncherWithCache(cache_file="starrail_config.json")
        self.is_opened = False
        self.assets_path = Path(__file__).resolve().parent.parent.parent
    def auto_open(self):
        cached_path = self.launcher.get_cached_path()
        if cached_path and os.path.exists(cached_path):
            print(f"\n发现已保存的游戏路径: {cached_path}")
            print("将直接使用该路径启动...")
        else:
            print("\n首次运行，将进行全盘搜索（优先D盘）...")

        process = self.launcher.launch_game(
            width=1920,
            height=1080,
            fullscreen=False,
            wait_for_window=True
        )

        if process:
            print("\n✓ 游戏启动成功!")
            print(f"  进程ID: {process.pid}")
            print(f"  配置文件: {self.launcher.cache_file}")
            self.is_opened = True
        else:
            print("\n✗ 游戏启动失败")
            self.is_opened = False

    def close_game(self):
        """关闭游戏"""
        return self.launcher.close_game()

    def check_and_fix_window(self):
        """检查并修复窗口设置"""
        return self.launcher.check_window_and_fix()

    # ========== 新增接口 ==========
    def switch_to_game(self, force: bool = False):
        """切换到游戏窗口"""
        return self.launcher.switch_to_game(force)

    def is_game_running(self):
        """检查游戏是否在运行"""
        return self.launcher.is_game_running()
    def login(self):
        """进入游戏"""
        if self.is_game_running():
            self.switch_to_game()
            common_path = self.assets_path.joinpath("assets","images","common")
            if not interface.wait_until(common_path.joinpath("in_login.png"),timeout=30.0):
                print("当前不在登录界面，登录失败")
                return
            interface.wait_and_click(common_path.joinpath("in_login.png"),timeout=5)
            if not interface.wait_until(common_path.joinpath("in_main.png")):
                print("登录失败")
                return
            print("登录成功")
        else:
            self.auto_open()
            self.login()


if __name__ == "__main__":
    # 安装依赖: pip install psutil pygetwindow pywin32
    game_ = OpenOrClose()
    game_.login()