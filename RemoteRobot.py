import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

#透過此API，可命令FMS對機器人作遙控 前、後、左、右
#Make the FMS remote-control the robot: forward, backward, left, right

url = "http://127.0.0.1:6600"+"/remote_robot"
payload = {
            "robot_name":"msi_a",       # 格式為str，機器名稱 / str, robot name
            "direction": "Forward",     # 格式為str，方向，必須是 "Forward", "Backward", "Left", "Right" (大小寫需相符)
                                        # str, direction, must be "Forward", "Backward", "Left" or "Right" (case-sensitive)
            "speed": 0.4,               # 目前console不會使用此值，速度固定 (前後 0.3 m/s，左右 0.2 rad/s)
                                        # not used by the console now, the speed is fixed (forward/backward 0.3 m/s, left/right 0.2 rad/s)
            "userid": 15938             # 格式為int，下命令者的userid，必填
                                        # int, userid of the person who sends the command, required
          }

r = requests.post(url, data=json.dumps(payload))

# 回傳的字串
# Print the raw response text
print(r.text)

# 如果POST的JSON格式沒有錯誤，其指令回傳為JSON資料格式
# 若不是，則上面的輸入格式有誤
# If the POSTed JSON is valid, the response is in JSON format.
# If not, the input above is wrong.
try:
    json_data = r.json()

    '''
    回傳資料格式 / Response format
    {
        'result':'success',          # 'success': 命令已被接受 / the command is accepted
                                     # 'fail':    命令沒有執行 / the command is not executed

        'value': 1                   # 成功為1，失敗為原因字串 / 1 on success, the reason (string) on failure
                                     #   "robot_name not found", "direction not found", "userid not found"
                                     #       => 缺少該參數 / the parameter is missing
                                     #   "robot_name format error", "direction format error", "userid format error"
                                     #       => 參數格式錯誤 / the parameter is invalid
                                     #   "robot not found"       => 找不到對應的機器人 / the robot is not found
                                     #   "robot is disconnected" => 機器人離線 / the robot is disconnected
                                     #   "mission manager is not running" => 任務管理未啟動 / Mission Manager is not started
                                     #   "command too frequent"  => 距離上一個命令不到0.2秒 / less than 0.2 s after the previous command
        }
    '''

    result = json_data['result']
    print("result=", result)
    print("----------")

    value = json_data['value']
    print("value=", value)
    print("----------")


except:
    print("The POST JSON format has error!")
