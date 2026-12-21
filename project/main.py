import flet as ft
import customer_db as db
from register_page import register_page 
from main_window import main_window 
from customer_db import check_login

def main(page: ft.Page):
    # ---------- გვერდის პარამეტრები ----------
    page.title = "Log in"                    # ფანჯრის სათაური
    page.theme_mode = ft.ThemeMode.DARK      # მუქი თემა
    page.padding = 0                         # გვერდის ზედმეტი დაშორებები გამორთულია
    page.bgcolor = ft.Colors.BLACK           # გვერდის ფონი შავია

    # ---------- ველები ----------

    # დამხმარე ფუნქცია: ერთი ტიპის შეყვანის ველს (TextField) ქმნის.
    # ორი ველი (ელ-ფოსტა და პაროლი) ერთნაირი დიზაინისაა, ამიტომ
    # დიზაინს ორჯერ აღარ ვწერთ და ვიყენებთ ამ ფუნქციას.
    # პარამეტრები: label - ველის სახელი, icon - ხატულა მარცხნივ,
    # password - ასოები წერტილებით დაიფაროს თუ არა,
    # reveal - გამოჩნდეს თუ არა "თვალის" ღილაკი პაროლის საჩვენებლად
    def make_field(label, icon, password=False, reveal=False):
        return ft.TextField(
            label=label,                      # წარწერა ველზე
            prefix_icon=icon,                 # ხატულა ველის დასაწყისში
            password=password,                # პაროლის რეჟიმი
            can_reveal_password=reveal,       # პაროლის გამოჩენის ღილაკი
            border_radius=14,                 # მომრგვალებული კუთხეები
            filled=True,                      # ველის შიგნით ფონის შევსება
            height=52,                        # სიმაღლე
            text_size=14,                     # ტექსტის ზომა
            # ჩარჩოს ფერი: თეთრი, 12% გამჭვირვალობით
            border_color=ft.Colors.with_opacity(0.12, ft.Colors.WHITE),
            # ველის ფონი: თეთრი, 8% გამჭვირვალობით
            bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.WHITE),
            # ჩარჩოს ფერი, როცა ველზე დაწკაპებულია
            border=ft.Colors.INDIGO_300,
        )

    # ელ-ფოსტის ველი (ჩვეულებრივი ტექსტის ველი)
    email = make_field("ელ-ფოსტა", ft.Icons.EMAIL_OUTLINED)
    # პაროლის ველი (ასოები დაფარულია, თვალის ღილაკით შეიძლება გამოჩენა)
    password = make_field("პაროლი", ft.Icons.LOCK_OUTLINE, password=True, reveal=True)

    # "დამიმახსოვრე" ჩექბოქსი. value=False ნიშნავს, რომ თავიდან მონიშნული არ არის
    remember_value = ft.Checkbox(
        value=False,
        # მონიშნულ მდგომარეობაში (SELECTED) ფერი იქნება ინდიგო
        fill_color={ft.ControlState.SELECTED: ft.Colors.INDIGO_400},
    )

    # ხაზი, სადაც მარცხნივ არის "დამიმახსოვრე", მარჯვნივ "დაგავიწყდა პაროლი?"
    remember_row = ft.Row(
        [
            # მარცხენა ნაწილი: ჩექბოქსი + მისი წარწერა ერთად
            ft.Row(
                [
                    remember_value,
                    ft.Text(
                        "დამიმახსოვრე",
                        size=12,
                        max_lines=1,                        # მხოლოდ ერთ ხაზზე
                        overflow=ft.TextOverflow.ELLIPSIS,  # თუ არ ეტევა, ბოლოში "..." გამოჩნდება
                    ),
                ],
                spacing=0,                                  # ჩექბოქსსა და ტექსტს შორის დაშორება არ არის
                expand=True,                                # დაიკავოს მაქსიმალური ადგილი მარცხნივ
                vertical_alignment=ft.CrossAxisAlignment.CENTER,  # ვერტიკალურად ცენტრში
            ),
            # მარჯვენა ნაწილი: "დაგავიწყდა პაროლი?" (დაწკაპებადი ტექსტი)
            ft.TextButton(
                content=ft.Text(
                    "დაგავიწყდა პაროლი?",
                    size=11.5,
                    color=ft.Colors.INDIGO_200,
                    max_lines=1,
                    no_wrap=True,                           # ტექსტი არ გადავიდეს ახალ ხაზზე
                ),
                style=ft.ButtonStyle(
                    # ღილაკის შიდა დაშორებები მინიმალურია, რომ ადგილი დაიზოგოს
                    padding=ft.Padding.symmetric(horizontal=2, vertical=0),
                ),
            ),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,       # ერთი მარცხნივ, მეორე მარჯვნივ
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=4,
    )
    
    
    # --------- login-ის შემოწმება ----------
    def on_login_click(e):
        if not email.value or not password.value:
            page.show_dialog(ft.SnackBar(ft.Text("გთხოვთ შეავსოთ ყველა ველი")))
            return
        user_email = email.value.strip().lower()
        if not db.check_login(user_email, password.value):
            page.show_dialog(ft.SnackBar(ft.Text("მეილი ან პაროლი არასწორია")))
        else:
            user = db.get_user(user_email)
            password.value = ""
            main_window(
                page,
                go_back,
                user_name=user["name"] if user else None,
                user_email=user["email"] if user else user_email,
            )


    # ---------- ღილაკები ----------
    # მთავარი "შესვლა" ღილაკი
    login_btn = ft.Button(
        content=ft.Text("შესვლა", size=15, weight=ft.FontWeight.BOLD),
        height=48,
        width=float("inf"),
        on_click=on_login_click,       
        style=ft.ButtonStyle(
            bgcolor=ft.Colors.INDIGO_500,        # ღილაკის ფონის ფერი
            color=ft.Colors.WHITE,               # ტექსტის ფერი
            shape=ft.RoundedRectangleBorder(radius=14),  
        ),
    )

    # დამხმარე ფუნქცია: Google/Facebook ტიპის ღილაკს ქმნის (ხატულა + ტექსტი).
    # ორი ღილაკი ერთნაირი დიზაინისაა, ამიტომ ისევ ფუნქციას ვიყენებთ
    def social_button(icon, text):
        return ft.Container(
            expand=True,                         # ორი ღილაკი სივრცეს თანაბრად გაინაწილებს
            height=44,
            border_radius=12,
            bgcolor=ft.Colors.with_opacity(0.06, ft.Colors.WHITE),
            # ჩარჩო; hasattr შემოწმება იცავს კოდს, თუ Flet-ის ვერსიაში ft.Border არ არსებობს
            border=ft.Border.all(1, ft.Colors.with_opacity(0.18, ft.Colors.WHITE))
            if hasattr(ft, "Border")
            else None,
            alignment=ft.Alignment(0, 0),        # შიგთავსი ზუსტად ცენტრში
            ink=True,                            # დაჭერისას ტალღის ეფექტი
            content=ft.Row(
                [
                    ft.Icon(icon, size=18, color=ft.Colors.WHITE),
                    ft.Text(text, size=13, weight=ft.FontWeight.W_500),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=6,
            ),
        )

        # ---------- გვერდების გადართვა ----------
    def go_back():
        # რეგისტრაციის ან მთავარი გვერდიდან შესვლის გვერდზე დაბრუნება
        page.title = "Log in"
        page.clean()
        page.add(background)

    def open_register(e):
        # შესვლის გვერდიდან რეგისტრაციის გვერდზე გადასვლა
        register_page(page, go_back)


    # დამხმარე ფუნქცია: თხელი ჰორიზონტალური ხაზი (1 პიქსელის სიმაღლის კონტეინერი)
    def make_line():
        return ft.Container(
            height=1,
            expand=True,                         # დაიკავოს ხელმისაწვდომი სიგანე
            bgcolor=ft.Colors.with_opacity(0.18, ft.Colors.WHITE),
        )

    # გამყოფი: ხაზი — "ან" — ხაზი
    divider = ft.Row(
        [make_line(), ft.Text("ან", size=12, color=ft.Colors.GREY_400), make_line()],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=10,
    )

    # ---------- ბარათი ----------

    # ცენტრალური ბარათი (მინის ეფექტის მქონე კონტეინერი), რომელშიც
    # ყველა ელემენტი ზემოდან ქვემოთ ზის
    card = ft.Container(
        width=400,                               # ბარათის სიგანე
        padding=ft.Padding.symmetric(horizontal=20, vertical=26),  # შიდა დაშორებები
        border_radius=24,
        bgcolor=ft.Colors.with_opacity(0.14, ft.Colors.WHITE),     # ნახევრად გამჭვირვალე ფონი
        border=ft.Border.all(1, ft.Colors.with_opacity(0.16, ft.Colors.WHITE))
        if hasattr(ft, "Border")
        else None,
        # ჩრდილი ბარათის გარშემო
        shadow=ft.BoxShadow(
            blur_radius=36,
            color=ft.Colors.with_opacity(0.45, ft.Colors.BLACK),
        ),
        # ბარათის შიგთავსი: ვერტიკალური სვეტი, ელემენტები ზემოდან ქვემოთ
        content=ft.Column(
            [
                # ზედა დიდი ხატულა (ანგარიშის ხატი)
                ft.Icon(ft.Icons.ACCOUNT_CIRCLE, size=56, color=ft.Colors.INDIGO_200),
                # მისალმების სათაური
                ft.Text(
                    "კეთილი იყოს შენი მობრძანება",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                # პატარა ქვესათაური
                ft.Text(
                    "შედი შენს ანგარიშში",
                    size=13,
                    color=ft.Colors.GREY_400,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=4),          # პატარა ცარიელი ადგილი (დაშორებისთვის)
                email,                           # ელ-ფოსტის ველი (ზემოთ შექმნილი)
                password,                        # პაროლის ველი (ზემოთ შექმნილი)
                remember_row,                    # "დამიმახსოვრე" + "დაგავიწყდა პაროლი?"
                login_btn,                       # "შესვლა" ღილაკი
                divider,                         # "ან" გამყოფი
                # ორი სოციალური ღილაკი გვერდიგვერდ
                ft.Row(
                    [
                        social_button(ft.Icons.G_MOBILEDATA, "Google"),
                        social_button(ft.Icons.FACEBOOK, "Facebook"),
                    ],
                    spacing=10,
                ),
                # ბოლო ხაზი: "არ გაქვს ანგარიში?" + "რეგისტრაცია"
                # (რეგისტრაციის ღილაკს ჯერ on_click არ აქვს)
                ft.Row(
                    [
                        ft.Text("არ გაქვს ანგარიში?", size=13, color=ft.Colors.GREY_400),
                        ft.TextButton(
                            content=ft.Text(
                                "რეგისტრაცია", size=13, color=ft.Colors.INDIGO_200
                            ),
                            on_click=open_register,
                            style=ft.ButtonStyle(
                                padding=ft.Padding.symmetric(horizontal=4, vertical=0)
                            ),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=2,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,  # ყველაფერი ჰორიზონტალურად ცენტრში
            spacing=12,                          # ელემენტებს შორის დაშორება
            tight=True,                          # სვეტი მხოლოდ საჭირო სიმაღლეს იკავებს
        ),
    )

    # ფონი: მთელ ეკრანს ავსებს, აქვს გრადიენტი, ბარათს კი შუაში ათავსებს
    background = ft.Container(
        expand=True,                             # მთელი ეკრანის დაკავება
        padding=ft.Padding.symmetric(horizontal=16, vertical=28),
        alignment=ft.Alignment(0, 0),            # შიგთავსი ცენტრში
        # გრადიენტი: ზედა მარცხენა კუთხიდან ქვედა მარჯვნისკენ,
        # ფერები: მუქი ინდიგო -> მუქი იისფერი -> შავი
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
            colors=[ft.Colors.INDIGO_900, ft.Colors.PURPLE_900, ft.Colors.BLACK],
        ),
        # ბარათი სვეტშია ჩადებული, რომ პატარა ეკრანზე (ან კლავიატურის გამოჩენისას)
        # შეიძლებოდეს გადახვევა (scroll)
        content=ft.Column(
            [card],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,           # საჭიროების შემთხვევაში ჩნდება გადახვევა
            expand=True,
        ),
    )

    # ბოლოს მთელ ფონს (და მასში ბარათს) ვამატებთ გვერდზე, რომ ეკრანზე გამოჩნდეს
    page.add(background)


# აპის გაშვება: Flet-ს ვეუბნებით, რომ main ფუნქცია გაუშვას
ft.run(main)