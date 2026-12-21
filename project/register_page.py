import flet as ft
from check_login import check_password, check_email, generate_code, send_code_async
from main_window import main_window
from customer_db import register_user, email_exists

# ------------------------------ რეგისტრაციის გვერდი ------------------------------
def register_page(page: ft.Page, on_back):

    def make_field(label, icon, password=False, reveal=False):
        return ft.TextField(
            label = label,
            prefix_icon = icon,
            password = password,
            can_reveal_password = reveal,
            border_radius = 14,
            filled = True,
            height = 52,
            text_size = 14,
            border_color = ft.Colors.with_opacity(0.12, ft.Colors.WHITE),
            bgcolor = ft.Colors.with_opacity(0.08, ft.Colors.WHITE),
            border=ft.Colors.INDIGO_300,
        )
    
    nick_name = make_field("სახელი", ft.Icons.PERSON_OUTLINED)
    email = make_field("ელ-ფოსტა", ft.Icons.EMAIL_OUTLINED)
    password = make_field("პაროლი", ft.Icons.LOCK_OUTLINED, password=True, reveal=True)
    confirm = make_field("გაიმეორე პაროლი", ft.Icons.LOCK_OUTLINED, password=True, reveal=True)
    code_field = make_field("ვერიფიკაციის კოდი", ft.Icons.LOCK_OUTLINE)
    code_field.visible = False
    sent = {"code": None, "name": None, "email": None, "password": None}


    def on_register_click(e):
        # ეტაპი 2: კოდი უკვე გაგზავნილია, ვამოწმებთ
        if email_exists(email.value.strip().lower()):
            page.show_dialog(ft.SnackBar(ft.Text("მომხმარებელი ამ მეილით უკვე არსებობს")))
            return
        if sent["code"] is not None:
            if code_field.value == sent["code"]:
                # აქ მერე ბაზაში შევინახავთ მომხმარებელს
                if register_user(sent["name"], sent["email"], sent["password"]):
                    page.show_dialog(ft.SnackBar(ft.Text("რეგისტრაცია წარმატებულია ✅")))
                    main_window(
                        page,
                        on_back,
                        user_name=sent["name"],
                        user_email=sent["email"],
                    )  # მთავარი ფანჯრის გახსნა
                else:
                    page.show_dialog(ft.SnackBar(ft.Text("რეგისტრაციის შეცდომა")))
            else:
                page.show_dialog(ft.SnackBar(ft.Text("კოდი არასწორია")))
            return

        # ეტაპი 1: ველების შემოწმება
        if not nick_name.value or not email.value or not password.value or not confirm.value:
            page.show_dialog(ft.SnackBar(ft.Text("შეავსე ყველა ველი")))
            return

        # პაროლის შემოწმება: თუ True-ა, კარგია, სხვა შემთხვევაში შეცდომის ტექსტია
        result = check_password(password.value)
        if result is not True:
            page.show_dialog(ft.SnackBar(ft.Text(result)))
            return

        if password.value != confirm.value:
            page.show_dialog(ft.SnackBar(ft.Text("პაროლები არ ემთხვევა")))
            return

        # მეილის შემოწმება
        result = check_email(email.value)
        if result is not True:
            page.show_dialog(ft.SnackBar(ft.Text(result)))
            return

        # კოდის გაგზავნა მეილზე (UI რომ არ გაიყინოს, იგზავნება ფონურად)
        pending_name = nick_name.value
        pending_email = email.value.strip().lower()
        pending_password = password.value
        code = generate_code()

        nick_name.disabled = True
        email.disabled = True
        password.disabled = True
        confirm.disabled = True
        register_btn.disabled = True
        register_btn.content = ft.Row(
            [
                ft.ProgressRing(width=18, height=18, stroke_width=2, color=ft.Colors.WHITE),
                ft.Text("იგზავნება...", size=15, weight=ft.FontWeight.BOLD),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=8,
        )
        page.update()

        async def send_verification_email():
            try:
                ok = await send_code_async(pending_email, code)
            except Exception:
                ok = False

            if background not in page.controls:
                return

            register_btn.disabled = False
            if ok:
                sent["code"] = code
                sent["name"] = pending_name
                sent["email"] = pending_email
                sent["password"] = pending_password
                code_field.visible = True
                register_btn.content = ft.Text(
                    "დადასტურება", size=15, weight=ft.FontWeight.BOLD
                )
                page.update()
                page.show_dialog(ft.SnackBar(ft.Text("კოდი გაიგზავნა მეილზე")))
            else:
                nick_name.disabled = False
                email.disabled = False
                password.disabled = False
                confirm.disabled = False
                register_btn.content = ft.Text(
                    "რეგისტრაცია", size=15, weight=ft.FontWeight.BOLD
                )
                page.update()
                page.show_dialog(ft.SnackBar(ft.Text("მეილის გაგზავნა ვერ მოხერხდა")))

        page.run_task(send_verification_email)

       # ----- ღილაკები ------
    register_btn = ft.Button(
        content = ft.Text("რეგისტრაცია", size = 15, weight=ft.FontWeight.BOLD),
        on_click = on_register_click,
        height = 48,
        width = float("inf"),
        style = ft.ButtonStyle(
            bgcolor = ft.Colors.INDIGO_500,
            color = ft.Colors.WHITE,
            shape = ft.RoundedRectangleBorder(radius=14)
        ),
    )

    # ----- უკან დაბრუნების ღილაკი ------
    back_row = ft.Row(
        [
            ft.Text("უკვე გაქვს ანგარიში?", size = 13, color=ft.Colors.GREEN_400),
            ft.TextButton(
                content = ft.Text("შესვლა", size = 13, color = (ft.Colors.INDIGO_200)),
                on_click = lambda e: on_back(),
                style = ft.ButtonStyle(
                    padding=ft.Padding.symmetric(horizontal=4, vertical=0)
                ),
            ),
        ],
        alignment = ft.MainAxisAlignment.CENTER,
        spacing = 2,
    )

    # ------ბარათები--------
    card = ft.Container(
        width = 400,
        padding = ft.Padding.symmetric(horizontal=20, vertical=26),
        border_radius = 24,
        bgcolor = ft.Colors.with_opacity(0.14, ft.Colors.WHITE),
        shadow = ft.BoxShadow(
            blur_radius = 36,
            color = ft.Colors.with_opacity(0.45, ft.Colors.BLACK)
        ),
        content=ft.Column(
            [
                ft.Icon(ft.Icons.PERSON_ADD, size=56, color=ft.Colors.INDIGO_200),
                ft.Text(
                    "ახალი ანგარიში",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "შეავსე მონაცემები რეგისტრაციისთვის",
                    size=13,
                    color=ft.Colors.GREY_400,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=4),
                nick_name,
                email,
                password,
                confirm,
                code_field,
                register_btn,
                back_row,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
            tight=True,
        ),
    )

    background = ft.Container(
        expand=True,
        padding=ft.Padding.symmetric(horizontal=16, vertical=28),
        alignment=ft.Alignment(0, 0),
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
            colors=[ft.Colors.INDIGO_900, ft.Colors.PURPLE_900, ft.Colors.BLACK],
        ),
        content=ft.Column(
            [card],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
    )

    # ეკრანს ვასუფთავებთ (შესვლის გვერდი იშლება) და ვამატებთ რეგისტრაციის გვერდს
    page.clean()
    page.add(background)



    