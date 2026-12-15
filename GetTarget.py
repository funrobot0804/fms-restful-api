import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

# 取得目的地資訊
# Get the targets
url = "http://127.0.0.1:6600"+"/get_target"
payload = {
            "option":"all",   # "all"  - 回傳 '全部' 的目的地 (目前只支援 "all")
                              # "all"  - return all targets (only "all" is supported now)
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

        'value':{'target':
                 [
                     ["N435-2",-4.82,23.44,1.58,"1F"],
                     ["N435-1",2.68,23.66,1.6,"1F"],
                     ["N100",-19.08,28.7,-3.14,"1F"],
                     ["N610",-22.24,20.48,0.0,"1F"],
                     ["N300",-10.12,16.84,1.53,"1F"]
                 ]
                }
        }
    '''

    result = json_data['result']
    print("result=", result)
    print("----------")

    print("target ==> ")
    print("----------")

    target_list = json_data['value']['target']
    for target in target_list:
        print("target name="   , target[0]) # 格式為字串(str) / str
        print("target x="      , target[1]) # 格式為float，地圖座標，單位為m / float, map coordinate, unit: m
        print("target y="      , target[2]) # 格式為float，地圖座標，單位為m / float, map coordinate, unit: m
        print("target a="      , target[3]) # 格式為float，地圖座標，單位為rad (deg*PI/180) / float, map coordinate, unit: rad (deg*PI/180)
        print("target floor="  , target[4]) # 格式為str / str
        print("==========")


except:
    print("The POST JSON format has error!")
