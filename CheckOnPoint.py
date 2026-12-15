import requests
import json

# 檢查AMR是否在指定的目的地或充電站的範圍內
# Check whether the AMR is within range of the given target or dock
url = "http://127.0.0.1:6600" + "/check_on_point"
payload = {
            "robot_name": "msi_a",         # AMR 名稱
                                           # AMR name

            "name": "dock_0",              # 點位名稱（Target 或 Dock 的名稱）
                                           # point name (name of a target or a dock)

            "type": "dock",                # "target" - 目標點位 / target point
                                           # "dock"   - 充電站 / charging dock

            "range": 0.2,                  # 判斷距離閾值，單位：公尺(m)
                                           # 參考點與點位的直線距離 <= range 時回傳 True
                                           # distance threshold, unit: m
                                           # returns True when the straight-line distance between the reference point and the point <= range

            "offset": -0.4                 # 可選，預設 0.0
                                           # 將計算用的參考點沿 AMR 的正面方向（X 軸）偏移
                                           # 單位：公尺(m)
                                           # 正值 → 往 AMR 前方移動
                                           # 負值 → 往 AMR 後方移動
                                           # 範例：offset = status.center2front
                                           #        → 參考點移至 AMR 前端中心
                                           #
                                           # optional, default 0.0
                                           # shifts the reference point along the forward direction (X axis) of the AMR
                                           # unit: m
                                           # positive → towards the front of the AMR
                                           # negative → towards the back of the AMR
                                           # e.g. offset = status.center2front
                                           #       → the reference point is moved to the front center of the AMR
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
        'result': 'success',   # 'success' 代表console端沒錯誤，'fail' 代表console端可能有錯誤
                               # 'fail' 時 'value' 為錯誤訊息字串：
                               #   'robot not found' - 找不到指定的 AMR
                               #   'point not found' - 找不到指定的點位名稱
                               # 'success' => no error on the console side, 'fail' => there may be an error on the console side
                               # When 'fail', 'value' is an error message string:
                               #   'robot not found' - the given AMR is not found
                               #   'point not found' - the given point name is not found

        'value': True          # True  - 參考點在點位的指定範圍內（且同一樓層）
                               # False - 參考點不在點位的指定範圍內，或不同樓層
                               # 參考點 = AMR 中心點 + offset 沿 AMR 正面方向偏移
                               # True  - the reference point is within range of the point (and on the same floor)
                               # False - the reference point is out of range, or on a different floor
                               # reference point = AMR center + offset along the forward direction of the AMR
    }
    '''

    result = json_data['result']
    print("result=", result)
    print("----------")

    if result == 'success':
        on_point = json_data['value']
        print("on_point=", on_point)   # True 或 False / True or False
    else:
        error_msg = json_data['value']
        print("error=", error_msg)

except:
    print("The POST JSON format has error!")
