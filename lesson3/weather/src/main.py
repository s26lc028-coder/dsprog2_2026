import json
from pathlib import Path

import flet as ft
import requests

# 気象庁のAPI
AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"
ICON_URL = "https://www.jma.go.jp/bosai/forecast/img/{icon}"

# 天気コード表（main.py と同じフォルダに置く）
WEATHER_CODES = json.loads((Path(__file__).parent / "weather_codes.json").read_text(encoding="utf-8"))


# URLにアクセスしてJSONを取得する
def get_json(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()

# 天気予報のJSONから、週間予報（日付・天気・気温）を取り出す
def parse_weekly_forecast(data):
    weekly = data[1]  # [0]は今日〜明後日の詳細、[1]は週間予報
    weather_series = weekly["timeSeries"][0]  # 天気コード
    temp_series = weekly["timeSeries"][1]  # 最低・最高気温

    weather_area = weather_series["areas"][0]
    temp_area = temp_series["areas"][0]

    days = []
    for i, time in enumerate(weather_series["timeDefines"]):
        code = weather_area["weatherCodes"][i]
        info = WEATHER_CODES.get(code)
        days.append(
            {
                "date": time[:10],
                "icon": info[0] if info else None,
                "weather": info[3] if info else "不明",
                "temp_min": temp_area["tempsMin"][i],
                "temp_max": temp_area["tempsMax"][i],
            }
        )

    return {
        "area": weather_area["area"]["name"],
        "report_datetime": weekly["reportDatetime"][:16].replace("T", " "),
        "days": days,
    }

def main(page: ft.Page):
    page.title = "週間天気予報"
    page.padding = 0
    page.bgcolor = ft.Colors.BLUE_GREY_100

    # 上のバー
    page.appbar = ft.AppBar(
        leading=ft.Icon(ft.Icons.WB_SUNNY, color=ft.Colors.WHITE),
        title=ft.Text("天気予報", color=ft.Colors.WHITE),
        bgcolor=ft.Colors.INDIGO_900,
    )

    # 右側：予報を表示するエリア
    title_text = ft.Text("左のリストから地域を選択してください", size=18, weight=ft.FontWeight.BOLD)
    info_text = ft.Text("", size=12, color=ft.Colors.GREY_700)
    cards = ft.ResponsiveRow(spacing=10, run_spacing=10)

    forecast_view = ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(scroll=ft.ScrollMode.AUTO, controls=[title_text, info_text, cards]),
    )

    # 1日分の天気カードを作る
    def make_card(day):
        if day["icon"]:
            icon = ft.Image(src=ICON_URL.format(icon=day["icon"]), width=50, height=50)
        else:
            icon = ft.Icon(ft.Icons.HELP_OUTLINE, size=50)

        temp_min = f"{day['temp_min']}°C" if day["temp_min"] else "-"
        temp_max = f"{day['temp_max']}°C" if day["temp_max"] else "-"

        return ft.Container(
            col={"xs": 6, "sm": 4, "md": 3},
            bgcolor=ft.Colors.WHITE,
            border_radius=ft.BorderRadius.all(10),
            padding=15,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Text(day["date"], weight=ft.FontWeight.BOLD),
                    icon,
                    ft.Text(day["weather"], size=12),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[
                            ft.Text(temp_min, color=ft.Colors.BLUE),
                            ft.Text("/"),
                            ft.Text(temp_max, color=ft.Colors.RED),
                        ],
                    ),
                ],
            ),
        )

    # 地域が選択された時に呼び出される関数
    def show_forecast(code, name):
        title_text.value = f"{name}（{code}）"
        info_text.value = "読み込み中..."
        cards.controls = [ft.ProgressRing()]
        page.update()

        try:
            forecast = parse_weekly_forecast(get_json(FORECAST_URL.format(code=code)))
        except Exception:
            info_text.value = "この地域の天気予報は取得できませんでした"
            cards.controls = []
            page.update()
            return

        title_text.value = f"{name}（{forecast['area']}）の週間天気予報"
        info_text.value = f"{forecast['report_datetime']} 発表"
        cards.controls = [make_card(day) for day in forecast["days"]]
        page.update()

    # 左側：地域リスト（地方 → 都道府県）
    def make_area_list():
        area_data = get_json(AREA_URL)
        centers = area_data["centers"]  # 地方（北海道地方、東北地方…）
        offices = area_data["offices"]  # 都道府県など

        tiles = []
        for center_code, center in centers.items():
            office_tiles = []
            for office_code in center["children"]:
                office = offices[office_code]
                office_tiles.append(
                    ft.ListTile(
                        title=ft.Text(office["name"], color=ft.Colors.WHITE),
                        subtitle=ft.Text(office_code, color=ft.Colors.WHITE_70),
                        dense=True,
                        on_click=lambda e, code=office_code, name=office["name"]: show_forecast(code, name),
                    )
                )
            tiles.append(
                ft.ExpansionTile(
                    title=ft.Text(center["name"], color=ft.Colors.WHITE),
                    subtitle=ft.Text(center_code, color=ft.Colors.WHITE_70),
                    icon_color=ft.Colors.WHITE,
                    collapsed_text_color=ft.Colors.WHITE,
                    controls=office_tiles,
                )
            )
        return tiles

    area_view = ft.Container(
        width=260,
        bgcolor=ft.Colors.BLUE_GREY_400,
        content=ft.ListView(controls=make_area_list()),
    )

    page.add(ft.Row(expand=True, spacing=0, controls=[area_view, forecast_view]))


if __name__ == "__main__":
    ft.run(main)