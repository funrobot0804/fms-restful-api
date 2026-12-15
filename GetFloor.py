import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

# 取得樓層與對應的地圖
# Get the floors and their maps
url = "http://127.0.0.1:6600"+"/get_floor"
payload = {}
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

        'value':{
                    "1F":"map_1F",   # 回傳 "樓層名稱":"對應的地圖名稱"
                    "2F":"map_2F",   # returns "floor name":"map name"
                    "3F":"map_3F",
                }
        }

    '''

    result = json_data['result']
    print("result=", result)
    print("----------")

    floor_dict = json_data['value']

    for key in floor_dict:
        print("floor:'{fl}' - map:'{m}' ".format(fl=key, m=floor_dict[key]))


except:
    print("The POST JSON format has error!")
