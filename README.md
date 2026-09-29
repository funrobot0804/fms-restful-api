# FMS RESTful API Documentation

本文件說明 FMS (Fleet Management System) 提供的所有 RESTful API 操作方式，供開發者與 AI Agent 參考使用。

- **Base URL**: `http://127.0.0.1:6600` (請依實際 FMS console 所在位置更換 IP)
- **通訊方式**: 所有 API 皆為 `HTTP POST`，Body 為 JSON 格式
- **回傳格式**: JSON，基本格式為 `{ "result": "success" | "fail", "value": ... }`
  - `result`: `"success"` 代表 console 端沒錯誤，`"fail"` 代表 console 端可能有錯誤
  - `value`: 依各 API 而異，可能是數字、字串、陣列或物件

**Python 呼叫範例（通用模式）**:

```python
import requests
import json

url = "http://127.0.0.1:6600" + "/get_floor"
payload = {}
r = requests.post(url, data=json.dumps(payload))
print(r.text)
json_data = r.json()   # 若 POST 的 JSON 格式錯誤，回傳將不是 JSON
```

---

## 目錄

- [任務派發 API (set_mission)](#1-任務派發-api)
  - [set_mission 參數](#post-set_mission)
  - [task_arr 指令總表](#task_arr-指令總表)
    - [導航移動類](#導航移動類)
    - [停靠/充電類](#停靠充電類)
    - [地圖/定位類](#地圖定位類)
    - [感測器設定類](#感測器設定類)
    - [I/O 與 Modbus 類](#io-與-modbus-類)
    - [等待類](#等待類)
    - [其他動作類](#其他動作類)
- [任務查詢/控制 API](#2-任務查詢控制-api)
- [AGV/地圖資訊查詢 API](#3-agv地圖資訊查詢-api)
- [遠端控制 API](#4-遠端控制-api)
- [其他 API](#5-其他-api)
- [MCS 物料搬運範例](#6-mcs-material-control-system-說明文件)

---

# 1. 任務派發 API

## POST `/set_mission`

派發一個完整任務給 AGV/AMR。一個任務 (`task_arr`) 可包含多個動作指令，依序執行。

### 請求參數

```json
{
    "start_time": 1699200000.0,     // float，任務開始時間（UTC epoch 秒數），通常填 time.time()
    "using_time": 300.0,            // float，任務欲使用的秒數
    "userid": 15938,                // int，下命令者的 userid
    "robot_type": 0,                // int，欲使用的 robot type (垃圾車、送餐車、送衣服車...)
    "robot_mode": [0, 0, 0],        // list[int]，0 => off, 1 => on
                                    //   順序: [上UV燈, 下UV燈, 吸塵器]
    "robot_name": "msi_alpha",      // str，指定機器名稱；有指定就只會挑選該名稱的機器
    "group": -1,                    // int，任務所屬群組編號 (選填)
                                    //   -1  => 不屬於任何群組 (預設值)
                                    //   0,1,2,... => 群組編號；當 AGV 電量不足時，
                                    //   console 會等該群組內所有任務完成後才讓 AGV 去充電，
                                    //   避免中途打斷同批次任務
    "task_arr": [                   // list，任務指令陣列（見下方指令總表）
        ["MoveTo", [-19.1, 28.48, -3.14, "1F"]],
        ["MoveTo", ["N100", "1F"]],
        ["FollowRail", ["rail_No.345", 0, 700, "1F"]],
        ["ButtonWait", 0, 20]
    ]
}
```

### 回傳格式

```json
{
    "result": "success",            // "success" => 任務新增成功, "fail" => 任務新增失敗
    "value": 3                      // int 0,1,2,3... => 指派成功的 task id
                                    // str "xxxxx" => 無法指派的原因:
                                    //   "task array type error"     => task_arr 格式有誤
                                    //   "task array empty"          => task_arr 是空的
                                    //   "task start time in past"   => 指派時間在過去
                                    //   "taskManager loop dead lock"=> console task manager 當掉
                                    //   "robot error"               => AGV 有錯誤無法指派
                                    //   "reserver overlap"          => 任務時間與其他任務重疊
                                    //   "no robot"                  => 無空閒 AGV 可指派
}
```

---

## task_arr 指令總表

### 導航移動類

#### `MoveTo` — 前往目的地（自由導航）

指定前往目的地，可使用「座標點」或「目的地名稱」。

```json
["MoveTo", [x, y, a, floor]]        // x(float, m), y(float, m), a(float, rad), floor(str)
["MoveTo", [target_name, floor]]    // target_name(str), floor(str)
```

範例: `["MoveTo",[-19.1,28.48,-3.14,"1F"]]`, `["MoveTo",["N100","1F"]]`

#### `MoveTo_TrafficNetwork` — 依交通網路前往目的地

```json
["MoveTo_TrafficNetwork", [目的地名稱, 目的地所在樓層], 行走方式]
["MoveTo_TrafficNetwork", [目的地名稱, 目的地所在樓層]]          // 不帶行走方式
```

行走方式: `"Path"` (公車模式，會繞障礙物) 或 `"Rail"` (火車模式，不繞障礙物)。

範例: `["MoveTo_TrafficNetwork",["origin","sharp_city@1F"],"Rail"]`

#### `MoveTo_AlongRailSingle` — 沿單一軌道前往目的地

```json
["MoveTo_AlongRailSingle", [目的地名稱, 目的地所在樓層, rail_name]]
["MoveTo_AlongRailSingle", [目的地名稱, 目的地所在樓層, rail_name], "Path"|"Rail"]
```

範例: `["MoveTo_AlongRailSingle",["origin","sharp_city@1F","track_1"],"Rail"]`

#### `FollowRail` — 火車模式（沿軌跡走，不繞障礙物）

```json
["FollowRail", [rail_name, rail_startpos_index, rail_endpos_index, floor]]
```

- `rail_name`: str，欲使用的 rail 名稱
- `rail_startpos_index`: int，rail 起始位置 index (0 為起點，終點為長度-1)
- `rail_endpos_index`: int，rail 終點 index
- `floor`: str，rail 所在樓層

範例: `["FollowRail",["rail_No.345",0,700,"1F"]]`

#### `FollowRailBackward` — 火車模式倒車

與 `FollowRail` 相同格式，但倒著走。

```json
["FollowRailBackward", [rail_name, rail_startpos_index, rail_endpos_index, floor]]
```

#### `FollowPath` — 公車模式（沿軌跡走，會繞過障礙物）

```json
["FollowPath", [rail_name, rail_startpos_index, rail_endpos_index, floor]]
```

#### `FollowMe` — 跟隨使用者

```json
["FollowMe", user_id]               // user_id: int
```

#### `MoveForward` / `MoveBackward` — 直線前進/後退

```json
["MoveForward", [distance]]         // distance: float, 單位 m
["MoveBackward", [distance]]
```

#### `TurnTheta` — 原地旋轉

```json
["TurnTheta", [theta]]              // theta: float, -pi < theta <= pi (rad)
```

#### `TakeElevator` — 搭電梯

```json
["TakeElevator", [0, "3F"]]         // 從當前樓層搭電梯到指定樓層
```

詳細說明請見 `document/Take the elevator.pdf`。

---

### 停靠/充電類

#### `DockTo` — 停靠充電站（回家充電）

```json
["DockTo", [x, y, a, floor]]        // 以座標指定充電站
["DockTo", [dock_name, floor]]      // 以名稱指定充電站
```

範例: `["DockTo",["dock_0","1F"]]`

#### `DockTo_Leave` — 離開充電站

```json
["DockTo_Leave", [toward_direction, distance]]
["DockTo_Leave"]                    // 預設 "Front"，距離由 AMR 自行決定
```

- `toward_direction`: `"Front"` 向前走離開 / `"Back"` 向後走離開
- `distance`: float，離開的距離 (m)

#### `PatternDockTo` — 根據辨識板停靠

```json
["PatternDockTo",
    [type, direction, ID, search_distance, stop_distance, accuracy],
    [rack_length, rack_width, rack_height, rack_distance_inside_pattern2front]   // 選填
]
```

- `type`: str，Pattern 種類（藏在 QR code 裡）: `"Dock"`, `"Front"`, `"Back"`, `"Left"`, `"Right"`, `"Side"`, `"Center"`
- `direction`: str，使用 AMR 前面或後面停靠: `"Front"`, `"Back"`
- `ID`: int，Pattern 攜帶的號碼，`0` = 不指定, `1~255` = 合理 ID
- `search_distance`: float (m)，距離 Pattern 多遠開始搜尋，範圍 0.0~3.5
- `stop_distance`: float (m)，最前端/最後端距離 Pattern 多遠停下，範圍 0.0~2.5
- `accuracy`: float (m)，停下時允許誤差，範圍 0.0~0.2
- 第二個陣列（選填）: 貨架尺寸 `rack_length`, `rack_width`, `rack_height`, `rack_distance_inside_pattern2front`，單位皆為 m

範例: `["PatternDockTo",["Center","Front",0,0.6,0.2,0.1]]`
範例: `["PatternDockTo",["Center","Front",0,0.6,0.2,0.1],[0.88,0.88,0.6,0.83]]`

#### `PatternDockTo_LeaveCenter` — 離開停靠的中央辨識板

```json
["PatternDockTo_LeaveCenter", [distance, is_avoid]]
```

- `distance`: float (m)，遠離 Pattern 的距離；< 0.0 使用預設值
- `is_avoid`: int，遇障礙物是否閃避，`0` 否 / `1` 是

#### `PatternDetectQR` — 偵測指定 QR Code

辨識通過則繼續下面的 Step。

```json
["PatternDetectQR", ["C", 48], -1.0]
```

- `["C", 48]`: 欲偵測的 QR Code，格式可為 char 或 int
- 第三參數: Timeout，float，`-1.0` 表示無限等待

---

### 地圖/定位類

```json
["LoadMap",  [map_folder_name]]     // 載入地圖，map_folder_name: str
["SaveMap",  [map_folder_name]]     // 儲存地圖，map_folder_name: str
["Relocate", [x, y, angle]]         // 重新定位，x,y: float(m), angle: float(rad)
["Relocate", []]                    // 空陣列 = 自動重新定位
```

#### `ChangeVirtualWall` — 切換虛擬牆地圖

```json
["ChangeVirtualWall", virtual_wall_map_index]    // int
```

---

### 感測器設定類

#### `ChangeSize` / `RestoreSize` — 變更/還原機器尺寸

```json
["ChangeSize", length, width, height, bottom_height, center_to_front]   // 皆為 float, 單位 m
["RestoreSize"]
```

#### `AddLaserIgnore` / `ClearLaserIgnore` — Laser 遮蔽區域

```json
["AddLaserIgnore", laser_device_id, [min_rad, max_rad]]   // device_id: int, 角度單位 rad
["ClearLaserIgnore"]
```

#### `AddCameraIgnore` / `ClearCameraIgnore` — Camera 遮蔽區域

```json
["AddCameraIgnore", camera_device_id, [min_rad, max_rad], direction]
                                                    // direction: str, 例如 "LR"
["ClearCameraIgnore"]
```

#### `DistanceDetectForward` — 偵測前方距離空間是否足夠

```json
["DistanceDetectForward", distance, tolerance, timeout]
```

- `distance`: float (m)，欲偵測的前方距離
- `tolerance`: float (m)，允許誤差
- `timeout`: float (sec)，< 0 表示沒有 timeout

範例: `["DistanceDetectForward", 1.0, 0.1, 10.0]`

---

### I/O 與 Modbus 類

#### `ExtOutputSet` / `ExtOutputSetMuti` — 輸出外部訊號

```json
["ExtOutputSet",     pin_index, signal]                 // 單一 pin
["ExtOutputSetMuti", [pin_index...], [signal...]]       // 多 pin
```

- `pin_index`: int，Output pin 腳編號
- `signal`: int，`1` = High, `0` = Low

範例: `["ExtOutputSetMuti",[0,1,2,3],[0,1,1,0]]`

#### `ExtInputWait` / `ExtInputWaitMuti` — 等待外部訊號輸入

```json
["ExtInputWait",     pin_index, signal, timeout]
["ExtInputWaitMuti", [pin_index...], [signal...], timeout]
```

- `signal`: int，等待的訊號值 `1` = High, `0` = Low
- `timeout`: float，單位秒；`-1.0` 表示永久等待

範例: `["ExtInputWaitMuti",[0,1],[0,1],-1.0]`

#### `SetModbus` — 寫入 TCP Modbus（單次）

```json
["SetModbus", [ip, port], [slave_id, register_type], [start_addr, count, value]]
```

- `register_type`: `"HOLD_REG"` (Holding Register) 或 `"COIL"` (Coil)
- `value`: int 或 int list，如 `900` 或 `[10,30,600,55]`

範例: `["SetModbus",["172.16.49.250",502],[1,"HOLD_REG"],[0,1,900]]`

#### `SetModbusDoubleCheck` — 寫入 TCP Modbus 並確認寫入成功

```json
["SetModbusDoubleCheck", [ip, port], [slave_id, register_type], [start_addr, count, value], timeout]
```

- 寫入後持續讀回檢查直到數值符合或 timeout
- `timeout`: float (sec)，`-1.0` 表示永久等待
- **寄存器地址採 N-1 換算**: 例如操作 `#40002` 時 `start_addr` 填 `1`

範例: `["SetModbusDoubleCheck",["modbus_a_server",502],[1,"HOLD_REG"],[1,1,1],-1.0]`

#### `WaitModbusSingleEqual` — 等待 Modbus 數值等於目標值

持續讀取直到符合預期值才繼續後續任務。

```json
["WaitModbusSingleEqual", [ip, port], [slave_id, register_type], [addr, expect_value], timeout]
```

- `register_type`: `"HOLD_REG"`, `"INPUT_REG"`, `"DISC_INPUT"`, `"COIL"`
- `addr`: 同樣採 N-1 換算（`#40004` → `3`）

範例: `["WaitModbusSingleEqual",["172.16.49.250",502],[1,"COIL"],[0,1],-1.0]`

---

### 等待類

#### `ButtonWait` — 等待按鈕按下

```json
["ButtonWait", button_index, timeout]   // button_index: int, timeout: int(秒)
```

#### `TimeWait` — 等待指定秒數

```json
["TimeWait", seconds]                   // float
```

#### `TimeWaitClock` — 等待到指定時刻

```json
["TimeWaitClock", "HH:MM:SS"]           // 例如 "09:40:00"
```

#### `TimeWaitEpoch` — 等待到指定 epoch 時間

```json
["TimeWaitEpoch", epoch_time]           // float, UTC epoch 秒數
```

---

### 其他動作類

#### `PlaySound` — 播放音效

```json
["PlaySound", [music_filename, play_times, wait_next_n_behavior_to_stop]]
["PlaySound", [[file1, file2, file3], play_times, wait_next_n_behavior_to_stop]]
```

- `music_filename`: str，音樂檔案路徑，如 `"/data/wav/bullfrog.mp3"`；或 str list 連續播放
- `play_times`: int，重複播放次數
- `wait_next_n_behavior_to_stop`: int，在下 n 個任務停止時停止播放

#### `MissionScript` — 執行預設的 Mission Script

將 Mission Script 還原成原本的 task array 執行。

```json
["MissionScript", "script_name"]
["MissionScript", "script_name", "source"]
["MissionScript", "script_name", "source", ["-c", "5"]]
```

- `script_name`: str，Mission Script 名稱
- `source`: str，從哪裡取得 script
  - `"FMS"`: 從 FMS 取得，FMS 會將 script 還原成各 Step
  - `"UPLOADED"`: 從上傳至 AMR 的 script 群取得
  - `"EXTRA"`: 從 EXTRA 內建資料夾取得
- 第三參數 (選填): list of str，傳給 script 的 ARGV 參數

範例:
```json
["MissionScript", "A12"],
["MissionScript", "A123", "FMS"],
["MissionScript", "B50", "UPLOADED"],
["MissionScript", "LiftUp", "EXTRA"],
["MissionScript", "LiftDown", "EXTRA", ["-c", "5"]]
```

---

# 2. 任務查詢/控制 API

## POST `/get_mission` — 查詢任務

```json
{
    "category": "all",      // "unfinish" => 進行中或預備中的 task
                            // "finish"   => 已完成或未完成但被推到紀錄區的 task
                            // "all"      => 全部 task
    "task_id": -1           // -1 => 回傳全部; 0,1,2,... => 回傳指定 id 的 task
}
```

> 注意：使用**負數** task_id 時請注意讀取順序。

### 回傳格式

```json
{
    "result": "success",
    "value": {
        "unfinish": [
            ["3", "2/2", "Simulator_104", "1592209639", "60 sec",
             "[15938,1592209639]", "[-1,-1.0]", "0", "[0 0 0]",
             "[[-19.1, 28.48, -3.14, '1F'], [-5.04, 3.66, -0.0, '1F']]",
             "none", "1F", "50", "3", "1"]
        ]
    }
}
```

每個 task 回傳 list 各欄位索引：

| index | 欄位 | 說明 |
|-------|------|------|
| [0] | mission index | 任務編號 (str) |
| [1] | task step | 當前執行步驟/總步驟數 (str) |
| [2] | AGV name | 被指派的 AGV 名稱 (str) |
| [3] | start time | 任務開始時間 UTC timestamp (str) |
| [4] | using time | 任務使用時間 (str) |
| [5] | booking id&time | [下命令者 userid, 下命令時間] (str) |
| [6] | cancel id&time | [取消者 userid, 取消時間] (str) |
| [7] | AGV type | AGV 類型 (str) |
| [8] | AGV mode | AGV 模式 [上UV燈,下UV燈,吸塵器] (str) |
| [9] | task array | 任務指令陣列 (str) |
| [10] | mission error | 錯誤訊息 (str) |
| [11] | start floor | 任務起始樓層 (str) |
| [12] | work time | 任務已執行時間(秒) (str) |
| [13] | work distance | 任務已行走距離 (str) |
| [14] | group | 任務群組編號，-1 = 不屬於任何群組 (str) |

`mission error` 可能字串：

| 錯誤字串 | 說明 |
|---------|------|
| `"none"` | 等待執行或執行中，未有錯誤 |
| `"no error"` | 正常結束，過程中無錯誤 |
| `"script error"` | 傳到 AGV 的 task python 腳本出錯（AGV python 安裝問題或 AI 報錯） |
| `"ai error"` | 可能有人透過另一個 console 操作機器人，或 AGV 被插上 Joystick 搶走控制權 |
| `"busy error"` | 機器正在忙，無法執行此任務 |
| `"already error"` | 之前的錯誤尚未解除（需 POST `/recover_error` 解除） |
| `"lowbattery error"` | 電量不足，無法執行此任務 |

## POST `/get_mission_statistics` — 任務統計

```json
{}
```

回傳格式同 `/get_mission`（無 `group` 欄位）。

## POST `/cancel_mission` — 依任務 id 取消任務

```json
{
    "taskindex": 5,         // int，欲取消的任務 id
    "userid": 15938         // int，取消者的 userid
}
```

## POST `/cancel_mission_by_robot` — 依機器名稱取消任務

```json
{
    "robot_name": "msi_simulator_b",
    "userid": 15938
}
```

## POST `/pause_mission_by_robot` — 暫停機器目前任務

```json
{
    "robot_name": "msi_simulator_b",
    "userid": 15938
}
```

## POST `/resume_mission_by_robot` — 恢復機器暫停的任務

```json
{
    "robot_name": "msi_simulator_b",
    "userid": 15938
}
```

## POST `/recover_error` — 解除機器錯誤狀態

```json
{
    "robot_name": "msi_beta"
}
```

---

# 3. AGV/地圖資訊查詢 API

## POST `/get_agv` — 查詢 AGV 狀態

```json
{
    "option": "all",            // "name" => 回傳給定名稱的 AGV 狀態
                                // "all"  => 回傳全部 AGV 狀態
    "agv_name": "xxxx"          // option 為 "name" 時使用；"all" 時忽略
}
```

### 回傳格式

```json
{
    "result": "success",
    "value": {
        "agv": [
            ["Simulator_104", -19.082, 28.441, -1.134, "1F", 80, "running",
             26, 3, 0, 3, "end,standby", 1, "172.16.114.141", 935488, 5, 0]
        ]
    }
}
```

每台 AGV list 欄位索引：

| index | 欄位 | 說明 |
|-------|------|------|
| [0] | name | AGV 名稱 (str) |
| [1] | x | x 座標 (float, m) |
| [2] | y | y 座標 (float, m) |
| [3] | a | 角度 (float, rad) |
| [4] | floor | 所在樓層 (str) |
| [5] | power | 電量 (int) |
| [6] | task status | `"standby"` / `"running"` / `"error"` (str) |
| [7] | volts | 電壓 (int) |
| [8] | ai_status | AI 狀態碼 (int，詳見 AI 狀態代碼表) |
| [9] | ai_error | AI 錯誤碼 (int) |
| [10] | ai_info | AI 資訊碼 (int) |
| [11] | ai_name | AI 名稱 (str) |
| [12] | charging | 是否充電中 0/1 (int) |
| [13] | ip addr | IP 位址 (str) |
| [14] | work time | 工作時間 (int, 秒) |
| [15] | work distance | 行走距離 (int, m) |
| [16] | is UV work | UVC 是否工作中 0/1 (int) |

## POST `/get_target` — 查詢目標點 (Target)

```json
{ "option": "all" }     // "all" => 全部, "name" => 給定名稱
```

回傳 `value.target`: `[["N100", x, y, a, floor], ...]` — 名稱、x(float,m)、y、 a(float,rad)、樓層。

## POST `/get_dock` — 查詢充電站 (Dock)

```json
{ "option": "all" }
```

回傳 `value.dock`: `[["dock_0", x, y, a, floor], ...]`，欄位同上。

## POST `/get_rail` — 查詢手動規劃軌跡

只回傳**手動規劃**的軌跡（不含派遣系統自動產生的）。

```json
{ "option": "all" }
```

回傳 `value.rail`: `[["T1", [start_x,start_y], [end_x,end_y], length, floor, path], ...]`

- `path`: `[[x0,y0],[x1,y1],...]`，軌跡點序列

## POST `/get_rail_traffic` — 查詢所有軌跡（含自動產生）

回傳**所有**軌跡（含交通管理設定自動計算產生的）。格式同 `/get_rail`，但不含 `path` 欄位。

```json
{ "option": "all" }
```

## POST `/get_pathplan` — 查詢機器目前規劃路徑

```json
{ "robot_name": "msi_7" }       // 必須指定機器人名稱
```

回傳 `value`: `[[x0,y0],[x1,y1],...]` (list, m)；機器沒在動時回傳 `[]`；錯誤時回傳字串：
- `"TaskManager not support (version<=1.0)"` — 派車版本不支援
- `"Found no robot"` — 找不到機器人

## POST `/get_floor` — 查詢樓層/地圖對應

```json
{}
```

回傳 `value`: `{ "1F": "map_1F", "2F": "map_2F", ... }`

## POST `/get_elevator` — 查詢電梯資訊

```json
{}
```

回傳：

```json
{
    "result": "success",
    "value": {
        "elevator": [
            ["Elevator_D1", ["B1","1F","2F","3F","5F","6F","7F","8F"]],
            ["Elevator_D2", ["B1","1F","2F","3F","5F","6F","7F","8F"]]
        ],
        "num": 2
    }
}
```

## POST `/get_sound` — 查詢機器上的音效檔案

```json
{ "robot_name": "msi_7" }
```

回傳 `value`: `["load_success.mp3", "relocate_fail.mp3", ...]`；錯誤時回傳 `[]`。

## POST `/get_lamplife` — 查詢 UV 燈壽命

```json
{ "robot_name": "msi_simulator_D" }
```

回傳 `value`: `"55%"` (str)

## POST `/get_workingtime` — 查詢機器剩餘工作時間

```json
{ "robot_name": "msi_simulator_D" }
```

回傳 `value`: `600` (int, 秒)

## POST `/get_wifi_status` — 查詢 AGV WiFi 連線狀態

```json
{
    "option": "all",            // "name" => 指定 AGV, "all" => 全部
    "agv_name": "xxxx"          // option 為 "name" 時使用
}
```

回傳 `value`: `[["msi_sim1", 1, 0.0], ...]`

- [0] AGV 名稱 (str)
- [1] WiFi 狀態 (int): `1` = 連線中, `0` = 斷線中
- [2] 斷線持續時間 (float, 秒)

## POST `/check_on_point` — 檢查 AMR 是否在指定點位上

```json
{
    "robot_name": "msi_default",    // AMR 名稱
    "name": "dock_0",               // 點位名稱（Target 或 Dock 的名稱）
    "type": "dock",                 // "target" => 目標點位, "dock" => 充電站
    "range": 0.2,                   // 判斷距離閾值 (m)，參考點與點位直線距離 <= range 回傳 True
    "offset": -0.4                  // 選填，預設 0.0。參考點沿 AMR 正面方向(X軸)偏移 (m)
                                    // 正值 => 往 AMR 前方, 負值 => 往 AMR 後方
                                    // 範例: offset = status.center2front => 參考點移至 AMR 前端中心
}
```

回傳：

```json
{
    "result": "success",            // "fail" 時 value 為錯誤訊息:
                                    //   "robot not found"  => 找不到指定的 AMR
                                    //   "point not found"  => 找不到指定的點位名稱
    "value": true                   // true  => 參考點在點位指定範圍內（且同一樓層）
                                    // false => 不在範圍內或不同樓層
                                    // 參考點 = AMR 中心點 + offset 沿 AMR 正面方向偏移
}
```

---

# 4. 遠端控制 API

## POST `/remote_robot` — 遙控機器移動

```json
{
    "robot_name": "msi_simulator_",
    "direction": "forward",         // 前/後/左/右: "forward", "backward", "left", "right"
    "speed": 0.4
}
```

回傳 `result`:
- `"success"` => 命令成功
- `"robot_name format error"` => 輸入格式錯誤
- `"robot_name not found"` => 參數找不到
- `"robot not found"` => 找不到對應的機器人

`value`: int，`1` 成功，`0` 失敗。

## POST `/remote_push_button` — 遠端觸發機器按鈕

```json
{
    "robot_name": "msi_10",
    "userid": 15938
}
```

## POST `/turnoff_uvc` — 強制關閉 UV 燈

```json
{ "robot_name": "msi_simulator_b" }
```

回傳 `result`: `"success"` / `"robot not found"`；`value`: `1` 成功, `0` 失敗。

## POST `/set_drone` — 新增/更新/刪除 drone 物件

```json
{
    "act": "None",      // "None" => 新增/更新, "DEL" => 刪除 drone
    "x": 0.0,
    "y": 0.0,
    "battery": 81,
    "id": "A2"          // drone ID，不同 ID 會各自成為一個 drone 物件
}
```

回傳格式同 `/set_mission`。

---

# 5. 其他

## Map Extension Workflow

![Map Extension Workflow](document/map_extension.png)

地圖延伸導航流程：

1. 機器人在 **Map 1** 上導航至中繼 waypoint
2. 到達後觸發載入 **Map 2**
3. 載入後執行 **re-localization** 確定在新地圖上的位置
4. 定位完成後繼續前往 **Map 2** 上的目標點

## How to Use FMS RESTful API (Video)

[YouTube](https://www.youtube.com/watch?v=hHIqWNY6VT4)

## API 對應範例腳本

| Endpoint | 範例腳本 |
|----------|---------|
| `/set_mission` | `MoveTo.py`, `DockTo.py`, `FollowRail.py`, `MissionScript.py`, `SetModbus.py`, ... (各指令一支範例) |
| `/get_mission` | `GetMission.py` |
| `/get_mission_statistics` | `GetMissionStatistics.py` |
| `/cancel_mission` | `CancelMission.py` |
| `/cancel_mission_by_robot` | `CancelMissionByRobot.py` |
| `/pause_mission_by_robot` | `Pause.py` |
| `/resume_mission_by_robot` | `Resume.py` |
| `/recover_error` | `RecoverError.py` |
| `/check_on_point` | `CheckOnPoint.py` |
| `/get_agv` | `GetAGV.py` |
| `/get_target` | `GetTarget.py` |
| `/get_dock` | `GetDock.py` |
| `/get_rail` | `GetRail.py` |
| `/get_rail_traffic` | `GetRailTraffic.py` |
| `/get_pathplan` | `GetPathPlan.py` |
| `/get_floor` | `GetFloor.py` |
| `/get_elevator` | `GetElevator.py` |
| `/get_sound` | `GetSound.py` |
| `/get_lamplife` | `GetLamplife.py` |
| `/get_workingtime` | `GetWorktime.py` |
| `/get_wifi_status` | `GetWifiStatus.py` |
| `/remote_robot` | `RemoteRobot.py` |
| `/remote_push_button` | `RemotePushButton.py` |
| `/turnoff_uvc` | `TurnOffUvc.py` |
| `/set_drone` | `SetDrone.py` |

---

# 6. MCS (Material Control System) 說明文件 (AMR配合 roller 以及 modbus 通訊的範例)

本節說明如何透過 FMS Restful API 設定 AMR 的目標點，並透過 Modbus 與 I/O 指令完成自動化物料搬運任務。

![AMR 設備端通訊方法](document/投影片4.PNG)
![AMR 與 roller 之間的 IO控制接圖](document/投影片7.PNG)

## 6.1 導航與目標點設定

在建立地圖時，需預先在 FMS 系統中定義目標點名稱。設定完成後，即可透過 FMS Restful API 要求 AMR 前往該目標點。

* **搬運起點 (Start Station)**：目標點名稱設定為 `start`
* **搬運終點 (End Station)**：目標點名稱設定為 `end`

### 任務範例：前往 A 站點 (起點)

```
Mission_2A_station = [
    ["MoveTo_TrafficNetwork",["start","map_name"], "Rail"],   // 透過軌道 PP
    ["DockTo",["start-dock","map_name"]]                      // AMR 停靠 A-station
]
```

### 任務範例：前往 B 站點 (終點)

```
Mission_2B_station = [
    ["MoveTo_TrafficNetwork",["end","map_name"], "Rail"],     // 透過軌道 PP
    ["DockTo",["end-dock","map_name"]]                        // AMR 停靠 B-station
]
```

## 6.2 任務範例與交涉邏輯

### AMR 接收物品 (上貨流程)

當 AMR 到達 A 站點後，執行以下程序以接收貨物：

1. **到位通知**：對 `modbus_a_server` 的寄存器 `#40002` 寫入值 `1`，代表 AMR 已到位
2. **滾輪收貨**：執行 `ExtOutputSetMuti` 指令啟動 AMR 自體滾輪旋轉
3. **確認上貨**：透過 `ExtInputWaitMuti` 等待訊號，確認物料已進入 AMR (Magazine 上貨完成)
4. **停止收貨**：關閉輸出以停止滾輪，並對 `#40002` 寫入值 `2` 表示接收完成
5. **狀態歸零**：延遲 1 秒後將 `#40002` 狀態歸 `0`

```
Mission_A_station_Ship = [
    ["SetModbusDoubleCheck",["modbus_a_server",502],[1,"HOLD_REG"],[1,1,1],-1.0],   // 1: AMR到位 (#40002:1)
    ["ExtOutputSetMuti", [0,1,2,3], [1,1,0,0] ],                                    // 滾輪開始收貨
    ["ExtInputWaitMuti", [0,1], [0,1] , -1.0],                                      // 確認上貨完成 bit0:0 bit1:1
    ["ExtOutputSetMuti", [0,1,2,3], [0,0,0,0] ],                                    // 停止滾輪
    ["SetModbusDoubleCheck",["modbus_a_server",502],[1,"HOLD_REG"],[1,1,2],-1.0],   // 2: AMR接收完成 (#40002:2)
    ["TimeWait", 1.0 ],
    ["SetModbusDoubleCheck",["modbus_a_server",502],[1,"HOLD_REG"],[1,1,0],-1.0],   // 0: 狀態歸零 (#40002:0)
    ["ExtInputWaitMuti", [0,1], [0,1] , -1.0]                                       // 確認入口感應器狀態
]
```

### AMR 推送物品 (下貨流程)

當 AMR 到達 B 站點後，執行以下程序將貨物卸載：

1. **等待站點就緒**：讀取 `modbus_b_server` 的 `#40004`，確認數值為 `0`
2. **到位通知**：對 `#40003` 寫入值 `1`
3. **確認入籃許可**：等待站點將 `#40004` 變更為 `1` (代表站點允許入籃)
4. **執行下貨**：對 `#40003` 寫入值 `2` 並啟動滾輪
5. **確認完成**：等待貨物離開感應器，停止滾輪並將 `#40003` 狀態歸 `0`

```
Mission_B_station_Restock = [
    ["WaitModbusSingleEqual",["modbus_b_server",502],[1,"HOLD_REG"],[3,0], -1.0],   // 等待站點就緒 (#40004:0)
    ["SetModbusDoubleCheck",["modbus_b_server",502],[1,"HOLD_REG"],[2,1,1],-1.0],   // 1: AMR到位 (#40003:1)
    ["WaitModbusSingleEqual",["modbus_b_server",502],[1,"HOLD_REG"],[3,1], -1.0],   // 等待站點允許入籃 (#40004:1)
    ["SetModbusDoubleCheck",["modbus_b_server",502],[1,"HOLD_REG"],[2,1,2],-1.0],   // 2: AMR出籃中 (#40003:2)
    ["ExtOutputSetMuti", [0,1,2,3], [1,0,0,0] ],                                    // 滾輪開始下貨
    ["ExtInputWaitMuti", [0,1], [0,0] , -1.0],                                      // 等待下貨完成
    ["TimeWait", 3.0 ],
    ["ExtOutputSetMuti", [0,1,2,3], [0,0,0,0] ],
    ["SetModbusDoubleCheck",["modbus_b_server",502],[1,"HOLD_REG"],[2,1,0],-1.0]    // 0: 狀態歸零 (#40003:0)
]
```

## 6.3 指令參數詳細說明

### SetModbusDoubleCheck (寫入指令)

要求 AMR 對特定 Modbus 位址設定數值，並持續檢查直到確認成功寫入。

* **寄存器地址 (Address)**：採 **N-1** 換算規則。例如：操作 `#40002` 時，指令內地址應填 `1`
* **Timeout**：設定逾時時間（秒），`-1.0` 代表永久等待直到成功

### WaitModbusSingleEqual (讀取等待指令)

要求 AMR 持續讀取數值，直到符合預期目標值才繼續執行後續任務。

* **寄存器地址 (Address)**：同樣採 **N-1** 換算。例如：監控 `#40004` 時，指令內地址應填 `3`

## 6.4 相關連結

* [SetModbusDoubleCheck 原始碼說明](https://github.com/funrobot0804/fms-restful-api/blob/main/SetModbusDoubleCheck.py)
* [WaitModbusSingleEqual 原始碼說明](https://github.com/funrobot0804/fms-restful-api/blob/main/WaitModbusSingleEqual.py)
