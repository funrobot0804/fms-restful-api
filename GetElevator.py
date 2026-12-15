import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading

# 取得電梯資訊
# Get the elevators
url = "http://127.0.0.1:6600"+"/get_elevator"
payload = {}
r = requests.post(url, data=json.dumps(payload))

#print(r.text)

'''
回傳資料格式 / Response format
{
    'result':'success',          # 'success'代表console端沒錯誤，若console端發生錯誤則會回傳純文字'fail'(非JSON)
                                 # 'success' => no error on the console side; on a console error the plain text 'fail' (not JSON) is returned

    'value': {'elevator': [
               ["Elevator_D1", ['B1', '1F', '2F', '3F', '5F', '6F', '7F', '8F']],
               ["Elevator_D2", ['B1', '1F', '2F', '3F', '5F', '6F', '7F', '8F']]    ],

               # [電梯名稱, 可到達的樓層list] / [elevator name, list of floors]

              'num': 2   # 電梯數量 / number of elevators
             }

             # 派車版本不支援時，'value' 為字串 "TaskManager not support (version<=1.0)"
             # If the dispatch version does not support it, 'value' is the string "TaskManager not support (version<=1.0)"
}
'''

json_data = r.json()
print("json_data['value']=")
print(json_data['value'])

#print(json_data['value']['elevator'][0][0])
#print(json_data['value']['elevator'][1][0])
