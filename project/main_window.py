import flet as ft


def main_window(
    page: ft.Page,
    on_back,
    user_name: str | None = None,
    user_email: str | None = None,
):
    """Main authenticated workspace with Home, AI Chat, Scanner, and Profile tabs."""
    page.title = "Android AI App"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0
    page.bgcolor = ft.Colors.BLACK

    display_name = (user_name or "").strip() or "მომხმარებელი"
    display_email = (user_email or "").strip() or "არ არის მითითებული"
    avatar_letter = display_name[0].upper()

    current_tab = {"index": 0}

    def show_info(message: str):
        page.show_dialog(ft.SnackBar(ft.Text(message)))

    def glass_card(content, padding=None, radius=20, opacity=0.08, on_click=None, expand=False):
        return ft.Container(
            content=content,
            expand=expand,
            padding=padding or ft.Padding.all(16),
            border_radius=radius,
            bgcolor=ft.Colors.with_opacity(opacity, ft.Colors.WHITE),
            border=ft.Border.all(1, ft.Colors.with_opacity(0.14, ft.Colors.WHITE)),
            ink=on_click is not None,
            on_click=on_click,
        )

    def switch_tab(index: int):
        current_tab["index"] = index
        content_host.content = views[index]
        for i, item in enumerate(nav_items):
            is_active = i == index
            item["icon"].icon = item["active_icon"] if is_active else item["inactive_icon"]
            item["icon"].color = ft.Colors.INDIGO_200 if is_active else ft.Colors.GREY_400
            item["label"].color = ft.Colors.WHITE if is_active else ft.Colors.GREY_400
            item["label"].weight = ft.FontWeight.W_600 if is_active else ft.FontWeight.NORMAL
            item["pill"].bgcolor = (
                ft.Colors.with_opacity(0.24, ft.Colors.INDIGO_400)
                if is_active
                else ft.Colors.TRANSPARENT
            )
        page.update()

    # ---------- Home Tab ----------
    def build_quick_action(icon, title, subtitle, accent, target_tab=None, on_tap=None):
        def handle_click(e):
            if target_tab is not None:
                switch_tab(target_tab)
            elif on_tap is not None:
                on_tap()

        return glass_card(
            expand=True,
            radius=18,
            padding=ft.Padding.all(14),
            on_click=handle_click,
            content=ft.Column(
                [
                    ft.Container(
                        width=40,
                        height=40,
                        border_radius=12,
                        alignment=ft.Alignment(0, 0),
                        bgcolor=ft.Colors.with_opacity(0.20, accent),
                        content=ft.Icon(icon, size=20, color=accent),
                    ),
                    ft.Text(title, size=14, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE),
                    ft.Text(subtitle, size=11, color=ft.Colors.GREY_400, max_lines=2),
                ],
                spacing=6,
                tight=True,
            ),
        )

    hero_card = ft.Container(
        padding=ft.Padding.all(20),
        border_radius=24,
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
            colors=[
                ft.Colors.with_opacity(0.88, ft.Colors.INDIGO_600),
                ft.Colors.with_opacity(0.75, ft.Colors.PURPLE_700),
            ],
        ),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.22, ft.Colors.WHITE)),
        shadow=ft.BoxShadow(
            blur_radius=24,
            color=ft.Colors.with_opacity(0.35, ft.Colors.INDIGO_900),
        ),
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Container(
                            padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                            border_radius=20,
                            bgcolor=ft.Colors.with_opacity(0.20, ft.Colors.WHITE),
                            content=ft.Row(
                                [
                                    ft.Icon(ft.Icons.AUTO_AWESOME, size=14, color=ft.Colors.WHITE),
                                    ft.Text("AI ასისტენტი", size=11, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE),
                                ],
                                spacing=4,
                                tight=True,
                            ),
                        ),
                    ],
                ),
                ft.Text(
                    "მზად ხარ ახალი იდეებისთვის?",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.WHITE,
                ),
                ft.Text(
                    "დაუსვი კითხვა AI ასისტენტს ან გააანალიზე სურათები ერთ სივრცეში.",
                    size=12.5,
                    color=ft.Colors.with_opacity(0.88, ft.Colors.WHITE),
                ),
                ft.Container(height=2),
                ft.Button(
                    content=ft.Row(
                        [
                            ft.Text("ჩატის დაწყება", size=13.5, weight=ft.FontWeight.BOLD),
                            ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=18),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=6,
                        tight=True,
                    ),
                    height=42,
                    on_click=lambda e: switch_tab(1),
                    style=ft.ButtonStyle(
                        bgcolor=ft.Colors.WHITE,
                        color=ft.Colors.INDIGO_900,
                        shape=ft.RoundedRectangleBorder(radius=14),
                    ),
                ),
            ],
            spacing=10,
            tight=True,
        ),
    )

    def build_activity_row(icon, title, subtitle, badge_text):
        return ft.Row(
            [
                ft.Container(
                    width=36,
                    height=36,
                    border_radius=10,
                    alignment=ft.Alignment(0, 0),
                    bgcolor=ft.Colors.with_opacity(0.14, ft.Colors.INDIGO_300),
                    content=ft.Icon(icon, size=18, color=ft.Colors.INDIGO_200),
                ),
                ft.Column(
                    [
                        ft.Text(title, size=13, weight=ft.FontWeight.W_500, color=ft.Colors.WHITE),
                        ft.Text(subtitle, size=11, color=ft.Colors.GREY_400),
                    ],
                    spacing=1,
                    expand=True,
                ),
                ft.Text(badge_text, size=11, color=ft.Colors.INDIGO_200),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    home_view = ft.Column(
        [
            ft.Row(
                [
                    ft.Column(
                        [
                            ft.Text(
                                f"გამარჯობა, {display_name} 👋",
                                size=22,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.WHITE,
                            ),
                            ft.Text(
                                "რით შემიძლია დაგეხმარო დღეს?",
                                size=13,
                                color=ft.Colors.GREY_400,
                            ),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    ft.Container(
                        width=44,
                        height=44,
                        border_radius=22,
                        alignment=ft.Alignment(0, 0),
                        bgcolor=ft.Colors.with_opacity(0.30, ft.Colors.INDIGO_400),
                        border=ft.Border.all(1, ft.Colors.with_opacity(0.30, ft.Colors.WHITE)),
                        on_click=lambda e: switch_tab(3),
                        ink=True,
                        content=ft.Text(
                            avatar_letter,
                            size=17,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.WHITE,
                        ),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            hero_card,
            ft.Text("სწრაფი მოქმედებები", size=15, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE),
            ft.Row(
                [
                    build_quick_action(
                        ft.Icons.CHAT_BUBBLE_OUTLINE,
                        "AI ჩატი",
                        "კითხვები და იდეები",
                        ft.Colors.INDIGO_200,
                        target_tab=1,
                    ),
                    build_quick_action(
                        ft.Icons.DOCUMENT_SCANNER_OUTLINED,
                        "სკანერი",
                        "სურათის AI ანალიზი",
                        ft.Colors.PURPLE_200,
                        target_tab=2,
                    ),
                ],
                spacing=12,
            ),
            ft.Row(
                [
                    build_quick_action(
                        ft.Icons.LIGHTBULB_OUTLINE,
                        "შესაძლებლობები",
                        "მალე დაემატება ML",
                        ft.Colors.AMBER_200,
                        on_tap=lambda: show_info("AI/ML მოდულები შემდეგ ეტაპზე მიერთდება"),
                    ),
                    build_quick_action(
                        ft.Icons.PERSON_OUTLINE,
                        "პროფილი",
                        "ანგარიში და პარამეტრები",
                        ft.Colors.TEAL_200,
                        target_tab=3,
                    ),
                ],
                spacing=12,
            ),
            ft.Text("ბოლო აქტივობა", size=15, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE),
            glass_card(
                content=ft.Column(
                    [
                        build_activity_row(
                            ft.Icons.VERIFIED_ROUNDED,
                            "ანგარიში აქტიურია",
                            display_email,
                            "ახლა",
                        ),
                        ft.Container(height=1, bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.WHITE)),
                        build_activity_row(
                            ft.Icons.PSYCHOLOGY_OUTLINED,
                            "AI მოდელი",
                            "ინტეგრაცია მომზადების ეტაპზეა",
                            "მალე",
                        ),
                    ],
                    spacing=12,
                    tight=True,
                ),
            ),
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=16,
        expand=True,
    )

    # ---------- AI Chat Tab ----------
    chat_messages = ft.ListView(
        expand=True,
        spacing=10,
        auto_scroll=True,
        padding=ft.Padding.only(top=4, bottom=8),
    )

    def make_bubble(text: str, is_user: bool):
        return ft.Row(
            [
                ft.Container(
                    content=ft.Text(
                        text,
                        size=13.5,
                        color=ft.Colors.WHITE,
                    ),
                    padding=ft.Padding.symmetric(horizontal=14, vertical=10),
                    border_radius=ft.BorderRadius.only(
                        top_left=16,
                        top_right=16,
                        bottom_left=16 if is_user else 4,
                        bottom_right=4 if is_user else 16,
                    ),
                    bgcolor=(
                        ft.Colors.INDIGO_500
                        if is_user
                        else ft.Colors.with_opacity(0.12, ft.Colors.WHITE)
                    ),
                    border=(
                        None
                        if is_user
                        else ft.Border.all(1, ft.Colors.with_opacity(0.12, ft.Colors.WHITE))
                    ),
                    max_width=320,
                )
            ],
            alignment=ft.MainAxisAlignment.END if is_user else ft.MainAxisAlignment.START,
        )

    chat_messages.controls.append(
        make_bubble(
            f"გამარჯობა, {display_name}! ეს არის AI ჩატის UI პრევიუ. "
            "მომავალში აქ შეგეძლება რეალურ AI მოდელთან საუბარი.",
            is_user=False,
        )
    )

    chat_input = ft.TextField(
        hint_text="მომწერე შეტყობინება...",
        expand=True,
        border_radius=20,
        filled=True,
        height=46,
        text_size=13.5,
        bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.WHITE),
        border_color=ft.Colors.with_opacity(0.14, ft.Colors.WHITE),
        focused_border_color=ft.Colors.INDIGO_300,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=10),
    )

    def send_demo_message(prompt_text: str | None = None):
        raw_text = prompt_text if prompt_text is not None else (chat_input.value or "")
        text = raw_text.strip()
        if not text:
            return
        chat_messages.controls.append(make_bubble(text, is_user=True))
        chat_messages.controls.append(
            make_bubble(
                "შეტყობინება მიღებულია. რეალური AI პასუხებისთვის შემდეგ ეტაპზე მოდელს მივაერთებთ.",
                is_user=False,
            )
        )
        if prompt_text is None:
            chat_input.value = ""
        page.update()

    chat_input.on_submit = lambda e: send_demo_message()

    def build_prompt_chip(label: str):
        return ft.Container(
            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
            border_radius=16,
            bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.INDIGO_300),
            border=ft.Border.all(1, ft.Colors.with_opacity(0.20, ft.Colors.INDIGO_200)),
            ink=True,
            on_click=lambda e: send_demo_message(label),
            content=ft.Text(label, size=11.5, color=ft.Colors.INDIGO_100),
        )

    chat_view = ft.Column(
        [
            glass_card(
                radius=18,
                padding=ft.Padding.symmetric(horizontal=14, vertical=12),
                content=ft.Row(
                    [
                        ft.Container(
                            width=38,
                            height=38,
                            border_radius=19,
                            alignment=ft.Alignment(0, 0),
                            bgcolor=ft.Colors.with_opacity(0.25, ft.Colors.INDIGO_400),
                            content=ft.Icon(ft.Icons.AUTO_AWESOME, size=20, color=ft.Colors.INDIGO_100),
                        ),
                        ft.Column(
                            [
                                ft.Text("AI ასისტენტი", size=15, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                                ft.Text("UI დემო რეჟიმი", size=11, color=ft.Colors.INDIGO_200),
                            ],
                            spacing=1,
                            expand=True,
                        ),
                        ft.Container(
                            padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                            border_radius=12,
                            bgcolor=ft.Colors.with_opacity(0.20, ft.Colors.GREEN_400),
                            content=ft.Text("მზად", size=11, color=ft.Colors.GREEN_300, weight=ft.FontWeight.W_600),
                        ),
                    ],
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ),
            ft.Row(
                [
                    build_prompt_chip("რა შეგიძლია?"),
                    build_prompt_chip("იდეა პროექტისთვის"),
                    build_prompt_chip("როგორ მუშაობს?"),
                ],
                spacing=8,
                scroll=ft.ScrollMode.AUTO,
            ),
            chat_messages,
            ft.Row(
                [
                    chat_input,
                    ft.Container(
                        width=46,
                        height=46,
                        border_radius=23,
                        alignment=ft.Alignment(0, 0),
                        bgcolor=ft.Colors.INDIGO_500,
                        ink=True,
                        on_click=lambda e: send_demo_message(),
                        content=ft.Icon(ft.Icons.SEND_ROUNDED, size=20, color=ft.Colors.WHITE),
                    ),
                ],
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        ],
        spacing=12,
        expand=True,
    )

    # ---------- Scanner Tab ----------
    def build_step_row(number: str, title: str, subtitle: str):
        return ft.Row(
            [
                ft.Container(
                    width=30,
                    height=30,
                    border_radius=15,
                    alignment=ft.Alignment(0, 0),
                    bgcolor=ft.Colors.with_opacity(0.24, ft.Colors.PURPLE_400),
                    content=ft.Text(number, size=13, weight=ft.FontWeight.BOLD, color=ft.Colors.PURPLE_100),
                ),
                ft.Column(
                    [
                        ft.Text(title, size=13.5, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE),
                        ft.Text(subtitle, size=11.5, color=ft.Colors.GREY_400),
                    ],
                    spacing=1,
                    expand=True,
                ),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    scanner_view = ft.Column(
        [
            ft.Text("სურათის AI ანალიზი", size=22, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
            ft.Text(
                "გადაიღე ან ატვირთე ფოტო AI მოდელით შესამოწმებლად.",
                size=13,
                color=ft.Colors.GREY_400,
            ),
            ft.Container(
                padding=ft.Padding.symmetric(horizontal=20, vertical=34),
                border_radius=24,
                bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.WHITE),
                border=ft.Border.all(1.5, ft.Colors.with_opacity(0.22, ft.Colors.INDIGO_300)),
                alignment=ft.Alignment(0, 0),
                content=ft.Column(
                    [
                        ft.Container(
                            width=74,
                            height=74,
                            border_radius=37,
                            alignment=ft.Alignment(0, 0),
                            bgcolor=ft.Colors.with_opacity(0.20, ft.Colors.INDIGO_400),
                            content=ft.Icon(ft.Icons.IMAGE_SEARCH_OUTLINED, size=36, color=ft.Colors.INDIGO_200),
                        ),
                        ft.Text(
                            "ფოტო არ არის არჩეული",
                            size=16,
                            weight=ft.FontWeight.W_600,
                            color=ft.Colors.WHITE,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        ft.Text(
                            "მხარდაჭერილია JPG და PNG ფორმატები",
                            size=12,
                            color=ft.Colors.GREY_400,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        ft.Container(height=6),
                        ft.Row(
                            [
                                ft.Button(
                                    expand=True,
                                    height=44,
                                    on_click=lambda e: show_info("კამერის ინტეგრაცია შემდეგ ეტაპზე დაემატება"),
                                    style=ft.ButtonStyle(
                                        bgcolor=ft.Colors.INDIGO_500,
                                        color=ft.Colors.WHITE,
                                        shape=ft.RoundedRectangleBorder(radius=14),
                                    ),
                                    content=ft.Row(
                                        [
                                            ft.Icon(ft.Icons.CAMERA_ALT_OUTLINED, size=18),
                                            ft.Text("კამერა", size=13, weight=ft.FontWeight.W_600),
                                        ],
                                        alignment=ft.MainAxisAlignment.CENTER,
                                        spacing=6,
                                    ),
                                ),
                                ft.Button(
                                    expand=True,
                                    height=44,
                                    on_click=lambda e: show_info("გალერეის ინტეგრაცია შემდეგ ეტაპზე დაემატება"),
                                    style=ft.ButtonStyle(
                                        bgcolor=ft.Colors.with_opacity(0.14, ft.Colors.WHITE),
                                        color=ft.Colors.WHITE,
                                        shape=ft.RoundedRectangleBorder(radius=14),
                                    ),
                                    content=ft.Row(
                                        [
                                            ft.Icon(ft.Icons.PHOTO_LIBRARY_OUTLINED, size=18),
                                            ft.Text("გალერეა", size=13, weight=ft.FontWeight.W_600),
                                        ],
                                        alignment=ft.MainAxisAlignment.CENTER,
                                        spacing=6,
                                    ),
                                ),
                            ],
                            spacing=10,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=10,
                    tight=True,
                ),
            ),
            ft.Text("როგორ მუშაობს", size=15, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE),
            glass_card(
                content=ft.Column(
                    [
                        build_step_row("1", "აირჩიე სურათი", "გადაიღე კამერით ან აირჩიე გალერეიდან"),
                        build_step_row("2", "AI ანალიზი", "მოდელი სწრაფად დაამუშავებს გამოსახულებას"),
                        build_step_row("3", "მიიღე შედეგი", "ნახე დეტალური პასუხი და სანდოობის მაჩვენებელი"),
                    ],
                    spacing=14,
                    tight=True,
                ),
            ),
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=16,
        expand=True,
    )

    # ---------- Profile Tab ----------
    def build_setting_row(icon, title, trailing, on_click=None):
        return ft.Container(
            padding=ft.Padding.symmetric(horizontal=4, vertical=6),
            border_radius=12,
            ink=on_click is not None,
            on_click=on_click,
            content=ft.Row(
                [
                    ft.Container(
                        width=34,
                        height=34,
                        border_radius=10,
                        alignment=ft.Alignment(0, 0),
                        bgcolor=ft.Colors.with_opacity(0.14, ft.Colors.INDIGO_300),
                        content=ft.Icon(icon, size=18, color=ft.Colors.INDIGO_200),
                    ),
                    ft.Text(title, size=14, color=ft.Colors.WHITE, expand=True),
                    trailing,
                ],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

    notifications_switch = ft.Switch(
        value=True,
        active_color=ft.Colors.INDIGO_300,
        on_change=lambda e: show_info(
            "შეტყობინებები ჩართულია" if e.control.value else "შეტყობინებები გამორთულია"
        ),
    )

    dark_mode_switch = ft.Switch(
        value=True,
        active_color=ft.Colors.INDIGO_300,
        on_change=lambda e: show_info("ამჟამად ხელმისაწვდომია მხოლოდ მუქი თემა"),
    )

    profile_view = ft.Column(
        [
            ft.Text("პროფილი", size=22, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
            glass_card(
                radius=24,
                padding=ft.Padding.all(20),
                content=ft.Column(
                    [
                        ft.Container(
                            width=76,
                            height=76,
                            border_radius=38,
                            alignment=ft.Alignment(0, 0),
                            gradient=ft.LinearGradient(
                                begin=ft.Alignment(-1, -1),
                                end=ft.Alignment(1, 1),
                                colors=[ft.Colors.INDIGO_400, ft.Colors.PURPLE_500],
                            ),
                            content=ft.Text(
                                avatar_letter,
                                size=30,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.WHITE,
                            ),
                        ),
                        ft.Text(display_name, size=19, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ft.Text(display_email, size=13, color=ft.Colors.GREY_400),
                        ft.Container(
                            padding=ft.Padding.symmetric(horizontal=12, vertical=5),
                            border_radius=16,
                            bgcolor=ft.Colors.with_opacity(0.18, ft.Colors.GREEN_400),
                            content=ft.Row(
                                [
                                    ft.Icon(ft.Icons.VERIFIED_ROUNDED, size=15, color=ft.Colors.GREEN_300),
                                    ft.Text(
                                        "ვერიფიცირებული ანგარიში",
                                        size=11.5,
                                        weight=ft.FontWeight.W_600,
                                        color=ft.Colors.GREEN_200,
                                    ),
                                ],
                                spacing=5,
                                tight=True,
                            ),
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                    tight=True,
                ),
            ),
            ft.Text("პარამეტრები", size=15, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE),
            glass_card(
                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                content=ft.Column(
                    [
                        build_setting_row(
                            ft.Icons.NOTIFICATIONS_OUTLINED,
                            "შეტყობინებები",
                            notifications_switch,
                        ),
                        ft.Container(height=1, bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.WHITE)),
                        build_setting_row(
                            ft.Icons.DARK_MODE_OUTLINED,
                            "მუქი თემა",
                            dark_mode_switch,
                        ),
                        ft.Container(height=1, bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.WHITE)),
                        build_setting_row(
                            ft.Icons.LANGUAGE,
                            "ენა",
                            ft.Text("ქართული", size=13, color=ft.Colors.INDIGO_200),
                            on_click=lambda e: show_info("ენის არჩევა შემდეგ ეტაპზე დაემატება"),
                        ),
                        ft.Container(height=1, bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.WHITE)),
                        build_setting_row(
                            ft.Icons.INFO_OUTLINE,
                            "ვერსია",
                            ft.Text("v0.1.0", size=13, color=ft.Colors.GREY_400),
                        ),
                    ],
                    spacing=4,
                    tight=True,
                ),
            ),
            ft.Container(height=4),
            ft.Button(
                height=48,
                width=float("inf"),
                on_click=lambda e: on_back(),
                style=ft.ButtonStyle(
                    bgcolor=ft.Colors.with_opacity(0.18, ft.Colors.RED_400),
                    color=ft.Colors.RED_200,
                    shape=ft.RoundedRectangleBorder(radius=14),
                ),
                content=ft.Row(
                    [
                        ft.Icon(ft.Icons.LOGOUT, size=18),
                        ft.Text("გასვლა", size=15, weight=ft.FontWeight.BOLD),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=8,
                ),
            ),
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=14,
        expand=True,
    )

    views = [home_view, chat_view, scanner_view, profile_view]
    content_host = ft.Container(content=views[0], expand=True)

    # ---------- Bottom Navigation Bar ----------
    nav_specs = [
        (ft.Icons.HOME, ft.Icons.HOME_OUTLINED, "მთავარი"),
        (ft.Icons.CHAT_BUBBLE, ft.Icons.CHAT_BUBBLE_OUTLINE, "ჩატი"),
        (ft.Icons.DOCUMENT_SCANNER, ft.Icons.DOCUMENT_SCANNER_OUTLINED, "სკანერი"),
        (ft.Icons.PERSON, ft.Icons.PERSON_OUTLINE, "პროფილი"),
    ]
    nav_items = []
    nav_controls = []

    for idx, (active_icon, inactive_icon, text) in enumerate(nav_specs):
        is_active = idx == 0
        icon_ctrl = ft.Icon(
            active_icon if is_active else inactive_icon,
            size=21,
            color=ft.Colors.INDIGO_200 if is_active else ft.Colors.GREY_400,
        )
        label_ctrl = ft.Text(
            text,
            size=11,
            color=ft.Colors.WHITE if is_active else ft.Colors.GREY_400,
            weight=ft.FontWeight.W_600 if is_active else ft.FontWeight.NORMAL,
        )
        pill_ctrl = ft.Container(
            width=48,
            height=30,
            border_radius=15,
            alignment=ft.Alignment(0, 0),
            bgcolor=(
                ft.Colors.with_opacity(0.24, ft.Colors.INDIGO_400)
                if is_active
                else ft.Colors.TRANSPARENT
            ),
            content=icon_ctrl,
        )
        nav_items.append(
            {
                "active_icon": active_icon,
                "inactive_icon": inactive_icon,
                "icon": icon_ctrl,
                "label": label_ctrl,
                "pill": pill_ctrl,
            }
        )
        nav_controls.append(
            ft.Container(
                expand=True,
                padding=ft.Padding.symmetric(vertical=6),
                border_radius=16,
                ink=True,
                on_click=lambda e, i=idx: switch_tab(i),
                content=ft.Column(
                    [pill_ctrl, label_ctrl],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=3,
                    tight=True,
                ),
            )
        )

    bottom_nav = ft.Container(
        padding=ft.Padding.symmetric(horizontal=8, vertical=6),
        border_radius=22,
        bgcolor=ft.Colors.with_opacity(0.10, ft.Colors.WHITE),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.14, ft.Colors.WHITE)),
        content=ft.Row(nav_controls, alignment=ft.MainAxisAlignment.SPACE_AROUND),
    )

    shell = ft.Container(
        expand=True,
        max_width=480,
        padding=ft.Padding.only(left=16, right=16, top=22, bottom=14),
        content=ft.Column(
            [
                content_host,
                bottom_nav,
            ],
            spacing=12,
            expand=True,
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
        content=shell,
    )

    page.clean()
    page.add(background)
