import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

# 取得機器人剩下的工作時間
# Get the remaining working time of a robot
# 只有任務排程會設定此時間，透過 /set_mission 派的任務不會更新它 (通常會得到 0)
# Only scheduled missions set this time; missions sent by /set_mission do not update it (usually 0)
url = "http://127.0.0.1:6600"+"/get_workingtime"
payload = {
            "robot_name":"msi_a",   # "robot_name" - 回傳 '給定名稱' 的機器人剩下工作時間
                                    # "robot_name" - return the remaining working time of the robot with this name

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
        'result':'success',          # 'success' => 找到機器 / the robot is found
                                     # 'fail'    => 找不到機器 / the robot is not found

        'value':600                  # 格式為int，單位為秒；找不到機器時為 0
                                     # int, unit: seconds; 0 when the robot is not found
        }
    '''

    result = json_data['result']
    print("result=", result)
    print("----------")

    value = json_data['value']
    print("value ==> ", value)
    print("----------")




except:
    print("The POST JSON format has error!")
