import streamlit as st
import pandas as pd
import math
# =========================
# 1. 網頁基本設定
# =========================

st.set_page_config(
    page_title="台灣旅遊費用計算器",
    page_icon="✈️",
    layout="centered"
)

st.title("台灣旅遊費用計算器")
st.write("輸入旅遊條件，估算整趟旅遊的費用。")

# =========================
# 2. 讀取 Excel
# =========================

transport = pd.read_excel("Taiwan_Travel_Calculate/travel_data1.xlsx")
hotel = pd.read_excel("Taiwan_Travel_Calculate/travel_data2.xlsx")
food = pd.read_excel("Taiwan_Travel_Calculate/travel_data3.xlsx")

# =========================
# 3. 使用者輸入
# =========================

st.header("旅遊基本資料")

# 縣市選擇
cities = [
    "基隆市", "台北市", "新北市", "桃園市",
    "新竹市", "新竹縣", "苗栗縣", "台中市",
    "彰化縣", "南投縣", "雲林縣", "嘉義市",
    "嘉義縣", "台南市", "高雄市", "屏東縣",
    "宜蘭縣", "花蓮縣", "台東縣"
]

city = st.selectbox(
    "選擇旅遊縣市",
    cities
)

# 人數
people = st.slider(
    "旅遊人數",
    min_value=4,
    max_value=16,
    value=4
)

# 天數
days = st.slider(
    "旅遊天數",
    min_value=2,
    max_value=7,
    value=2
)

# 交通方式
transport_type = st.selectbox(
    "選擇交通方式",
    ["機車", "汽車", "客運", "台鐵", "高鐵"]
)

# =========================
# 4. 顯示目前選擇
# =========================

st.divider()

st.header("目前旅遊條件")

st.write(f"目的地：{city}")
st.write(f"旅遊人數：{people} 人")
st.write(f"旅遊天數：{days} 天")
st.write(f"住宿晚數：{days - 1} 晚")
st.write(f"交通方式：{transport_type}")

# =========================
# 5. 實際計算交通花費
# =========================

def calculate_transport(city, people, days, transport_type):

    data = transport.loc[transport["縣市"] == city]

    price = data.iloc[0][transport_type]

    if pd.isna(price) or str(price).strip() == "無":
        return None

    price = float(price)

    if transport_type == "機車":
        vehicles = math.ceil(people / 2)
        total = vehicles * (price + 500 * days)

    elif transport_type == "汽車":
        vehicles = math.ceil(people / 5)
        total = vehicles * (price + 1500 * days)

    else:
        total = people * price

    return round(total)

# =========================
# 6. 實際計算餐飲花費
# =========================

def calculate_food(city, people, days):

    data = food.loc[food["縣市"] == city]

    price = data.iloc[0]["餐費"]

    total = price * people * days

    return round(total)

# =========================
# 7. 實際計算住宿花費
# =========================

def calculate_hotel(city, people, days):

    # 找出該縣市的飯店資料
    data = hotel.loc[hotel["縣市"] == city]

    price_4 = data.iloc[0]["四人房"]
    price_2 = data.iloc[0]["雙人房"]
    price_1 = data.iloc[0]["單人房"]

    # 住宿晚數
    nights = days - 1

    # 最低價格初始化
    min_cost = float("inf")
    best_combination = None

    # 列舉所有可能的房型組合
    for a in range(people  + 1):
        for b in range(people  + 1):
            for c in range(people + 1):

                capacity = 4*a + 2*b + c

                # 房間必須能容納所有人
                if capacity >= people:

                    cost = (
                        a * price_4 +
                        b * price_2 +
                        c * price_1
                    )

                    if cost < min_cost:
                        min_cost = cost
                        best_combination = (a, b, c)

    # 乘上住宿晚數
    total = min_cost * nights

    return total, best_combination

# =========================
# 8. 開始計算按鈕
# =========================



if st.button("開始計算"):

    # 計算三項費用
    transport_result = calculate_transport(
        city, people, days, transport_type
    )

    food_result = calculate_food(
        city, people, days
    )

    hotel_result, hotel_combination = calculate_hotel(
        city, people, days
    )

    # 顯示計算結果
    st.divider()
    st.header("旅遊費用計算結果")

    # 1. 交通費
    st.subheader("交通費")

    if transport_result is None:
        st.warning("此縣市沒有提供該交通方式的資料。")
    else:
        st.metric(
            "交通總費用",
            f"NT$ {transport_result:,.0f}"
        )

    # 2. 餐飲費
    st.subheader("餐飲費")

    st.metric(
        "餐飲總費用",
        f"NT$ {food_result:,.0f}"
    )

    # 3. 住宿費
    st.subheader("住宿費")

    if hotel_result is None:
        st.warning("住宿資料不足，無法找到可容納所有旅客的房型組合。")
    else:
        st.metric(
            "住宿總費用",
            f"NT$ {hotel_result:,.0f}"
        )

        a, b, c = hotel_combination

        st.write(
            f"最佳房型組合：四人房 {a} 間、"
            f"雙人房 {b} 間、單人房 {c} 間"
        )

        st.caption(f"住宿晚數：{days - 1} 晚")

    # 4. 總費用
    if transport_result is not None and hotel_result is not None:

        current_total = (
            transport_result
            + food_result
            + hotel_result
        )

        st.divider()
        st.header("目前旅遊總費用")

        st.metric(
            "交通費＋餐飲費＋住宿費",
            f"NT$ {current_total:,.0f}"
        )

    else:
        st.warning("部分費用缺少資料，因此暫時無法計算完整總費用。")
