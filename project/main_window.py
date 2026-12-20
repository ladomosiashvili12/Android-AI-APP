import flet as ft


def main_window(page: ft.Page, on_back):
    btn = ft.Button(
        content=ft.Text("უკან დაბრუნება", size=15, weight=ft.FontWeight.BOLD),
        height=48,
        width=200,
        on_click=lambda e: on_back(),
        style=ft.ButtonStyle(
            bgcolor=ft.Colors.INDIGO_500,
            color=ft.Colors.WHITE,
            shape=ft.RoundedRectangleBorder(radius=14),
        ),
    )

    background = ft.Container(
        expand=True,
        alignment=ft.Alignment(0, 0),
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
            colors=[ft.Colors.INDIGO_900, ft.Colors.PURPLE_900, ft.Colors.BLACK],
        ),
        content=btn,
    )

    page.clean()
    page.add(background)