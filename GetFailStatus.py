import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

# 取得AGV的異常狀態 (卡住、斷線、錯誤重試次數)
# Get the failure status of the AGVs (stuck, disconnected, error retry count)
url = "http://127.0.0.1:6600"+"/get_fail_status"
payload = {
            "option":"all",   # "name" - 回傳 '給定名稱' 的AGV狀態
                              # "all"  - 回傳 '全部' 的AGV狀態
                              # "name" - return the status of the AGV with the given name
                              # "all"  - return the status of all AGVs

            "agv_name": "msi_a" # 如果option是"all"，則忽略此項目；是"name"，則選擇給定的AGV name
                                # ignored if option is "all"; if option is "name", the AGV with this name is chosen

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
        'result':'success',          # 'success'代表console端沒錯誤，若console端發生錯誤則會回傳純文字'fail'(非JSON)
                                     # 'success' => no error on the console side; on a console error the plain text 'fail' (not JSON) is returned

        'value':{'agv':
                 [
                     ["msi_a", 0, 0, 0, 1700000000.0]
                 ]
                }
        }
    '''

    result = json_data['result']
    print("result=", result)
    print("----------")

    print("agv ==> ")
    print("----------")

    agv_list = json_data['value']['agv']
    for agv in agv_list:
        print("agv name="                    , agv[0])  # 格式為字串(str) / str
        print("agv is stuck="                , agv[1])  # 格式為int，0跟1, 是否卡住 / int, 0 or 1, whether the AGV is stuck
        print("agv is wifi disconnet="       , agv[2])  # 格式為int，0跟1, 是否斷線 / int, 0 or 1, whether the AGV is disconnected
        print("agv error retry count="       , agv[3])  # 格式為int，任務失敗重試的次數 / int, number of mission failure retries
        # agv[4]: 格式為float，console回傳當下的時間(UTC epoch秒) / float, console time when replying (UTC epoch seconds)
        print("==========")


except:
    print("The POST JSON format has error!")
