import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

#透過此API，強制指定的機器人關閉UV燈
#Force the given robot to turn off its UV lamp

url = "http://127.0.0.1:6600"+"/turnoff_uvc"
payload = {
            "robot_name": "msi_a",            # 格式為str，指定要關閉UV燈的機器名稱
                                              # str, name of the robot whose UV lamp is turned off
          }
r = requests.post(url, data=json.dumps(payload))
time.sleep(2.0)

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
        'result':'success',          # 'success': 代表命令成功 / the command succeeded
                                     # 'robot not found': 找不到對應的機器人 / the robot is not found

        'value': 1                   # 格式為int，成功為1，失敗為0 / int, 1 on success, 0 on failure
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
