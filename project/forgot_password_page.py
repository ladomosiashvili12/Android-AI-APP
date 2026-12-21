import hmac
import time
import flet as ft
from check_login import check_email, check_password, generate_code, send_code_async
from customer_db import email_exists, update_password


# აღდგენის კოდის მოქმედების ვადა წამებში (600 წამი = 10 წუთი)
CODE_TTL_SECONDS = 600
# არასწორი კოდის შეყვანის მაქსიმალური დასაშვები მცდელობები
MAX_CODE_ATTEMPTS = 7


# პაროლის აღდგენის 3-ეტაპიანი გვერდი:
# 1) ელ-ფოსტის შემოწმება და კოდის გაგზავნა, 2) კოდის დადასტურება, 3) ახალი პაროლის დაყენება.
def forgot_password_page(page: ft.Page, on_back):
    """3-step password reset flow: email lookup, OTP check, new password."""

    # დამხმარე ფუნქცია: ქმნის ერთნაირი დიზაინის შეყვანის ველს (TextField)
    def make_field(label, icon, password=False, reveal=False):
        return ft.TextField(
            label=label,
            prefix_icon=icon,
            password=password,
            can_reveal_password=reveal,
            border_radius=14,
            filled=True,
            height=52,
            text_size=14,
            border_color=ft.Colors.with_opacity(0.12, "#E8E4D9"),
            bgcolor=ft.Colors.with_opacity(0.08, "#E8E4D9"),
            focused_border_color="#C99D4E",
        )

    email_field = make_field("ელ-ფოსტა", ft.Icons.EMAIL_OUTLINED)
    code_field = make_field("აღდგენის კოდი", ft.Icons.LOCK_OUTLINE)
    new_password = make_field("ახალი პაროლი", ft.Icons.LOCK_OUTLINED, password=True, reveal=True)
    confirm_password = make_field("გაიმეორე ახალი პაროლი", ft.Icons.LOCK_OUTLINED, password=True, reveal=True)

    code_field.visible = False
    new_password.visible = False
    confirm_password.visible = False

    subtitle = ft.Text(
        "შეიყვანე რეგისტრირებული ელ-ფოსტა აღდგენის კოდის მისაღებად",
        size=13,
        color="#A8AE9F",
        text_align=ft.TextAlign.CENTER,
    )

    # აღდგენის პროცესის მიმდინარე მდგომარეობა (ეტაპი, მეილი, გაგზავნილი კოდი, ვადა, მცდელობები)
    state = {
        "step": 1,
        "email": None,
        "code": None,
        "expires_at": None,
        "attempts": 0,
    }

    # ეკრანის ქვემოთ აჩვენებს მოკლე შეტყობინებას (SnackBar)
    def show_message(text: str):
        page.show_dialog(ft.SnackBar(ft.Text(text)))

    # მთავარი ღილაკის დაჭერის დამმუშავებელი: მოქმედებს მიმდინარე ეტაპის (step) მიხედვით
    def on_action_click(e):
        # ეტაპი 1: ამოწმებს ელ-ფოსტას ბაზაში და ასინქრონულად აგზავნის 6-ნიშნა აღდგენის კოდს
        if state["step"] == 1:
            raw_email = (email_field.value or "").strip().lower()
            if not raw_email:
                show_message("გთხოვთ შეიყვანოთ ელ-ფოსტა")
                return

            email_check = check_email(raw_email)
            if email_check is not True:
                show_message(email_check)
                return

            if not email_exists(raw_email):
                show_message("ამ ელ-ფოსტით მომხმარებელი არ მოიძებნა")
                return

            code = generate_code()
            email_field.disabled = True
            action_btn.disabled = True
            action_btn.content = ft.Row(
                [
                    ft.ProgressRing(width=18, height=18, stroke_width=2, color="#F4F1E8"),
                    ft.Text("იგზავნება...", size=15, weight=ft.FontWeight.BOLD),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=8,
            )
            page.update()

            # კოდს ვგზავნით ფონურ ნაკადში, რომ ინტერფეისი (UI) არ გაიყინოს
            async def send_reset_code():
                try:
                    ok = await send_code_async(
                        raw_email,
                        code,
                        subject="პაროლის აღდგენის კოდი",
                        body=f"თქვენი პაროლის აღდგენის კოდია: {code}",
                    )
                except Exception:
                    ok = False

                if background not in page.controls:
                    return

                action_btn.disabled = False
                if ok:
                    state["step"] = 2
                    state["email"] = raw_email
                    state["code"] = code
                    state["expires_at"] = time.monotonic() + CODE_TTL_SECONDS
                    state["attempts"] = 0
                    code_field.visible = True
                    subtitle.value = "შეიყვანე ელ-ფოსტაზე მიღებული 6-ნიშნა კოდი"
                    action_btn.content = ft.Text("კოდის შემოწმება", size=15, weight=ft.FontWeight.BOLD)
                    page.update()
                    show_message("აღდგენის კოდი გაიგზავნა ელ-ფოსტაზე")
                else:
                    email_field.disabled = False
                    action_btn.content = ft.Text("კოდის გაგზავნა", size=15, weight=ft.FontWeight.BOLD)
                    page.update()
                    show_message("მეილის გაგზავნა ვერ მოხერხდა")

            page.run_task(send_reset_code)
            return

        # ეტაპი 2: ამოწმებს კოდის ვადას, მცდელობების რაოდენობას და თვითონ კოდს
        if state["step"] == 2:
            if state["expires_at"] is None or time.monotonic() > state["expires_at"]:
                state["step"] = 1
                state["code"] = None
                state["expires_at"] = None
                state["attempts"] = 0
                email_field.disabled = False
                code_field.value = ""
                code_field.visible = False
                subtitle.value = "კოდს ვადა გაუვიდა — თავიდან გააგზავნე"
                action_btn.content = ft.Text("კოდის გაგზავნა", size=15, weight=ft.FontWeight.BOLD)
                page.update()
                show_message("კოდს ვადა გაუვიდა, სცადეთ თავიდან")
                return

            entered_code = (code_field.value or "").strip()
            if not entered_code:
                show_message("გთხოვთ შეიყვანოთ აღდგენის კოდი")
                return

            if not hmac.compare_digest(entered_code, state["code"]):
                state["attempts"] += 1
                if state["attempts"] >= MAX_CODE_ATTEMPTS:
                    state["step"] = 1
                    state["code"] = None
                    state["expires_at"] = None
                    state["attempts"] = 0
                    email_field.disabled = False
                    code_field.value = ""
                    code_field.visible = False
                    subtitle.value = "ზედმეტი მცდელობა — თავიდან გააგზავნე კოდი"
                    action_btn.content = ft.Text("კოდის გაგზავნა", size=15, weight=ft.FontWeight.BOLD)
                    page.update()
                    show_message("მცდელობების ლიმიტი ამოიწურა, მოითხოვეთ ახალი კოდი")
                else:
                    show_message("კოდი არასწორია")
                return

            state["step"] = 3
            state["code"] = None
            code_field.disabled = True
            new_password.visible = True
            confirm_password.visible = True
            subtitle.value = "დააყენე ახალი პაროლი"
            action_btn.content = ft.Text("პაროლის შეცვლა", size=15, weight=ft.FontWeight.BOLD)
            page.update()
            show_message("კოდი დადასტურდა, შეიყვანეთ ახალი პაროლი")
            return

        # ეტაპი 3: ამოწმებს ახალ პაროლს, ინახავს ბაზაში და აბრუნებს Login გვერდზე
        if state["step"] == 3:
            if not new_password.value or not confirm_password.value:
                show_message("გთხოვთ შეავსოთ ორივე პაროლის ველი")
                return

            pwd_check = check_password(new_password.value)
            if pwd_check is not True:
                show_message(pwd_check)
                return

            if new_password.value != confirm_password.value:
                show_message("პაროლები არ ემთხვევა")
                return

            if update_password(state["email"], new_password.value):
                show_message("პაროლი წარმატებით შეიცვალა ✅")
                on_back()
            else:
                show_message("პაროლის შეცვლა ვერ მოხერხდა")

    # მთავარი მოქმედების ღილაკი (ტექსტი იცვლება ეტაპების მიხედვით)
    action_btn = ft.Button(
        content=ft.Text("კოდის გაგზავნა", size=15, weight=ft.FontWeight.BOLD),
        on_click=on_action_click,
        height=48,
        width=float("inf"),
        style=ft.ButtonStyle(
            bgcolor="#4A7C44",
            color="#F4F1E8",
            shape=ft.RoundedRectangleBorder(radius=14),
        ),
    )

    # უკან დაბრუნების ბმული Login გვერდზე გადასასვლელად
    back_row = ft.Row(
        [
            ft.Text("გახსოვს პაროლი?", size=13, color="#A8AE9F"),
            ft.TextButton(
                content=ft.Text("შესვლა", size=13, color="#D8B064"),
                on_click=lambda e: on_back(),
                style=ft.ButtonStyle(
                    padding=ft.Padding.symmetric(horizontal=4, vertical=0)
                ),
            ),
        ],
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=2,
    )

    # ცენტრალური ბარათი აღდგენის ფორმის ელემენტებით
    card = ft.Container(
        width=400,
        padding=ft.Padding.symmetric(horizontal=20, vertical=26),
        border_radius=24,
        bgcolor=ft.Colors.with_opacity(0.14, "#DCE2D0"),
        shadow=ft.BoxShadow(
            blur_radius=36,
            color=ft.Colors.with_opacity(0.45, "#050806"),
        ),
        content=ft.Column(
            [
                ft.Icon(ft.Icons.LOCK_RESET, size=56, color="#D8B064"),
                ft.Text(
                    "პაროლის აღდგენა",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                subtitle,
                ft.Container(height=4),
                email_field,
                code_field,
                new_password,
                confirm_password,
                action_btn,
                back_row,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
            tight=True,
        ),
    )

    # გრადიენტული ფონი (მონადირე-მეთევზის მუქი პალიტრა)
    background = ft.Container(
        expand=True,
        padding=ft.Padding.symmetric(horizontal=16, vertical=28),
        alignment=ft.Alignment(0, 0),
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
            colors=["#1F3322", "#142420", "#0B100C"],
        ),
        content=ft.Column(
            [card],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
    )

    page.title = "პაროლის აღდგენა"
    page.clean()
    page.add(background)
