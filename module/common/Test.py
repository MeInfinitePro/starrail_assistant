import time
import pyautogui

if __name__ == '__main__':
    i=0
    while(i<20):
        time.sleep(2)
        pyautogui.press('win')
        time.sleep(60)
        pyautogui.press('win')
        i+=1
