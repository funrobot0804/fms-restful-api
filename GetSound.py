import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading

# 取得可播放的音效檔清單 (AMR上的檔案 + console本機 .\sound 資料夾內的mp3)
# Get the list of playable sound files (files on the AMR + mp3 files in the local .\sound folder of the console)
url = "http://127.0.0.1:6600"+"/get_sound"
payload = {
            "robot_name": "msi_a"      # 必須指定機器人的名稱 / the robot name must be given
            }
r = requests.post(url, data=json.dumps(payload))

#print(r.text)

'''
回傳資料格式 / Response format
{
    'result':'success',          # 'success'代表console端沒錯誤，若console端發生錯誤則會回傳純文字'fail'(非JSON)
                                 # 'success' => no error on the console side; on a console error the plain text 'fail' (not JSON) is returned


    'value': [
                'auto_load_map_fail.mp3',
                'auto_load_map_start.mp3',
                'auto_load_map_stop.mp3',
                'auto_load_map_success.mp3',
                'load_fail.mp3',
                'load_success.mp3',
                'no_charging.mp3',
                'no_set_init_map.mp3',
                'no_set_init_pos.mp3',
                'program_error.mp3',
                'relocate_fail.mp3',
                'relocate_sucess.mp3',
                '[take_elevator]enter.mp3',
                '[take_elevator]finish.mp3',
                '[take_elevator]leave.mp3',
                '[take_elevator]ready.mp3',
                '[take_elevator]wait.mp3',
             ]


             # 一般會回傳 ['檔名1.mp3','檔名2.mp3','檔名3.mp3'...] (list)
             # Normally returns ['file1.mp3','file2.mp3','file3.mp3'...] (list)
             #
             #
             # 發生錯誤，回傳字串(str)
             # On error, returns a string (str)
             # 錯誤字串: "TaskManager not support (version<=1.0)" (派車版本不支援 / not supported by this dispatch version)
             #           "Found no robot" (找不到機器人 / robot not found)
             #           "Connection error robot" (無法連線到機器人 / cannot connect to the robot)
    }


'''

json_data = r.json()
print("json_data['value']=")
print(json_data['value'])
