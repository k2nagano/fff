import omni.ui as ui

result_window = ui.Window(
    "Calculation Result",
    width=700,
    height=500
)

with result_window.frame:
    ui.Label(
        "計算結果をここに表示します",
        style={"font_size": 20}
    )

