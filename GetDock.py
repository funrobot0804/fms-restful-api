import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

# 取得充電站資訊
# Get the charging docks
url = "http://127.0.0.1:6600"+"/get_dock"
payload = {
            "option":"all",   # "all"  - 回傳 '全部' 的充電站 (目前只支援 "all")
                              # "all"  - return all docks (only "all" is supported now)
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

        'value':{'dock':
                 [
                     ["dock_0",-6.16,6.8,-0.0,"1F"],
                     ["dock_1",-2.10,3.5,1.57,"1F"]
                 ]
                }
        }
    '''

    result = json_data['result']
    print("result=", result)
    print("----------")

    print("dock ==> ")
    print("----------")

    dock_list = json_data['value']['dock']
    for dock in dock_list:
        print("dock name="   , dock[0]) # 格式為字串(str) / str
        print("dock x="      , dock[1]) # 格式為float，地圖座標，單位為m / float, map coordinate, unit: m
        print("dock y="      , dock[2]) # 格式為float，地圖座標，單位為m / float, map coordinate, unit: m
        print("dock a="      , dock[3]) # 格式為float，地圖座標，單位為rad (deg*PI/180) / float, map coordinate, unit: rad (deg*PI/180)
        print("dock floor="  , dock[4]) # 格式為str / str
        print("==========")


except:
    print("The POST JSON format has error!")
