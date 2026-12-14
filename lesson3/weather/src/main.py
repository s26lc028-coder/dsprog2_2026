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
        # 地域が選択された時に呼び出される関数（4段階で中身を書く）
    def show_forecast(code, name):
        print("選択:", code, name)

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

    page.add(ft.Row(expand=True, spacing=0, controls=[area_view]))


if __name__ == "__main__":
    ft.run(main)