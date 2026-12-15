import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

# 取得機器人UV燈的壽命
# Get the UV lamp life of a robot
url = "http://127.0.0.1:6600"+"/get_lamplife"
payload = {
            "robot_name":"msi_a",   # "robot_name" - 回傳 '給定名稱' 的機器人的UV燈壽命
                                    # "robot_name" - return the UV lamp life of the robot with this name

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

        'value':'55%'                # 格式為str；找不到機器時為 '0%'
                                     # 注意: 目前console固定回傳 '55%'，並非實際量測值
                                     # str; '0%' when the robot is not found
                                     # Note: the console currently always returns '55%', not a measured value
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
