import time

from module.common.Locate import GetPosition
from pathlib import Path
import pyautogui
import module.interface.InterfaceManager as interface
from module.common.AutoOpen import OpenOrClose
imag_path = Path(__file__).resolve().parent.parent.parent.joinpath("assets","images")
common_img_path = imag_path.joinpath("common")
daily_task_img_path = imag_path.joinpath("daily_task")

physical_power_img_path = imag_path.joinpath("physical_power")

calyx_img_path = physical_power_img_path.joinpath("calyx_golden")
pos = GetPosition()
game = OpenOrClose()

def clear(num:int):
    """

    :param num:
    :return:
    """
    if not interface.wait_until(imag_path.joinpath("common","in_main.png")):
        print("当前不在主界面")
        return

    pyautogui.press("f4")
    #切换到生存索引界面
    interface.interface_switch(1030,0)

    if not interface.wait_until(physical_power_img_path.joinpath("survival_index.png")):
        print("当前不在生存索引界面")
        interface.wait_and_click(daily_task_img_path.joinpath("exit.png"))
        return
    if not interface.interface_switch(1200,-260):
        print("点击拟造花萼（金）失败")
        interface.wait_and_click(daily_task_img_path.joinpath("exit.png"))
        return

    interface.interface_switch(1200,-260)

    if not interface.wait_until(calyx_img_path.joinpath("bud_of_aether.png")):
        return
    x,y=interface.wait_until(calyx_img_path.joinpath("bud_of_aether.png"))
    pyautogui.click(x + 368, y)

    # 设置要消耗的体力值
    #待完成
    pyautogui.click(interface.wait_until(calyx_img_path.joinpath("add.png")))
    pyautogui.click(interface.wait_until(calyx_img_path.joinpath("challenge.png")))
    pyautogui.click(interface.wait_until(calyx_img_path.joinpath("start_challenge.png")))
    pyautogui.click(interface.wait_until(calyx_img_path.joinpath("combat.png")))
    pyautogui.click(interface.wait_until(calyx_img_path.joinpath("exit_level.png"),timeout=60))
    interface.wait_and_click(daily_task_img_path.joinpath("exit.png"))


def get_rest_energy():

    pass
if __name__ == '__main__':
    time.sleep(3)
    # game.login()
    clear(1)
    # pyautogui.click(interface.wait_until(calyx_img_path.joinpath("challenge.png")))
    # pyautogui.click(interface.wait_until(calyx_img_path.joinpath("start_challenge.png")))
    # pyautogui.click(interface.wait_until(calyx_img_path.joinpath("combat.png")))
    # pyautogui.click(interface.wait_until(calyx_img_path.joinpath("exit_level.png")))
    # interface.wait_and_click(daily_task_img_path.joinpath("exit.png"))
    # interface.wait_and_click(daily_task_img_path.joinpath("exit.png"))


