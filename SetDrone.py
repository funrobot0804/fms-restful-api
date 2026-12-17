import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

# 新增、更新或刪除console地圖上顯示的drone物件
# Add, update or delete a drone object shown on the console map
url = "http://127.0.0.1:6600"+"/set_drone"
payload = { "act":"None",            # "None" -> 新增, 更新 / add or update
                                     # "Del" ->  將drone刪除 (不分大小寫) / delete the drone (case-insensitive)
            "x": 0.0,                # 格式為float，地圖座標，單位為m / float, map coordinate, unit: m
            "y": 0.0,                # 格式為float，地圖座標，單位為m / float, map coordinate, unit: m
            "a": -1.57,              # 格式為float，單位為rad，可省略(預設0.0) / float, unit: rad, optional (default 0.0)
            "battery": 81,           # 電量 / battery level
            "id": "A2"               # drone的ID, 不同的ID會再新增1個drone的物件
                                     # drone ID; a different ID adds another drone object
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
        'result':'success',          # 'success' => 已收到並排入處理，不代表地圖上已更新 (例如console沒有選取機器時會略過新增、更新)
                                     #              received and queued, it does not mean the map is updated
                                     #              (e.g. add / update is skipped when no robot is selected on the console)
                                     # 'fail'    => POST的內容不是合法JSON / the POST body is not valid JSON

        'value': 'success'           # 'success' 或錯誤訊息 "Cannot parse JSON, the format is wrong!"
                                     # 'success' or the error message "Cannot parse JSON, the format is wrong!"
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
