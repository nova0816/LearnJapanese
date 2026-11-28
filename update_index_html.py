import json
import re

def main():
    with open("sentences.json", "r", encoding="utf-8") as f:
        sentences = json.load(f)

    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()

    # 1. Update counts in HTML
    html = html.replace('0 / 30 句 (0%)', f'0 / {len(sentences)} 句 (0%)')
    html = html.replace('共 5 個核心單元', '共 11 個核心單元')
    html = html.replace('// 30 SENTENCES DATA', f'// {len(sentences)} SENTENCES DATA')

    # 2. Update UNITS_METADATA
    units_metadata = [
      {
        "id": "unit_01",
        "category": "日期時間",
        "dialogue_id": "datetime",
        "icon": "fa-calendar-days",
        "title": "單元 01：行程日期與時間",
        "subtitle": "特殊日期唸法 ＋ 時間與抵達確認",
        "desc": "針對1月28日至2月8日行程。掌握 1日(ついたち)、2日(ふつか)、3日(みっか)、4日(よっか)、8日(ようか)等特殊日語日期與時間點！",
        "tags": ["ついたち/ふつか", "みっか/よっか", "ようか(8日)", "抵達與集合時間", "基礎必備"],
        "voices": {
          "user": "👨 旅客 (男聲·慶太)",
          "staff": "👩 櫃檯/導覽 (女聲·七海)"
        }
      },
      {
        "id": "unit_02",
        "category": "飯店住宿",
        "dialogue_id": "hotel",
        "icon": "fa-hotel",
        "title": "單元 02：飯店住宿",
        "subtitle": "寄放行李 ＋ 延後退房協商",
        "desc": "退房後寄放行李至傍晚、詢問空房與每小時追加費用、房卡延長處理及領取憑證出示。",
        "tags": ["行李寄放", "延後退房", "房卡設定", "引換証"],
        "voices": {
          "user": "👨 旅客 (男聲·慶太)",
          "staff": "👩 飯店櫃檯 (女聲·七海)"
        }
      },
      {
        "id": "unit_03",
        "category": "交通運輸",
        "dialogue_id": "transport",
        "icon": "fa-train-subway",
        "title": "單元 03：交通運輸",
        "subtitle": "電車延誤 ＋ 特急指定席改票",
        "desc": "在來線因誤點導致趕不上特急、後續列車免費轉乘、指定席改自由席、蓋延誤證明章。",
        "tags": ["在來線誤點", "特急改票", "自由席換乘", "證明印"],
        "voices": {
          "user": "👨 乘客 (男聲·慶太)",
          "staff": "👩 站務員 (女聲·七海)"
        }
      },
      {
        "id": "unit_04",
        "category": "餐廳用餐",
        "dialogue_id": "restaurant",
        "icon": "fa-utensils",
        "title": "單元 04：餐廳用餐",
        "subtitle": "客製化調整 ＋ 飲食禁忌確認",
        "desc": "不敢吃辣要求醬汁另外附小碟、避開生食確認生魚片、換成等值熟食烤魚料理。",
        "tags": ["醬汁別添え", "避開生食", "換等值烤魚", "點飲料"],
        "voices": {
          "user": "👨 顧客 (男聲·慶太)",
          "staff": "👩 餐廳店員 (女聲·七海)"
        }
      },
      {
        "id": "unit_05",
        "category": "購物退稅",
        "dialogue_id": "shopping",
        "icon": "fa-bag-shopping",
        "title": "單元 05：購物退稅",
        "subtitle": "他店庫存調貨 ＋ 保留取貨",
        "desc": "架上外套尋找尺寸、查詢澀谷店庫存、電話協助保留商品、提醒出示本人護照辦理免稅。",
        "tags": ["查庫存調貨", "電話お取り置き", "當天取貨", "免稅護照"],
        "voices": {
          "user": "👨 顧客 (男聲·慶太)",
          "staff": "👩 專櫃店員 (女聲·七海)"
        }
      },
      {
        "id": "unit_06",
        "category": "突發狀況",
        "dialogue_id": "emergency",
        "icon": "fa-triangle-exclamation",
        "title": "單元 06：突發狀況",
        "subtitle": "新幹線遺失物協尋",
        "desc": "黑色收納包遺落在新幹線座位、說明外觀特徵與內容物、車廂清潔確認、著払い郵寄或東京站領取。",
        "tags": ["座位遺失物", "外觀特徵確認", "長椅稍候", "著払い貨到付款"],
        "voices": {
          "user": "👨 乘客 (男聲·慶太)",
          "staff": "👩 車站人員 (女聲·七海)"
        }
      },
      {
        "id": "unit_07",
        "category": "樂高樂園",
        "dialogue_id": "legoland",
        "icon": "fa-cubes",
        "title": "單元 07：樂高樂園",
        "subtitle": "親子購票 ＋ 身高限制與手環",
        "desc": "3大2小家庭票券領取、幼童身高確認（105公分/120公分）、手環佩戴與熱門設施排隊時間諮詢。",
        "tags": ["3大2小家庭票", "身高制限105cm", "確認手環", "排隊時間確認"],
        "voices": {
          "user": "👨 家長 (男聲·慶太)",
          "staff": "👩 樂園工作人員 (女聲·七海)"
        }
      },
      {
        "id": "unit_08",
        "category": "科學館",
        "dialogue_id": "sciencemuseum",
        "icon": "fa-atom",
        "title": "單元 08：名古屋科學館",
        "subtitle": "極寒實驗室 ＋ 天文館整理券",
        "desc": "索取零下30度極寒體驗整理券、巨型天文館球幕預約、小孩防寒大衣借用及龍捲風展示場次。",
        "tags": ["極寒ラボ", "プラネタリウム", "整理券確認", "防寒大衣借用"],
        "voices": {
          "user": "👨 家長 (男聲·慶太)",
          "staff": "👩 科學館導覽員 (女聲·七海)"
        }
      },
      {
        "id": "unit_09",
        "category": "鈴鹿賽道",
        "dialogue_id": "suzukacircuit",
        "icon": "fa-flag-checkered",
        "title": "單元 09：鈴鹿賽道樂園",
        "subtitle": "賽車駕照 ＋ 親子遊樂設施",
        "desc": "挑戰Kochira卡丁車與賽道、兒童駕照卡製作拍照、大人同乘規定與雨天室內設施引導。",
        "tags": ["ライセンスカード", "親子同乘", "大人付き添い", "雨天室內設施"],
        "voices": {
          "user": "👨 家長 (男聲·慶太)",
          "staff": "👩 賽道服務員 (女聲·七海)"
        }
      },
      {
        "id": "unit_10",
        "category": "特急交通",
        "dialogue_id": "express_train",
        "icon": "fa-train",
        "title": "單元 10：特急列車交通",
        "subtitle": "近鐵特急Shimakaze / 名鐵μ-SKY劃位",
        "desc": "名古屋往返特急指定席預約、大型行李放置架預約專用席、家庭5人連號座位協調。",
        "tags": ["特急しまかぜ", "ミュースカイ", "特大荷物スペース", "5人連號座位"],
        "voices": {
          "user": "👨 乘客 (男聲·慶太)",
          "staff": "👩 售票窗口人員 (女聲·七海)"
        }
      },
      {
        "id": "unit_11",
        "category": "名古屋美食",
        "dialogue_id": "nagoyafood",
        "icon": "fa-bowl-rice",
        "title": "單元 11：名古屋在地美食",
        "subtitle": "鰻魚飯三吃 ＋ 兒童餐具與桌位",
        "desc": "品嚐熱田蓬萊軒鰻魚飯三吃（ひつまぶし）、店員解說茶泡飯吃法、備妥兒童專用座椅與餐具。",
        "tags": ["ひつまぶし三吃", "藥味與茶泡飯", "兒童專用椅", "5人桌席"],
        "voices": {
          "user": "👨 顧客 (男聲·慶太)",
          "staff": "👩 料理店員 (女聲·七海)"
        }
      }
    ]

    units_meta_json = json.dumps(units_metadata, ensure_ascii=False, indent=4)
    units_replacement = f"const UNITS_METADATA = {units_meta_json};"

    # Replace UNITS_METADATA
    html = re.sub(
        r'const UNITS_METADATA = \[[\s\S]*?\];',
        units_replacement,
        html,
        count=1
    )

    # 3. Update DEFAULT_SENTENCES
    sentences_json = json.dumps(sentences, ensure_ascii=False, indent=4)
    sentences_replacement = f"const DEFAULT_SENTENCES = {sentences_json};"

    html = re.sub(
        r'const DEFAULT_SENTENCES = \[[\s\S]*?\];',
        sentences_replacement,
        html,
        count=1
    )

    # 4. Update getCategoryIcon
    new_get_icon = """    function getCategoryIcon(cat) {
      switch(cat) {
        case '全部': return 'fa-layer-group';
        case '日期時間': return 'fa-calendar-days';
        case '飯店住宿': return 'fa-hotel';
        case '交通運輸': return 'fa-train-subway';
        case '餐廳用餐': return 'fa-utensils';
        case '購物退稅': return 'fa-bag-shopping';
        case '突發狀況': return 'fa-triangle-exclamation';
        case '樂高樂園': return 'fa-cubes';
        case '科學館': return 'fa-atom';
        case '鈴鹿賽道': return 'fa-flag-checkered';
        case '特急交通': return 'fa-train';
        case '名古屋美食': return 'fa-bowl-rice';
        default: return 'fa-bookmark';
      }
    }"""

    html = re.sub(
        r'function getCategoryIcon\(cat\) \{[\s\S]*?\}',
        new_get_icon,
        html,
        count=1
    )

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Successfully updated index.html with {len(sentences)} sentences and {len(units_metadata)} units!")

if __name__ == "__main__":
    main()
