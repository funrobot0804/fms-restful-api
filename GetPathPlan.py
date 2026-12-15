import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading

# 取得規劃路線
# Get the planned path of a robot
url = "http://127.0.0.1:6600"+"/get_pathplan"
payload = { "robot_name": "msi_a"        # 必須指定機器人的名稱 / the robot name must be given
            }
r = requests.post(url, data=json.dumps(payload))

#print(r.text)

'''
回傳資料格式 / Response format
{
    'result':'success',          # 'success'代表console端沒錯誤，若console端發生錯誤則會回傳純文字'fail'(非JSON)
                                 # 'success' => no error on the console side; on a console error the plain text 'fail' (not JSON) is returned

    'value': [  [-1.33, 3.55], [-1.31, 3.55], [-1.30, 3.55]...]

             # 一般會回傳 [[x0,y0],[x1,y1],[x2,y2],[x3,y3],[x4,y4]...] (list, 單位:公尺)
             # Normally returns [[x0,y0],[x1,y1],[x2,y2],[x3,y3],[x4,y4]...] (list, unit: m)
             # 機器沒在動時，回傳 [] (list)
             # When the robot is not moving, returns [] (list)
             #
             #
             # 發生錯誤，回傳字串(str)
             # On error, returns a string (str)
             # 錯誤字串: "TaskManager not support (version<=1.0)" (派車版本不支援 / not supported by this dispatch version)
             #           "Found no robot" (找不到機器人 / robot not found)
    }


'''

json_data = r.json()
print("json_data['value']=")
print(json_data['value'])
