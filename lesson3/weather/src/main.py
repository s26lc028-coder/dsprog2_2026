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


if __name__ == "__main__":
    ft.run(main)