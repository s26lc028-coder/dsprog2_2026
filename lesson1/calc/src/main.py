import math
from dataclasses import field

import flet as ft


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"

    @ft.control
    class CalcButton(ft.Button):
        expand: int = field(default_factory=lambda: 1)

    @ft.control
    class DigitButton(CalcButton):
        bgcolor: ft.Colors = ft.Colors.WHITE_24
        color: ft.Colors = ft.Colors.WHITE

    @ft.control
    class ActionButton(CalcButton):
        bgcolor: ft.Colors = ft.Colors.ORANGE
        color: ft.Colors = ft.Colors.WHITE

    @ft.control
    class ExtraActionButton(CalcButton):
        bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
        color: ft.Colors = ft.Colors.BLACK

    # 科学計算用のボタン
    @ft.control
    class SciButton(CalcButton):
        bgcolor: ft.Colors = ft.Colors.GREY_800
        color: ft.Colors = ft.Colors.WHITE

    @ft.control
    class CalcApp(ft.Container):
        def init(self):
            self.reset()

            # 結果表示
            self.result = ft.Text(value="0", size=20, color=ft.Colors.WHITE)

            # 科学計算モードの切り替えボタン
            self.mode_button = ft.IconButton(
                icon=ft.Icons.SCIENCE,
                icon_color=ft.Colors.WHITE_54,
                tooltip="科学計算モード",
                on_click=self.toggle_mode,
            )

            # 科学計算用のボタン（最初は非表示）
            self.sci_panel = ft.Column(
                visible=False,
                controls=[
                    ft.Row(
                        controls=[
                            SciButton(content="sin", on_click=self.button_clicked),
                            SciButton(content="cos", on_click=self.button_clicked),
                            SciButton(content="tan", on_click=self.button_clicked),
                            SciButton(content="√x", on_click=self.button_clicked),
                        ]
                    ),
                    ft.Row(
                        controls=[
                            SciButton(content="x²", on_click=self.button_clicked),
                            SciButton(content="xʸ", on_click=self.button_clicked),
                            SciButton(content="ln", on_click=self.button_clicked),
                            SciButton(content="log₁₀", on_click=self.button_clicked),
                        ]
                    ),
                ],
            )

            # 電卓の見た目
            self.width = 350
            self.bgcolor = ft.Colors.BLACK
            self.border_radius = ft.BorderRadius.all(20)
            self.padding = 20
            self.content = ft.Column(
                controls=[
                    ft.Row(
                        controls=[self.mode_button, self.result],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    self.sci_panel,
                    ft.Row(
                        controls=[
                            ExtraActionButton(content="AC", on_click=self.button_clicked),
                            ExtraActionButton(content="+/-", on_click=self.button_clicked),
                            ExtraActionButton(content="%", on_click=self.button_clicked),
                            ActionButton(content="/", on_click=self.button_clicked),
                        ]
                    ),
                    ft.Row(
                        controls=[
                            DigitButton(content="7", on_click=self.button_clicked),
                            DigitButton(content="8", on_click=self.button_clicked),
                            DigitButton(content="9", on_click=self.button_clicked),
                            ActionButton(content="*", on_click=self.button_clicked),
                        ]
                    ),
                    ft.Row(
                        controls=[
                            DigitButton(content="4", on_click=self.button_clicked),
                            DigitButton(content="5", on_click=self.button_clicked),
                            DigitButton(content="6", on_click=self.button_clicked),
                            ActionButton(content="-", on_click=self.button_clicked),
                        ]
                    ),
                    ft.Row(
                        controls=[
                            DigitButton(content="1", on_click=self.button_clicked),
                            DigitButton(content="2", on_click=self.button_clicked),
                            DigitButton(content="3", on_click=self.button_clicked),
                            ActionButton(content="+", on_click=self.button_clicked),
                        ]
                    ),
                    ft.Row(
                        controls=[
                            DigitButton(content="0", expand=2, on_click=self.button_clicked),
                            DigitButton(content=".", on_click=self.button_clicked),
                            ActionButton(content="=", on_click=self.button_clicked),
                        ]
                    ),
                ]
            )

        # 状態を初期化する（ACを押した時など）
        def reset(self):
            self.operator = "+"  # 選択中の演算子
            self.operand1 = 0  # 1つ目の数
            self.new_operand = True  # 次に数字を押したら新しく入力し直すか

        # 科学計算モードの表示/非表示を切り替える
        def toggle_mode(self, e):
            self.sci_panel.visible = not self.sci_panel.visible
            self.mode_button.icon_color = ft.Colors.ORANGE if self.sci_panel.visible else ft.Colors.WHITE_54
            self.update()

        # ボタンが押された時に呼び出される関数
        def button_clicked(self, e):
            data = e.control.content

            # エラー表示中 or AC → 全部リセット
            if self.result.value == "Error" or data == "AC":
                self.result.value = "0"
                self.reset()

            # 数字・小数点
            elif data in ("0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "."):
                if self.new_operand or self.result.value == "0":
                    self.result.value = "0." if data == "." else data
                    self.new_operand = False
                elif data == "." and "." in self.result.value:
                    pass  # 小数点は1つまで
                else:
                    self.result.value += data

            # 四則演算 + べき乗(xʸ)
            elif data in ("+", "-", "*", "/", "xʸ"):
                self.result.value = self.calculate(self.operand1, float(self.result.value), self.operator)
                self.operator = data
                self.operand1 = 0 if self.result.value == "Error" else float(self.result.value)
                self.new_operand = True

            # イコール
            elif data == "=":
                self.result.value = self.calculate(self.operand1, float(self.result.value), self.operator)
                self.reset()

            # パーセント
            elif data == "%":
                self.result.value = self.format_number(float(self.result.value) / 100)
                self.reset()

            # 符号反転
            elif data == "+/-":
                self.result.value = self.format_number(-float(self.result.value))

            # 科学計算（今表示されている数に関数をかける）
            elif data in ("sin", "cos", "tan", "√x", "x²", "ln", "log₁₀"):
                self.result.value = self.scientific(data, float(self.result.value))
                self.new_operand = True

            self.update()

        # 表示用に数を整える（3.0 → 3、大きすぎる数は指数表記）
        def format_number(self, num):
            if isinstance(num, complex) or math.isinf(num) or math.isnan(num):
                return "Error"
            num = round(num, 10)
            if abs(num) >= 1e15:
                return f"{num:.10g}"
            if num == int(num):
                return str(int(num))
            return str(num)

        # 計算する
        def calculate(self, operand1, operand2, operator):
            try:
                if operator == "+":
                    return self.format_number(operand1 + operand2)
                elif operator == "-":
                    return self.format_number(operand1 - operand2)
                elif operator == "*":
                    return self.format_number(operand1 * operand2)
                elif operator == "/":
                    return self.format_number(operand1 / operand2)
                elif operator == "xʸ":
                    return self.format_number(operand1**operand2)
            except (ZeroDivisionError, OverflowError):
                return "Error"

        # 科学計算の関数（角度は「度」で計算する）
        def scientific(self, func, x):
            try:
                if func == "sin":
                    value = math.sin(math.radians(x))
                elif func == "cos":
                    value = math.cos(math.radians(x))
                elif func == "tan":
                    # tan(90°) などは無限大になるのでエラー
                    if x % 180 == 90:
                        return "Error"
                    value = math.tan(math.radians(x))
                elif func == "√x":
                    value = math.sqrt(x)
                elif func == "x²":
                    value = x**2
                elif func == "ln":
                    value = math.log(x)
                elif func == "log₁₀":
                    value = math.log10(x)
                return self.format_number(value)
            except (ValueError, OverflowError):
                return "Error"

    page.add(CalcApp())


if __name__ == "__main__":
    ft.run(main)