import requests
import json
import sys

import zlib
import numpy as np
from base64 import b64encode

import time
import threading
import random

# 根據交通管理設定，有時候派遣系統會自動計算產生軌跡，透過此API，只可將'手動規劃'的軌跡抓出來
# Depending on the traffic settings, the dispatch system may generate rails automatically;
# this API only returns the 'manually planned' rails

url = "http://127.0.0.1:6600"+"/get_rail"
payload = {
            "option":"all",   # "all"  - 回傳 '全部' 的軌跡(鐵軌) (目前只支援 "all")
                              # "all"  - return all rails (only "all" is supported now)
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

        'value':{'rail':
                 [
                     ["T1",[-4.74,6.48],[-10.66,21.06],507,"1F",[[-4.72,6.48],[-4.71,6.48]...]],
                     ["T2",[-22.22,20.42],[-19.58,28.58],666,"1F",[[-22.22,20.42],[-22.20,20.42]...]]
                 ]
                }
        }
    '''

    result = json_data['result']
    #print("result=", result)
    print("----------")

    print("rail ==> ")
    print("----------")

    rail_list = json_data['value']['rail']
    for rail in rail_list:
        print("rail name="   , rail[0]) # 格式為字串(str) / str
        print("rail start="  , rail[1][0], ",", rail[1][1]) # 格式為float，地圖座標，單位為m / float, map coordinate, unit: m
        print("rail end="    , rail[2][0], ",", rail[2][1]) # 格式為float，地圖座標，單位為m / float, map coordinate, unit: m
        print("rail length=" , rail[3]) # 格式為int，軌跡上的點數 / int, number of points on the rail
        print("rail floor="  , rail[4]) # 格式為str / str

        if (rail[0] == "track_1_reverse") or (rail[0] == "track_1"):
            print("rail path="   , rail[5]) # 格式為list, [[x0, y0],[x1, y1]...[x99,y99]...] / list
            np.array(rail[5]).tofile(f"rail_{rail[0]}.raw")



        print("==========")


except:
    print("The POST JSON format has error!")
