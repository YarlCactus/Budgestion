import flet as ft
import flet_charts as fch
import asyncio
import datetime
import json

async def main(page: ft.Page):

    page.title = "Budgestion"
    page.window.width = 390
    page.window.height = 844
    page.window.resizable = False
    page.theme_mode = ft.ThemeMode.DARK

    page.locale_configuration = ft.LocaleConfiguration(
        supported_locales=[ft.Locale("fr", "FR")],
        current_locale=ft.Locale("fr", "FR")
    )
    page.padding = 20
    
    page.update() 

    DEPENSES = []
    MONTH_BUDGET = []
    CATEGORIES = []
    TEMP = None
    DONE_TUTO = False

    def cat_id_to(id, other):
        for cat in CATEGORIES:
            if cat["id"] == id:
                return cat[other]
     
    async def load_data():
        nonlocal DEPENSES
        nonlocal CATEGORIES
        nonlocal MONTH_BUDGET
        nonlocal DONE_TUTO
        storage = ft.SharedPreferences()
        now = datetime.datetime.now()
        files = await storage.get_keys("")
        
        if files != []:
            DONE_TUTO = True
        
        for file in files:
            if file.startswith("save"):
                save, year_str, month_str = file.split("_")
                if int(month_str) != datetime.datetime.now().month:
                    await storage.remove(file)
        
        await storage.set("tuto", "DONE")
        
        DEPENSES = json.loads(await storage.get(f"save_{datetime.datetime.now().year}_{datetime.datetime.now().month}") or '[]')
        
        CATEGORIES = json.loads(await storage.get(f"categories_settings") or '[{"id": "0", "titre": "Autre", "icon": "QUESTION_MARK", "color": "GREY", "budget": 0}]')
        
        MONTH_BUDGET = json.loads(await storage.get(f"m_budget") or '[]')
    
    def format_date(value: datetime.date):
        mois = [
            "jan.", "fév.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."
        ]
        return f"{value.day} {mois[value.month - 1]} {value.year}"
    
    def generate_id():
        now = datetime.datetime.now()
        return str(f"{now.year}{now.month:02d}{now.day:02d}{now.hour:02d}{now.minute:02d}{now.second:02d}{now.microsecond:06d}")

    notification = ft.Container(
        content=ft.Row(
            controls=[
                ft.Icon(ft.Icons.INFO_ROUNDED, color=ft.Colors.BLUE),
                ft.Text("Notification", weight=ft.FontWeight.BOLD)
            ],
            margin=20
        ),
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
        border_radius=20,
        
        top=20,
        left=20,
        right=20,
        
        animate_opacity=200,
        opacity=0
    )
    page.overlay.append(notification)
    
    async def afficher_notification(icon, color, text):
        notification.content.controls[0].icon = icon
        notification.content.controls[0].color = color
        notification.content.controls[1].value = text
        
        notification.opacity = 1
        page.update()
        
        await asyncio.sleep(2)

        notification.opacity = 0
        page.update()

    def build_app_bar(title):
        return ft.AppBar(
            title = ft.Text(title, weight=ft.FontWeight.BOLD),
            bgcolor = ft.Colors.SURFACE_CONTAINER_HIGHEST,
            center_title = True,
            shape = ft.RoundedRectangleBorder(
                radius = ft.BorderRadius.all(20)
            )
        )
    
    def build_nav_bar(index_actif):
        return ft.Container(
            content=ft.NavigationBar(
                selected_index=index_actif,
                on_change=lambda e: asyncio.create_task(navigate_to(e.control.selected_index)),
                destinations=[
                    ft.NavigationBarDestination(icon=ft.Icons.HOME, label="Accueil"),
                    ft.NavigationBarDestination(icon=ft.Icons.BAR_CHART, label="Stats"),
                    ft.NavigationBarDestination(icon=ft.Icons.MONETIZATION_ON, label="Budget"),
                    ft.NavigationBarDestination(icon=ft.Icons.SETTINGS, label="Paramètres")
                ],
                bgcolor=ft.Colors.TRANSPARENT
            ),
            border_radius=ft.BorderRadius.all(20),
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            padding=ft.Padding.all(10)
        )
    
    def build_add_bar():
        def go_add_depense():
            page.route = "/Ajouter"
            page.views.clear()
            page.views.append(view_ajouter())
            
        return ft.Row(
            controls=[
                ft.IconButton(ft.Icons.APPS, icon_color=ft.Colors.ON_SURFACE, on_click=open_add_cat_dlg, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST),
                ft.IconButton(ft.Icons.ADD, icon_color=ft.Colors.ON_SURFACE, on_click=go_add_depense, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST)
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )    

    def build_depense(depense):
        nonlocal DEPENSES
        cat_id = next((cat["id"] for cat in CATEGORIES if cat["id"] == depense["catégorie"]), "NOT FOUND")
        if cat_id == "NOT FOUND":
            DEPENSES[DEPENSES.index(depense)]["catégorie"] = "0"
        
        return ft.Container(
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            border_radius=ft.BorderRadius.all(20),
            padding=10,
            on_click=lambda e: asyncio.create_task(detail_to(depense["id"])),
            content= ft.Row(
                controls=[
                    ft.Icon(icon=getattr(ft.Icons, cat_id_to(depense["catégorie"], "icon")), color=getattr(ft.Colors, cat_id_to(depense["catégorie"], "color"))),
                    ft.Text(f"{depense["titre"]}", expand=5, text_align=ft.TextAlign.CENTER, overflow=ft.TextOverflow.ELLIPSIS),
                    ft.Text(f"{depense["montant"]:.2f}€", weight=ft.FontWeight.BOLD, expand=4, text_align=ft.TextAlign.RIGHT, overflow=ft.TextOverflow.ELLIPSIS),
                    ft.Text(f"{format_date(datetime.datetime.fromisoformat(depense["date"]).date())}", expand=4, text_align=ft.TextAlign.RIGHT)
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            )
        )
        
    def build_total_depenses():
        total = sum(depense["montant"] for depense in DEPENSES)
        return ft.Container(
            content=ft.Text(f"Total des dépenses :\n{total:.2f}€", size=20, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
            margin=ft.Margin.only(bottom=50),
            alignment=ft.Alignment.CENTER
        )

    def build_budget():
        if MONTH_BUDGET != []:
            res = MONTH_BUDGET[0] - sum(depense["montant"] for depense in DEPENSES)
            if res < 0:
                return ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Text(f"Budget Dépassé de {abs(res):.2f}€", size=15, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER, color=ft.Colors.RED),
                            ],
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                    margin=ft.Margin.only(bottom=50)
                )
            elif res == 0:
                return ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Text(f"Budget épuisé", size=15, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER, color=ft.Colors.ORANGE),
                            ],
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                    margin=ft.Margin.only(bottom=50)
                )
            else:
                return ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text(f"Budget restant : {res:.2f}€", size=15, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER, color=ft.Colors.GREEN)
                        ],
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                    margin=ft.Margin.only(bottom=50)
                )
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.WARNING, color=ft.Colors.YELLOW),
                    ft.Text(f"Budget non défini", size=15, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER, color=ft.Colors.YELLOW)
                ],
                alignment=ft.MainAxisAlignment.CENTER
            ),
            margin=ft.Margin.only(bottom=50)
        )
  
    def build_all_depenses():
        DEPENSES.sort(key=lambda item: item["date"], reverse=True)
        depenses_list = []
        for depense in DEPENSES:
            depenses_list.append(build_depense(depense))
        if depenses_list == []:
            depenses_list.append(ft.Container(content=ft.Text("Pas encore de dépense enregistrée...", weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER, margin=20), expand=True, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST, border_radius=ft.BorderRadius.all(20)))
        return ft.ListView(
            controls=depenses_list,
            spacing=10,
            expand=True
        )
        
    def build_depense_detail(depense):
        
        def change_cat_icon(e):
            id = e.control.value
            page.views[-1].controls[1].controls[0].controls[1].controls[1].icon = getattr(ft.Icons, cat_id_to(id, "icon"))
            page.views[-1].controls[1].controls[0].controls[1].controls[1].color = getattr(ft.Colors, cat_id_to(id, "color"))
            page.update()
        
        return ft.ListView(
            controls=[
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text("Titre :", size=20, weight=ft.FontWeight.BOLD),
                                ft.TextField(
                                    hint_text="Entrez le titre de la dépense...",
                                    value=depense["titre"],
                                    expand=True,
                                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                                    text_align=ft.TextAlign.CENTER,
                                    border_radius=ft.BorderRadius.all(20)
                                )
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            margin=ft.Margin.only(right=20, left=20)
                        ),
                        ft.Row(
                            controls=[
                                ft.Text("Catégorie :", size=20, weight=ft.FontWeight.BOLD),
                                ft.Icon(icon=getattr(ft.Icons, cat_id_to(depense["catégorie"], "icon")), color=getattr(ft.Colors, cat_id_to(depense["catégorie"], "color"))),
                                ft.Container(
                                    content=ft.Dropdown(
                                        hint_text="Sélectionnez une catégorie...",
                                        options=[
                                            build_dropdown_options(cat["id"]) for cat in CATEGORIES
                                        ],
                                        value=depense["catégorie"],
                                        menu_height=200,
                                        on_select=lambda e: change_cat_icon(e),
                                        expand=True
                                    ),
                                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                                    expand=True,
                                    border_radius=ft.BorderRadius.all(20)
                                )
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            margin=ft.Margin.only(right=20, left=20)
                        ),
                        ft.Row(
                            controls=[
                                ft.Text("Date :", size=20, weight=ft.FontWeight.BOLD),
                                ft.TextField(value=format_date(datetime.datetime.fromisoformat(depense["date"]).date()), read_only=True, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST, expand=True, text_align=ft.TextAlign.RIGHT, border_radius=ft.BorderRadius.all(20)),
                                ft.IconButton(
                                    icon=ft.Icon(ft.Icons.CALENDAR_MONTH, color=ft.Colors.ON_SURFACE),
                                    on_click=lambda: page.show_dialog(build_date_picker(page.views[-1].controls[1].controls[0].controls[2].controls[1])),
                                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST
                                )
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            margin=ft.Margin.only(right=20, left=20)
                        ),
                        ft.Row(
                            controls=[
                                ft.Text("Montant :", size=20, weight=ft.FontWeight.BOLD),
                                ft.TextField(
                                    hint_text="Entrez le montant de la dépense...",
                                    value=f"{depense["montant"]:.2f}",
                                    keyboard_type=ft.KeyboardType.NUMBER,
                                    expand=True,
                                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                                    text_align=ft.TextAlign.RIGHT,
                                    border_radius=ft.BorderRadius.all(20)
                                ),
                                ft.Text(
                                    "€",
                                    size=20,
                                    weight=ft.FontWeight.BOLD,
                                    margin=ft.Margin.only(left=10)
                                )
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            margin=ft.Margin.only(right=20, left=20)
                        ),
                    ],
                ),
                ft.Column(
                    controls=[
                        ft.TextField(
                            label="Note",
                            value=depense["note"],
                            hint_text="Ecrivez une note pour cette dépense...",
                            multiline=True,
                            margin=ft.Margin.only(right=20, left=20),
                            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                            expand=True,
                            border_radius=ft.BorderRadius.all(20)
                        )
                    ],
                    expand=True,
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER
                )
            ],
            expand=True,
            spacing=10
        )
        
    def build_dropdown_options(id):
        return ft.dropdown.Option(
            key=id,
            text=cat_id_to(id, "titre"),
            content=ft.Row(
                controls=[
                    ft.Icon(icon=getattr(ft.Icons, cat_id_to(id, "icon")), color=getattr(ft.Colors, cat_id_to(id, "color"))),
                    ft.Text(cat_id_to(id, "titre"))
                ],
                spacing=10
            )
        )
        
    def build_date_picker(show_zone):
        return ft.DatePicker(
            locale=ft.Locale("fr", "FR"),
            first_date=datetime.date(datetime.datetime.now().year, datetime.datetime.now().month, 1),
            last_date=datetime.date(datetime.datetime.now().year, datetime.datetime.now().month, datetime.datetime.now().day),
            on_change=lambda e: asyncio.create_task(handle_date_change(e.control.value, show_zone)),
            on_dismiss=lambda: asyncio.create_task(handle_date_change(None, None))
        )
        
    def build_depense_form():
        def go_home():
            page.route = "/"
            page.views.clear()
            page.views.append(view_accueil())
            
        return ft.Column(
            controls=[
                ft.Container(
                    content=ft.ListView(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.TextField(
                                        label="Titre de la dépense",
                                        hint_text="Entrez le titre de la dépense...",
                                        expand=True,
                                        bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                                        border_radius=ft.BorderRadius.all(20)
                                    )
                                ]
                            ),
                            ft.Row(
                                controls=[
                                    ft.TextField(
                                        label="Montant",
                                        hint_text="Entrez le montant de la dépense...",
                                        keyboard_type=ft.KeyboardType.NUMBER,
                                        expand=True,
                                        bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                                        text_align=ft.TextAlign.RIGHT,
                                        border_radius=ft.BorderRadius.all(20)
                                    ),
                                    ft.Text(
                                        "€",
                                        size=20,
                                        weight=ft.FontWeight.BOLD,
                                        margin=ft.Margin.only(left=10)
                                    )
                                ]
                            ),
                            ft.Row(
                                controls=[
                                    ft.Container(
                                        content=ft.Dropdown(
                                            hint_text="Sélectionnez une catégorie...",
                                            options=[
                                                build_dropdown_options(cat["id"]) for cat in CATEGORIES
                                            ],
                                            expand=True,
                                            menu_height=200
                                        ),
                                        expand=True,
                                        bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                                        border_radius=ft.BorderRadius.all(20)
                                    ),
                                    ft.IconButton(icon=ft.Icons.ADD, icon_color=ft.Colors.ON_SURFACE, on_click=open_add_cat_dlg, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST)
                                ]
                            ),
                            ft.Row(
                                controls=[
                                    ft.IconButton(
                                        icon=ft.Icon(ft.Icons.CALENDAR_MONTH, color=ft.Colors.ON_SURFACE),
                                        on_click=lambda: page.show_dialog(build_date_picker(page.views[-1].controls[1].controls[0].content.controls[3].controls[1])),
                                        bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST
                                    ),
                                    ft.TextField(
                                        label="Date",
                                        hint_text="Appuyer sur l'icone...",
                                        read_only=True,
                                        expand=True,
                                        bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                                        text_align=ft.TextAlign.CENTER,
                                        border_radius=ft.BorderRadius.all(20)
                                    )
                                ]
                            ),
                            ft.Row(
                                controls=[
                                    ft.TextField(
                                        hint_text="Ecrivez une note...",
                                        multiline=True,
                                        expand=True,
                                        bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                                        border_radius=ft.BorderRadius.all(20)
                                    )
                                ]
                            )
                        ],
                        expand=True,
                        spacing=20,
                    ),
                    expand=True,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                    border_radius=ft.BorderRadius.all(20),
                    padding=20,
                ),
                ft.Button(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.ADD, color=ft.Colors.WHITE),
                            ft.Text("Ajouter la dépense", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD)
                        ],
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                    margin=ft.Margin(left=40, right=40),
                    on_click=lambda: asyncio.create_task(add_depense()),
                    bgcolor=ft.Colors.GREEN
                ),
                ft.Button(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.HOME, color=ft.Colors.ON_SURFACE)
                        ],
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                    on_click=go_home
                )
            ],
            expand=True
        )

    def build_stats_bar(id, value, color, tooltip):
        return fch.BarChartGroup(
            x=id,
            rods=[
                fch.BarChartRod(
                    from_y=0, to_y=value, color=color, tooltip=tooltip, border_radius=ft.BorderRadius.all(5), width=25
                )
            ]
        )
        
    def build_stats_line(id, value, tooltip):
        return fch.LineChartDataPoint(id, value, tooltip=tooltip)
        
    def build_stats_legend(id, legend):
        return fch.ChartAxisLabel(value=id, label=ft.Text(legend))

    def build_stats_graph(cat):
        if cat == "Tout":
            if CATEGORIES != []:
                values = []
                for categorie in CATEGORIES:
                    temp = 0
                    for depense in DEPENSES:
                        if depense["catégorie"] == categorie["id"]:
                            temp += depense["montant"]
                    values.append(temp)
                    
                maximum = max(values)
                
                cat_stats_bars = [build_stats_bar(i, values[i] if values[i] != 0 else 0.1, getattr(ft.Colors, cat_id_to(CATEGORIES[i]["id"], "color")), None) for i in range(len(CATEGORIES))]
                if maximum == 0:
                    cat_stats_bars.append(build_stats_bar(len(CATEGORIES)+1, 10,ft.Colors.TRANSPARENT, None))
                    
                graph = fch.BarChart(
                    groups=cat_stats_bars,
                    bottom_axis=fch.ChartAxis(
                        labels=[
                            build_stats_legend(i, CATEGORIES[i]["titre"]) for i in range(len(CATEGORIES))
                        ]
                    ),
                    top_axis=fch.ChartAxis(
                        labels=[
                            build_stats_legend(i, f"{values[i]:.2f} €") for i in range(len(CATEGORIES))
                        ]
                    ),
                    horizontal_grid_lines=fch.ChartGridLines(
                        interval=10,
                        color=ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE),
                        width=1,
                    ),
                    margin=ft.Margin.only(bottom=50, top=50),
                    width=len(CATEGORIES)*100
                )
            else:
                graph = ft.Container(
                    content=ft.Text(f"Pas de catégories paramétrées...", margin=ft.Margin.all(20)),
                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                    height=100,
                    alignment=ft.Alignment.CENTER,
                    border_radius=ft.BorderRadius.all(20)
                )
        else:
            now = datetime.datetime.now()
            days = [datetime.datetime(year=now.year, month=now.month, day=i+1).date() for i in range(now.day)]
            values = []
            
            for day in days:
                temp = 0
                temp2 = []
                for depense in DEPENSES:
                    if depense["catégorie"] == cat and datetime.datetime.fromisoformat(depense["date"]).date() == day:
                        temp += depense["montant"]
                        temp2.append(depense["titre"])
                values.append((temp,temp2))
            
            temp = []
            for i in range(len(days)):
                if values[i][0] == 0:
                    temp.append(i)
            for i in range(len(temp)):
                values.pop(temp[i]-i)
                days.pop(temp[i]-i)

            if len(values) != 0:
                maximum = max(values)[0]

            if len(values) == 0:
                graph = ft.Container(
                    content=ft.Text(f"Pas de données pour la catégorie '{cat_id_to(cat, "titre")}'...", margin=ft.Margin.all(20)),
                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                    height=100,
                    alignment=ft.Alignment.CENTER,
                    border_radius=ft.BorderRadius.all(20)
                )
            elif len(values) == 1:
                graph = fch.BarChart(
                    groups=[
                        build_stats_bar(i, values[i][0], getattr(ft.Colors, cat_id_to(cat, "color")), ", ".join(values[i][1])) for i in range(len(days))
                    ],
                    bottom_axis=fch.ChartAxis(
                        labels=[
                            build_stats_legend(i, format_date(days[i])) for i in range(len(days))
                        ]
                    ),
                    top_axis=fch.ChartAxis(
                        labels=[
                            build_stats_legend(i, f"{values[i][0]:.2f} €") for i in range(len(days))
                        ]
                    ),
                    horizontal_grid_lines=fch.ChartGridLines(
                    interval=10,
                    color=ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE),
                    width=1,
                    ),
                    margin=ft.Margin.only(bottom=50, top=50),
                    width=len(days)*100
                )
            else:      
                graph = fch.LineChart(
                    data_series=[
                        fch.LineChartData(
                            color=getattr(ft.Colors, cat_id_to(cat, "color")),
                            curved=True,
                            points=[
                                build_stats_line(i+1, values[i][0]*90/maximum, ", ".join(values[i][1])) for i in range(len(days))
                            ]
                        )
                    ],
                    bottom_axis=fch.ChartAxis(
                        labels=[
                            build_stats_legend(i+1, format_date(days[i])) for i in range(len(days))
                        ]
                    ),
                    top_axis=fch.ChartAxis(
                        labels=[
                            build_stats_legend(i+1, f"{values[i][0]:.2f} €") for i in range(len(days))
                        ]
                    ),
                    horizontal_grid_lines=fch.ChartGridLines(
                    interval=10,
                    color=ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE),
                    width=1,
                    ),
                    vertical_grid_lines=fch.ChartGridLines(
                        interval=1,
                        color=ft.Colors.with_opacity(0.1, ft.Colors.ON_SURFACE),
                        width=1,
                    ),
                    min_x=1, max_x=len(days), min_y=0, max_y=100,
                    margin=ft.Margin.all(50),
                    width=len(days)*100
                )
        page.views[-1].controls[1].controls[1].controls[0].content.controls[0] = graph
        page.update()
    
    def build_stats(): 
        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(
                            ft.Dropdown(
                                hint_text="choisir la catégorie...",
                                value="Tout",
                                options=[
                                    ft.dropdown.Option(
                                        key="Tout",
                                        content=ft.Row(
                                            controls=[
                                                ft.Icon(icon=ft.Icons.APPS, color=ft.Colors.GREY),
                                                ft.Text("Tout")
                                            ],
                                            spacing=10
                                        )
                                    )
                                ] + [
                                    build_dropdown_options(cat["id"]) for cat in CATEGORIES 
                                ],
                                on_select=lambda e: build_stats_graph(e.control.value),
                                expand=True,
                                menu_height=200
                            ),
                            expand=True,
                            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                            border_radius=ft.BorderRadius.all(20)
                        )
                    ]
                ),
                ft.Column(
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    ft.Container(
                                        content=ft.Text("Pas de catégorie sélectionnée...", margin=ft.Margin.all(20)),
                                        bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                                        height=100,
                                        alignment=ft.Alignment.CENTER,
                                        border_radius=ft.BorderRadius.all(20),
                                    )
                                ],
                                alignment=ft.MainAxisAlignment.CENTER,
                                scroll=ft.ScrollMode.ALWAYS
                            ),
                            expand=True,
                            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                            border_radius=ft.BorderRadius.all(20)
                        )
                    ],
                    expand=True,
                    alignment=ft.MainAxisAlignment.CENTER
                )
            ],
            expand=True
        )

    def build_budget_section_graph(cat, color, value, global_graph=False):
        if color == "GREY_900":
            color = "GREY_700"
        if global_graph and value <= 10:
            cat=""
        return fch.PieChartSection(value, title=cat, color=getattr(ft.Colors, color))
    
    def build_budget_cat_graph(id, dep, bud):    
        used = dep*100/bud

        if used > 100:
            used = 100
        lefted = 100 - used
        
        return fch.PieChart(
            sections=[
                build_budget_section_graph(str(cat_id_to(id, "titre") + " utilisé"), cat_id_to(id, "color"), used),
                build_budget_section_graph(str(cat_id_to(id, "titre") + " restant"), str(cat_id_to(id, "color") + "_900"), lefted),
            ],
            sections_space=2,
            center_space_radius=80,
            height=300,
            expand=True,
            start_degree_offset=-90
        )
        
    def change_graph_id(id):
        if id == "Tout":
            page.views[-1].controls[1].controls[0].controls[0] = ft.Text("Répartion du bugdet dans les catégories :", weight=ft.FontWeight.BOLD)
            page.views[-1].controls[1].controls[0].controls[1] = fch.PieChart(sections=[build_budget_section_graph(cat["titre"] + f" (~{cat["budget"]*100/MONTH_BUDGET[0]:.0f}%)", cat["color"], cat["budget"]*100/MONTH_BUDGET[0], global_graph=True) for cat in sorted(CATEGORIES, key=lambda cat: cat["budget"], reverse=True)], sections_space=2, center_space_radius=80, height=400, start_degree_offset=-90, expand=True)
            page.views[-1].controls[1].controls[0].controls[2] = ft.Container(height=1)
            page.views[-1].controls[1].controls[0].controls[3] = ft.Text(f"Budget global : {MONTH_BUDGET[0]:.2f} €")
        else:
            budget = float(cat_id_to(id, "budget"))
            depense = float(sum([dep["montant"] for dep in DEPENSES if dep["catégorie"] == id]))
            rest = budget - depense
            if rest < 0:
                rest = 0
            page.views[-1].controls[1].controls[0].controls[0] = ft.Column(controls=[ft.Text(f"Budget '{cat_id_to(id, "titre")}': {cat_id_to(id, "budget"):.2f} €", weight=ft.FontWeight.BOLD)],horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            page.views[-1].controls[1].controls[0].controls[1] = build_budget_cat_graph(id, depense, budget)
            page.views[-1].controls[1].controls[0].controls[2] = ft.Text(f"Utilisé : {depense:.2f} € (~{depense*100/budget:.0f}%)", margin=ft.Margin.only(bottom=20))
            page.views[-1].controls[1].controls[0].controls[3] = ft.Text(f"restant : {rest:.2f} € (~{rest*100/budget:.0f}%)")
        page.update()
    
    def build_budget_global_legend(id, cat, color):
        return ft.Button(
            content=ft.Row(
                controls=[
                    ft.Icon(icon=ft.Icons.CIRCLE, color=getattr(ft.Colors, color)),
                    ft.Text(f"{cat}")
                ]
            ),
            key=id,
            on_click=lambda: change_graph_id(id),
            margin=ft.Margin.only(bottom=20),
            color=ft.Colors.ON_SURFACE,
            bgcolor=ft.Colors.TRANSPARENT
        )
        
    def build_budget_global_graph():
        if MONTH_BUDGET != []:
            return ft.Column(
                controls=[
                    ft.Text("Répartion du bugdet dans les catégories :", weight=ft.FontWeight.BOLD),
                    fch.PieChart(
                        sections=[
                            build_budget_section_graph(cat["titre"] + f" (~{cat["budget"]*100/MONTH_BUDGET[0]:.0f}%)", cat["color"], cat["budget"]*100/MONTH_BUDGET[0], global_graph=True) for cat in sorted(CATEGORIES, key=lambda cat: cat["budget"], reverse=True)
                        ],
                        sections_space=2,
                        center_space_radius=80,
                        height=400,
                        start_degree_offset=-90,
                        expand=True
                    ),
                    ft.Container(height=1),
                    ft.Text(f"Budget global : {MONTH_BUDGET[0]:.2f} €"),
                    ft.Row(
                        controls=[ft.Button(content=ft.Row(controls=[ft.Icon(icon=ft.Icons.APPS, color=ft.Colors.WHITE),ft.Text(f"Toutes les catégories")]), key="Tout", on_click=lambda: change_graph_id("Tout"), margin=ft.Margin.only(bottom=20), color=ft.Colors.ON_SURFACE, bgcolor=ft.Colors.TRANSPARENT)] + [
                            build_budget_global_legend(cat["id"], cat["titre"] + f" (~{cat["budget"]*100/MONTH_BUDGET[0]:.0f}%)", cat["color"]) for cat in sorted(CATEGORIES, key=lambda cat: cat["budget"], reverse=True) if cat["budget"] != 0
                        ],
                        scroll=ft.ScrollMode.ALWAYS
                    )
                ],
                expand=True,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER
            )
        else: 
            return ft.Container(content=ft.Text("Pas de budget global défini", margin=ft.Margin.all(20), expand=True), alignment=ft.Alignment.CENTER, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST, margin=ft.Margin.all(20), border_radius=ft.BorderRadius.all(20), expand=True)
        
    async def add_glb_bgt_dlg():
        nonlocal MONTH_BUDGET
        
        if MONTH_BUDGET == []:
            current_budget = 0
        else:
            current_budget = MONTH_BUDGET[0]
            
        min_budget = sum(cat["budget"] for cat in CATEGORIES[:-1])
        if min_budget == 0:
            min_budget = 0.01
        
        tf_budget = ft.TextField(
            label="Budget global",
            hint_text="Entrez le budget global...",
            keyboard_type=ft.KeyboardType.NUMBER,
            expand=True,
            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
            text_align=ft.TextAlign.RIGHT,
            border_radius=ft.BorderRadius.all(20)
        )
         
        async def add_glb_bgt():
            nonlocal CATEGORIES
            nonlocal MONTH_BUDGET
            budget = tf_budget.value
            
            if not budget:
                await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "Pas de budget inscrit")
                return
            elif float(budget) == 0:
                await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "le budget est nul")
                return
            elif float(budget) < min_budget:
                await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "le budget est inférieur au minimum")
                return
            
            MONTH_BUDGET = [float(budget)]
            CATEGORIES[-1]["budget"] = MONTH_BUDGET[0] - sum([dep["budget"] for dep in CATEGORIES[:-1]])
            
            storage = ft.SharedPreferences()
            await storage.set(f"categories_settings", json.dumps(CATEGORIES))
            await storage.set(f"m_budget", json.dumps(MONTH_BUDGET))
            
            dlg.open = False

            page.views[-1].controls[1].controls[0] = build_budget_global_graph()
            page.views[-1].controls[1].controls[1] = build_btn_cat_bgt()
            page.update()
            
            await afficher_notification(ft.Icons.CHECK, ft.Colors.GREEN, "Budget global bien défini")
            
        def cancel():
            dlg.open = False
            page.update()
            
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Définir un budget global"),
            content=ft.Container(
                ft.Column(
                    controls=[
                        ft.Text(f"Budget actuel : {current_budget} €"),
                        ft.Text(f"Buget minimum (budget des catégories): {min_budget} €"),
                        ft.Row(controls=[tf_budget,ft.Text("€")])
                    ],
                    tight=True
                )
            ),
            actions=[
                ft.Row(
                    controls=[
                        ft.IconButton(
                            ft.Icon(ft.Icons.ACCOUNT_BALANCE_WALLET, ft.Colors.WHITE),
                            on_click=lambda: asyncio.create_task(add_glb_bgt()),
                            bgcolor=ft.Colors.GREEN,
                            expand=True
                        ),
                        ft.IconButton(
                            icon=ft.Icon(ft.Icons.CANCEL, ft.Colors.WHITE),
                            on_click=cancel,
                            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                            expand=True
                        )
                    ] 
                )
            ]
        )
            
        page.show_dialog(
            dlg
        )
        
    def build_btn_cat_bgt():
        if MONTH_BUDGET != []:
            return ft.Button(
                content=ft.Row(
                    controls=[
                        ft.Icon(ft.Icons.ADD_CARD, color=ft.Colors.WHITE),
                        ft.Text("Définir un buget de catégorie", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD)
                    ],
                    alignment=ft.MainAxisAlignment.CENTER
                ),
                margin=ft.Margin(left=40, right=40),
                on_click=lambda: asyncio.create_task(add_cat_bgt_dlg()),
                bgcolor=ft.Colors.GREEN
            )
        return ft.Container()
    
    async def add_cat_bgt_dlg():
        dd_cat = ft.Dropdown(
            hint_text="Catégorie",
            options=[build_dropdown_options(cat["id"]) for cat in CATEGORIES if cat["id"] != "0"],
            menu_height=200,
            on_select=lambda e: asyncio.create_task(afficher_notification(ft.Icons.INFO, ft.Colors.BLUE, f"Budget actuel de {cat_id_to(e.control.value, "titre")} : {cat_id_to(e.control.value, "budget")} €")),
            expand=True
        )
        
        tf_budget = ft.TextField(
            label="Budget",
            hint_text="Entrez le budget...",
            keyboard_type=ft.KeyboardType.NUMBER,
            expand=True,
            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
            text_align=ft.TextAlign.RIGHT,
            border_radius=ft.BorderRadius.all(20)
        )
        
        disp_budget = MONTH_BUDGET[0] - sum(cat["budget"] for cat in CATEGORIES[:-1])
         
        async def add_cat_bgt():
            nonlocal CATEGORIES
            cat_id = dd_cat.value
            budget = tf_budget.value
            
            if not dd_cat.value:
                await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "Pas de catégorie selectionnée")
                return
            if not budget:
                await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "Pas de budget inscrit")
                return
            elif float(budget) == 0:
                await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "le budget est nul")
                return
            elif float(budget) > disp_budget:
                await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "le budget dépasse le budget global")
                return
            for cat in CATEGORIES:
                if cat["id"] == cat_id:
                    cat["budget"] = float(budget)
            CATEGORIES[-1]["budget"] = MONTH_BUDGET[0] - sum([dep["budget"] for dep in CATEGORIES[:-1]])
            
            storage = ft.SharedPreferences()
            await storage.set(f"categories_settings", json.dumps(CATEGORIES))
            
            dlg.open = False
            
            page.views[-1].controls[1].controls[0] = build_budget_global_graph()
            page.update()
            
            await afficher_notification(ft.Icons.CHECK, ft.Colors.GREEN, f"Budget {cat_id_to(cat_id, "titre")} bien défini")
            
        def cancel():
            dlg.open = False
            page.update()
            
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Définir un budget pour une catégorie"),
            content=ft.Container(
                ft.Column(
                    controls=[
                        ft.Text(f"Buget disponible: {disp_budget} €"),
                        ft.Container(dd_cat, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST, border_radius=ft.BorderRadius.all(20)),
                        ft.Row(controls=[tf_budget, ft.Text("€")]),  
                    ],
                    tight=True
                )
            ),
            actions=[
                ft.Row(
                    controls=[
                        ft.IconButton(
                            ft.Icon(ft.Icons.ADD_CARD_OUTLINED, ft.Colors.WHITE),
                            on_click=lambda: asyncio.create_task(add_cat_bgt()),
                            bgcolor=ft.Colors.GREEN,
                            expand=True
                        ),
                        ft.IconButton(
                            icon=ft.Icon(ft.Icons.CANCEL, ft.Colors.WHITE),
                            on_click=cancel,
                            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                            expand=True
                        )
                    ] 
                )
            ]
        )
            
        page.show_dialog(
            dlg
        )

    def build_budget_page():
        return ft.Column(
            controls=[
                build_budget_global_graph(),
                build_btn_cat_bgt(),
                ft.Button(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.ACCOUNT_BALANCE_WALLET, color=ft.Colors.WHITE),
                            ft.Text("Définir un budget global", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD)
                        ],
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                    margin=ft.Margin(left=20, right=20),
                    on_click=lambda: asyncio.create_task(add_glb_bgt_dlg()),
                    bgcolor=ft.Colors.GREEN
                )
            ],
            expand=True
        )

    def build_setting_section(titre, description, btn_text, icon, btn_color, on_click):
        return ft.Container(
            ft.Column(
                controls=[
                    ft.Text(titre, weight=ft.FontWeight.BOLD),
                    ft.Text(description),
                    ft.Row(
                        controls=[
                            ft.Container(expand=True),
                            ft.Button(content=ft.Text(btn_text, color=ft.Colors.WHITE), icon=ft.Icon(icon, color=ft.Colors.WHITE), on_click=on_click, bgcolor=btn_color)
                        ]
                    )
                ]
            ),
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            border_radius=ft.BorderRadius.all(20),
            margin=ft.Margin.all(20),
            padding=ft.Padding.all(10)
        )
    
    async def gen_def_cat():
        nonlocal CATEGORIES
        def_cat = [
            {"id": "1", "titre": "Alimentation", "icon": "RESTAURANT", "color": "AMBER", "budget": 0},
            {"id": "2", "titre": "Transport", "icon": "DIRECTIONS_BUS", "color": "BLUE", "budget": 0},
            {"id": "3", "titre": "Loisir", "icon": "SPORTS_ESPORTS", "color": "PURPLE", "budget": 0},
            {"id": "4", "titre": "Santé", "icon": "LOCAL_HOSPITAL", "color": "RED", "budget": 0},
            {"id": "5", "titre": "Facture", "icon": "HOME", "color": "GREEN", "budget": 0}
        ]
        for cat in def_cat:
            if cat not in CATEGORIES:
                CATEGORIES.insert(len(CATEGORIES)-1, cat)
                
        cat_autre = CATEGORIES.pop()
        CATEGORIES.sort(key=lambda cat: cat["titre"])
        CATEGORIES.append(cat_autre)
        
        storage = ft.SharedPreferences()
        await storage.set(f"categories_settings", json.dumps(CATEGORIES))

        await afficher_notification(ft.Icons.CHECK, ft.Colors.GREEN, "Catégories par défaut bien générées")
    
    async def open_add_cat_dlg():
        nonlocal CATEGORIES
        tf_titre = ft.TextField(
        label="Titre",
        hint_text="Entrez le titre de la catégorie...",
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
        border_radius=ft.BorderRadius.all(20)
        )
        dd_icon = ft.Dropdown(
            hint_text="Icône",
            options=[
                # Alimentation / Courses
                ft.dropdown.Option(key="LOCAL_GROCERY_STORE", text="Courses alimentaires", content=ft.Icon(ft.Icons.LOCAL_GROCERY_STORE)),
                ft.dropdown.Option(key="RESTAURANT", text="Restaurant", content=ft.Icon(ft.Icons.RESTAURANT)),
                ft.dropdown.Option(key="LOCAL_CAFE", text="Café / Bar", content=ft.Icon(ft.Icons.LOCAL_CAFE)),
                ft.dropdown.Option(key="FASTFOOD", text="Fast-food", content=ft.Icon(ft.Icons.FASTFOOD)),
                ft.dropdown.Option(key="LOCAL_BAR", text="Sorties / Alcool", content=ft.Icon(ft.Icons.LOCAL_BAR)),

                # Logement
                ft.dropdown.Option(key="HOME", text="Loyer / Logement", content=ft.Icon(ft.Icons.HOME)),
                ft.dropdown.Option(key="HOTEL", text="Hôtel", content=ft.Icon(ft.Icons.HOTEL)),
                ft.dropdown.Option(key="BED", text="Hébergement", content=ft.Icon(ft.Icons.BED)),
                ft.dropdown.Option(key="ELECTRICAL_SERVICES", text="Électricité", content=ft.Icon(ft.Icons.ELECTRICAL_SERVICES)),
                ft.dropdown.Option(key="WATER_DROP", text="Eau", content=ft.Icon(ft.Icons.WATER_DROP)),
                ft.dropdown.Option(key="WIFI", text="Internet / Box", content=ft.Icon(ft.Icons.WIFI)),
                ft.dropdown.Option(key="CHAIR", text="Ameublement", content=ft.Icon(ft.Icons.CHAIR)),

                # Transport
                ft.dropdown.Option(key="DIRECTIONS_CAR", text="Voiture", content=ft.Icon(ft.Icons.DIRECTIONS_CAR)),
                ft.dropdown.Option(key="LOCAL_GAS_STATION", text="Carburant", content=ft.Icon(ft.Icons.LOCAL_GAS_STATION)),
                ft.dropdown.Option(key="DIRECTIONS_BUS", text="Transports en commun", content=ft.Icon(ft.Icons.DIRECTIONS_BUS)),
                ft.dropdown.Option(key="FLIGHT", text="Avion / Voyage", content=ft.Icon(ft.Icons.FLIGHT)),
                ft.dropdown.Option(key="LOCAL_TAXI", text="Taxi / VTC", content=ft.Icon(ft.Icons.LOCAL_TAXI)),
                ft.dropdown.Option(key="PEDAL_BIKE", text="Vélo", content=ft.Icon(ft.Icons.PEDAL_BIKE)),

                # Santé
                ft.dropdown.Option(key="LOCAL_HOSPITAL", text="Santé / Médecin", content=ft.Icon(ft.Icons.LOCAL_HOSPITAL)),
                ft.dropdown.Option(key="LOCAL_PHARMACY", text="Pharmacie", content=ft.Icon(ft.Icons.LOCAL_PHARMACY)),
                ft.dropdown.Option(key="FITNESS_CENTER", text="Sport / Salle de sport", content=ft.Icon(ft.Icons.FITNESS_CENTER)),

                # Loisirs / Shopping
                ft.dropdown.Option(key="SHOPPING_BAG", text="Shopping / Vêtements", content=ft.Icon(ft.Icons.SHOPPING_BAG)),
                ft.dropdown.Option(key="MOVIE", text="Cinéma / Divertissement", content=ft.Icon(ft.Icons.MOVIE)),
                ft.dropdown.Option(key="SPORTS_ESPORTS", text="Jeux vidéo", content=ft.Icon(ft.Icons.SPORTS_ESPORTS)),
                ft.dropdown.Option(key="MUSIC_NOTE", text="Musique / Streaming", content=ft.Icon(ft.Icons.MUSIC_NOTE)),
                ft.dropdown.Option(key="CARD_GIFTCARD", text="Cadeaux", content=ft.Icon(ft.Icons.CARD_GIFTCARD)),
                ft.dropdown.Option(key="PETS", text="Animaux", content=ft.Icon(ft.Icons.PETS)),

                # Finance / Administratif
                ft.dropdown.Option(key="ACCOUNT_BALANCE", text="Banque / Épargne", content=ft.Icon(ft.Icons.ACCOUNT_BALANCE)),
                ft.dropdown.Option(key="CREDIT_CARD", text="Carte bancaire", content=ft.Icon(ft.Icons.CREDIT_CARD)),
                ft.dropdown.Option(key="RECEIPT_LONG", text="Factures / Abonnements", content=ft.Icon(ft.Icons.RECEIPT_LONG)),
                ft.dropdown.Option(key="SCHOOL", text="Éducation / Scolarité", content=ft.Icon(ft.Icons.SCHOOL)),
                ft.dropdown.Option(key="WORK", text="Travail / Pro", content=ft.Icon(ft.Icons.WORK)),
                ft.dropdown.Option(key="FAVORITE", text="Divers / Autre", content=ft.Icon(ft.Icons.FAVORITE)),
            ],
            menu_height=200,
            expand=True
        )
        dd_color = ft.Dropdown(
            hint_text="Couleur",
            options=[
                # Rouge -> Orange (rouge + jaune = orange)
                ft.dropdown.Option(key="RED", text="Rouge", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.RED)),
                ft.dropdown.Option(key="DEEP_ORANGE", text="Rouge-orangé", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.DEEP_ORANGE)),
                ft.dropdown.Option(key="ORANGE", text="Orange", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.ORANGE)),

                # Orange -> Jaune
                ft.dropdown.Option(key="AMBER", text="Ambre", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.AMBER)),
                ft.dropdown.Option(key="YELLOW", text="Jaune", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.YELLOW)),

                # Jaune -> Vert (jaune + bleu = vert)
                ft.dropdown.Option(key="LIME", text="Citron vert", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.LIME)),
                ft.dropdown.Option(key="LIGHT_GREEN", text="Vert clair", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.LIGHT_GREEN)),
                ft.dropdown.Option(key="GREEN", text="Vert", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.GREEN)),

                # Vert -> Bleu
                ft.dropdown.Option(key="TEAL", text="Sarcelle", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.TEAL)),
                ft.dropdown.Option(key="CYAN", text="Cyan", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.CYAN)),
                ft.dropdown.Option(key="LIGHT_BLUE", text="Bleu clair", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.LIGHT_BLUE)),
                ft.dropdown.Option(key="BLUE", text="Bleu", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.BLUE)),

                # Bleu -> Violet (bleu + rouge = violet)
                ft.dropdown.Option(key="INDIGO", text="Indigo", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.INDIGO)),
                ft.dropdown.Option(key="DEEP_PURPLE", text="Violet foncé", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.DEEP_PURPLE)),
                ft.dropdown.Option(key="PURPLE", text="Violet", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.PURPLE)),

                # Violet -> Rose -> Rouge (boucle de la roue chromatique)
                ft.dropdown.Option(key="PINK", text="Rose", content=ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.PINK))
            ],
            menu_height=200,
            expand=True
        )
        
        async def add_categorie():
            nonlocal CATEGORIES
            titre = tf_titre.value.strip()[0].upper() + tf_titre.value.strip()[1:]
            icon = dd_icon.value
            color = dd_color.value
            
            if not titre:
                await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "Pas de titre inscrit")
                return
            elif not icon:
                await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "Pas d'icon sélectionné")
                return
            elif not color:
                await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "Pas de couleur sélectionné")
                return
            
            id = generate_id()
            
            CATEGORIES.insert(len(CATEGORIES)-1,{"id": id, "titre": titre, "icon": icon, "color": color, "budget": 0})
            
            cat_autre = CATEGORIES.pop()
            CATEGORIES.sort(key=lambda cat: cat["titre"])
            CATEGORIES.append(cat_autre)
            
            storage = ft.SharedPreferences()
            await storage.set(f"categories_settings", json.dumps(CATEGORIES))
            cancel()
            if page.route == "/Ajouter":
                page.views[-1].controls[1].controls[0].content.controls[2].controls[0].content.options = [build_dropdown_options(cat["id"]) for cat in CATEGORIES]
                page.views[-1].controls[1].controls[0].content.controls[2].controls[0].content.value = id
                page.update()
            await afficher_notification(ft.Icons.CHECK, ft.Colors.GREEN, "Catégorie bien ajoutée")
            
        def cancel():
            dlg.open = False
            page.update()
            
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Ajouter une catégorie"),
            content=ft.Container(
                ft.Column(
                    controls=[
                        ft.Container(tf_titre),
                        ft.Container(dd_icon, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST, border_radius=ft.BorderRadius.all(20)),
                        ft.Container(dd_color, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST, border_radius=ft.BorderRadius.all(20))    
                    ],
                    tight=True
                )
            ),
            actions=[
                ft.Row(
                    controls=[
                        ft.IconButton(
                            ft.Icon(ft.Icons.ADD, ft.Colors.WHITE),
                            on_click=lambda: asyncio.create_task(add_categorie()),
                            bgcolor=ft.Colors.GREEN,
                            expand=True
                        ),
                        ft.IconButton(
                            icon=ft.Icon(ft.Icons.CANCEL, ft.Colors.WHITE),
                            on_click=cancel,
                            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                            expand=True
                        )
                    ] 
                )
            ]
        )
            
        page.show_dialog(
            dlg
        )

    async def open_del_cat_dlg():
        nonlocal CATEGORIES
        dd_cat = ft.Dropdown(
            hint_text="Catégorie",
            options=[build_dropdown_options(cat["id"]) for cat in CATEGORIES if cat["id"] != "0"],
            menu_height=200,
            expand=True
        )
        
        async def del_categorie():
            nonlocal CATEGORIES
            id = dd_cat.value
            
            if not id:
                await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "Pas de catégorie sélectionnée")
                return
            for cat in CATEGORIES:
                if cat["id"] == id:
                    CATEGORIES[-1]["budget"] += cat["budget"]
                    CATEGORIES.remove(cat)
            storage = ft.SharedPreferences()
            await storage.set(f"categories_settings", json.dumps(CATEGORIES))
            cancel()
            await afficher_notification(ft.Icons.CHECK, ft.Colors.GREEN, "Catégorie bien supprimée")
              
        def cancel():
            dlg.open = False
            page.update()
            
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Supprimer une catégorie"),
            content=ft.Container(ft.Column(controls=[ft.Container(dd_cat, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST, border_radius=ft.BorderRadius.all(20))], tight=True)),
            actions=[
                ft.Row(
                    controls=[
                        ft.IconButton(
                            ft.Icon(ft.Icons.DELETE, ft.Colors.WHITE),
                            on_click=lambda: asyncio.create_task(del_categorie()),
                            bgcolor=ft.Colors.RED,
                            expand=True
                        ),
                        ft.IconButton(
                            icon=ft.Icon(ft.Icons.CANCEL, ft.Colors.WHITE),
                            on_click=cancel,
                            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                            expand=True
                        )
                    ] 
                )
            ]
        )
            
        page.show_dialog(
            dlg
        )
    
    async def open_reset_dlg():
        dd_reset_option = ft.Dropdown(
            hint_text="Options...",
            value="Dépenses",
            options=[
                ft.dropdown.Option("Dépenses"),
                ft.dropdown.Option("Catégories"),
                ft.dropdown.Option("Budgets"),
                ft.dropdown.Option("Tout")
            ],
            expand=True
        )
        
        async def reset(option):
            nonlocal CATEGORIES
            nonlocal DEPENSES
            nonlocal MONTH_BUDGET
            
            cat_autre = CATEGORIES.pop()
            
            storage = ft.SharedPreferences()
            files = await storage.get_keys("")
            
            if option == "Dépenses":
                DEPENSES = []
                CATEGORIES.append(cat_autre)
                for file in files:
                    if file.startswith("save"):
                        await storage.remove(file)
            elif option == "Catégories":
                for cat in CATEGORIES:
                    cat_autre["budget"] += cat["budget"]
                CATEGORIES = []
                CATEGORIES.append(cat_autre)
                for file in files:
                    if file == "categories_settings":
                        await storage.set(file, json.dumps(CATEGORIES))
            elif option == "Budgets":
                MONTH_BUDGET = []
                CATEGORIES.append(cat_autre)
                for cat in CATEGORIES:
                    cat["budget"] = 0
                await storage.set("categories_settings", json.dumps(CATEGORIES))
                for file in files:
                    if file == "m_budget":
                        await storage.remove(file)
            else:
                CATEGORIES = []
                CATEGORIES.append(cat_autre)
                CATEGORIES[-1]["budget"] = 0
                DEPENSES = []
                MONTH_BUDGET = []
                storage = ft.SharedPreferences()
                files = await storage.get_keys("")
                for file in files:  
                    await storage.remove(file)
            cancel()
            await afficher_notification(ft.Icons.CHECK, ft.Colors.GREEN, "Les données ont bien été effacées")
            
        def cancel():
            dlg.open = False
            page.update()
            
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Effacer les données"),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("Cette action effacera toutes les données de l'application! Cette action est irréversible!"),
                        ft.Container(dd_reset_option, bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST, border_radius=ft.BorderRadius.all(20))    
                    ],
                    tight=True
                )
            ),
            actions=[
                ft.Row(
                    controls=[
                        ft.IconButton(
                            ft.Icon(ft.Icons.WARNING, ft.Colors.WHITE),
                            on_click=lambda e: asyncio.create_task(reset(dd_reset_option.value)),
                            bgcolor=ft.Colors.RED,
                            expand=True
                        ),
                        ft.IconButton(
                            icon=ft.Icon(ft.Icons.CANCEL, ft.Colors.WHITE),
                            on_click=cancel,
                            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                            expand=True
                        )
                    ] 
                )
            ]
        )
            
        page.show_dialog(
            dlg
        )
    
    def build_settings_page():
        return ft.ListView(
            controls=[
                ft.Container(
                    ft.Column(
                        controls=[
                            ft.Icon(icon=ft.Icons.INFO, color=ft.Colors.BLUE),
                            ft.Text("Informations générales :", weight=ft.FontWeight.BOLD),
                            ft.Text("Les dépenses ne sont stockées que sur votre appareil local, elles ne sont jamais transmises et sont automatiquement supprimées après 1 mois"),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER
                    ),
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                    border_radius=ft.BorderRadius.all(20),
                    margin=ft.Margin.all(20),
                    padding=ft.Padding.all(10)
                ),
                build_setting_section(
                    "Supprimer une catégorie", 
                    "Cette action est irréversible, les opérations catégorisées dans cette catégorie seront transférées dans 'Autres'", 
                    "Supprimer une catégorie",
                    ft.Icons.DELETE,
                    ft.Colors.RED,
                    lambda:asyncio.create_task(open_del_cat_dlg())
                ),
                build_setting_section(
                    "Effacer les données", 
                    "Cette action est irréversible, toutes les données seront effacées (Catégories, Dépenses, Budgets)", 
                    "Effacer",
                    ft.Icons.WARNING,
                    ft.Colors.RED,
                    lambda:asyncio.create_task(open_reset_dlg())
                ),
            ],
            spacing=10,
            expand=True
        )

    def build_loading_page():
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.ProgressRing(),
                    ft.Text("Chargement...", weight=ft.FontWeight.BOLD)
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=20
            ),
            expand=True,
            alignment=ft.Alignment.CENTER
        )

    async def open_tuto_dlg(num):
        
        i = num
        
        tuto = [
            ("Bienvenu !", f"Budgestion t'aide à suivre tes dépenses et gérer ton budget mensuel, simplement.\n\nToutes tes données restent en local sur ton appareil.", "KEYBOARD_ARROW_RIGHT", "SURFACE_CONTAINER_LOWEST"),
            ("Ajouter une dépense", f"\tAccueil -> '+' -> remplir titre, montant, catégorie et date -> Ajouter la dépense\n\nUne notification t'indique le budget restant sur la catégorie choisie.", "KEYBOARD_ARROW_RIGHT", "SURFACE_CONTAINER_LOWEST"),
            ("Ajouter une catégorie de budget", f"\tAccueil -> icône grille -> remplir titre, icône, couleur et budget (optionnel) -> Créer\n\nChaque catégorie peut avoir son propre budget pour être alertée en cas de dépassement.", "KEYBOARD_ARROW_RIGHT", "SURFACE_CONTAINER_LOWEST"),
            ("Prêt à y aller ?", f"En bas de l'écran, 4 onglets t'attendent :\n\n\tAccueil - tes dépenses du mois\n\tStats - la répartition par catégorie\n\tBudget - ton suivi mensuel\n\tParamètres - suppression de catégorie, effacement des données, infos sur le stockage (1 mois)", "CHECK", "GREEN")
        ]
        
        async def next():
            nonlocal i
            i += 1
            if i == 4:
                cancel()
            else:
                cancel()
                await open_tuto_dlg(i)
        
        def cancel():
            dlg.open = False
            page.update()
        
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text(tuto[i][0]),
            content=ft.Text(tuto[i][1]),
            actions=[
                ft.Button(
                    content=ft.Row(controls=[ft.Icon(getattr(ft.Icons, tuto[i][2]), ft.Colors.WHITE)], alignment=ft.MainAxisAlignment.CENTER),
                    on_click=lambda: asyncio.create_task(next()),
                    bgcolor=getattr(ft.Colors, tuto[i][3]),
                    expand=True
                )
            ]
        )
            
        page.show_dialog(
            dlg
        )

    def view_accueil():
        return ft.View(
            route="/",
            controls=[
                build_app_bar("Budgestion"),
                build_total_depenses(), 
                build_budget(),
                build_add_bar(),
                build_all_depenses(),
                build_nav_bar(0)
            ]
        )

    def view_ajouter():
        return ft.View(
            route="/Ajouter",
            controls=[
                build_app_bar("Ajouter des dépenses"),
                build_depense_form()
            ]
        )
    
    def view_stats():
        return ft.View(
            route="/Stats",
            controls=[
                build_app_bar("Statistiques des dépenses"),
                build_stats(),
                build_nav_bar(1)
            ]
        )
    
    def view_budget():
        return ft.View(
            route="/Budget",
            controls=[
                build_app_bar("Analyse du budget"),
                build_budget_page(),
                build_nav_bar(2)
            ]
        )
    
    def view_detail(id):
        index = DEPENSES.index(next(depense for depense in DEPENSES if depense["id"] == id))
        return ft.View(
            route=f"/Detail/{index}",
            controls=[
                build_app_bar("Détails de la dépense"),
                build_depense_detail(DEPENSES[index]),
                ft.Button(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.DELETE, color=ft.Colors.WHITE),
                            ft.Text("Supprimer la dépense", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD)
                        ],
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                    margin=ft.Margin(left=40, right=40),
                    on_click=lambda e: asyncio.create_task(delete_depense(id)),
                    bgcolor=ft.Colors.RED
                ),
                ft.Button(
                    content=ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.HOME, color=ft.Colors.ON_SURFACE)
                        ],
                        alignment=ft.MainAxisAlignment.CENTER
                    ),
                    on_click=lambda e: asyncio.create_task(save_and_return(index))
                )
            ]
        )
    
    def view_settings():
        return ft.View(
            route="/Settings",
            controls=[
                build_app_bar("Paramètres"),
                build_settings_page(),
                build_nav_bar(3)
            ]
        )
        
    def view_loading():
        return ft.View(
            route="/Loading",
            controls=[
                build_app_bar("Budgestion"),
                build_loading_page()
            ]
        )
    
    async def detail_to(id):
        await page.push_route(f"/Detail/{id}")
    
    async def navigate_to(index):
        if index == 0:
            await page.push_route("/")
        elif index == 1:
            await page.push_route("/Stats")
        elif index == 2:
            await page.push_route("/Budget")
        elif index == 3:
            await page.push_route("/Settings")
            
    async def save_and_return(index):
        nonlocal TEMP
        nonlocal DEPENSES
        titre = page.views[-1].controls[1].controls[0].controls[0].controls[1].value
        if titre != "":
            DEPENSES[index]["titre"] = titre
        cat = page.views[-1].controls[1].controls[0].controls[1].controls[2].content.value
        DEPENSES[index]["catégorie"] = page.views[-1].controls[1].controls[0].controls[1].controls[2].content.value
        if TEMP != None:
            DEPENSES[index]["date"] = str(TEMP)
        montant = page.views[-1].controls[1].controls[0].controls[3].controls[1].value
        if montant != "":
            montant = float(montant)
            if montant == 0.00:
                await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "Le montant est nul")
                return
            DEPENSES[index]["montant"] = montant
        DEPENSES[index]["note"] = page.views[-1].controls[1].controls[1].controls[0].value
        
        storage = ft.SharedPreferences()
        await storage.set(f"save_{datetime.datetime.now().year}_{datetime.datetime.now().month}", json.dumps(DEPENSES))
        
        TEMP = None
        
        await navigate_to(0)
        
        budget = cat_id_to(cat, "budget")
        if float(budget) > 0:
            budget = float(budget)
            spent = sum(dep["montant"] for dep in DEPENSES if dep["catégorie"] == cat)
            rest = budget - spent
            if rest < 0:
                await afficher_notification(ft.Icons.WARNING, ft.Colors.RED, f"Budget dépassé de {abs(rest):.2f} €")
            elif rest <= 0.25*budget:
                await afficher_notification(ft.Icons.INFO, ft.Colors.YELLOW, f"Budget restant, {abs(rest):.2f} € restant")
            else:
                await afficher_notification(ft.Icons.CHECK, ft.Colors.GREEN, f"Dépense ajoutée ({abs(rest):.2f} € restant)")
        else:
            await afficher_notification(ft.Icons.CHECK, ft.Colors.GREEN, "Dépense bien ajoutée")
        
    async def delete_depense(id):
        
        def delete():
            for depense in DEPENSES:
                if depense["id"] == id:
                    DEPENSES.remove(depense)
                    break
            storage = ft.SharedPreferences()
            asyncio.create_task(storage.set(f"save_{datetime.datetime.now().year}_{datetime.datetime.now().month}", json.dumps(DEPENSES)))
            asyncio.create_task(afficher_notification(ft.Icons.CHECK, ft.Colors.GREEN, "Dépense bien supprimée"))
            asyncio.create_task(navigate_to(0))
            
        def cancel():
            dlg.open = False
            page.update()
            
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Supprimer la dépense"),
            content=ft.Text("Voulez-vous vraiment supprimer cette dépense ?"),
            actions=[
                ft.Row(
                    controls=[
                        ft.IconButton(
                            ft.Icon(ft.Icons.DELETE, ft.Colors.WHITE),
                            on_click=delete,
                            bgcolor=ft.Colors.RED,
                            expand=True
                        ),
                        ft.IconButton(
                            icon=ft.Icon(ft.Icons.CANCEL, ft.Colors.WHITE),
                            on_click=cancel,
                            bgcolor=ft.Colors.SURFACE_CONTAINER_LOWEST,
                            expand=True
                        )
                    ] 
                )
            ]
        )
            
        page.show_dialog(
            dlg
        )
        
    async def add_depense():
        nonlocal TEMP
        titre = page.views[-1].controls[1].controls[0].content.controls[0].controls[0].value
        if titre == "":
            await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "Le titre est vide")
            return
        try:
            montant = float(page.views[-1].controls[1].controls[0].content.controls[1].controls[0].value)
        except:
            await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "Le montant est vide")
            return
        if montant == 0.00:
            await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "Le montant est nul")
            return
        cat = page.views[-1].controls[1].controls[0].content.controls[2].controls[0].content.value
        if cat == None:
            await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "La catégorie n'est pas séléctionnée")
            return
        if TEMP == None:
            await afficher_notification(ft.Icons.CLOSE, ft.Colors.RED, "La date n'est pas séléctionnée")
            return
        
        depense = {
            "id": generate_id(), 
            "montant": montant, 
            "catégorie": cat,
            "titre": titre,
            "date": str(TEMP), 
            "note": page.views[-1].controls[1].controls[0].content.controls[4].controls[0].value
        }
        DEPENSES.append(depense)
        storage = ft.SharedPreferences()
        await storage.set(f"save_{datetime.datetime.now().year}_{datetime.datetime.now().month}", json.dumps(DEPENSES))
        TEMP = None
        page.views[-1].controls[1].controls[0].content.controls[0].controls[0].value = ""
        page.views[-1].controls[1].controls[0].content.controls[1].controls[0].value = ""
        page.views[-1].controls[1].controls[0].content.controls[2].controls[0].content.value = None
        page.views[-1].controls[1].controls[0].content.controls[3].controls[1].value = ""
        page.views[-1].controls[1].controls[0].content.controls[4].controls[0].value = ""
        page.update()
        
        budget = cat_id_to(cat, "budget")
        if float(budget) > 0:
            budget = float(budget)
            spent = sum(dep["montant"] for dep in DEPENSES if dep["catégorie"] == cat)
            rest = budget - spent
            if rest < 0:
                await afficher_notification(ft.Icons.CANCEL, ft.Colors.RED, f"Budget dépassé de {abs(rest):.2f} €")
            elif rest <= 0.25*budget:
                await afficher_notification(ft.Icons.WARNING, ft.Colors.YELLOW, f"Budget restant, {abs(rest):.2f} € restant")
            else:
                await afficher_notification(ft.Icons.CHECK, ft.Colors.GREEN, f"Dépense ajoutée ({abs(rest):.2f} € restant)")
        else:
            await afficher_notification(ft.Icons.CHECK, ft.Colors.GREEN, "Dépense bien ajoutée")
            
    async def handle_date_change(value: datetime.date, show_zone):
        nonlocal TEMP
        if value is not None:
            value = value.astimezone()
            TEMP = value
            show_zone.value = format_date(value)
            page.update()
        else:
            page.update()
    
    def route_change():
        page.views.clear()

        if page.route.startswith("/Detail/"):
            id = page.route.split("/")[-1]
            page.views.append(view_detail(id))
        elif page.route == "/Ajouter":
            page.views.append(view_ajouter())
        elif page.route == "/Stats":
            page.views.append(view_stats())
            build_stats_graph("Tout")
        elif page.route == "/Budget":
            page.views.append(view_budget())
        elif page.route == "/Settings":
            page.views.append(view_settings())
        else:
            page.views.append(view_accueil())

        page.update()

    async def view_pop(e):
        if e.view is not None:
            page.views.remove(e.view)
            top_view = page.views[-1]
            await page.push_route(top_view.route)

    page.views.append(view_loading())
    page.update()
    
    await load_data()
    
    page.views.pop()
    
    page.on_route_change = route_change
    page.on_view_pop = view_pop
    route_change()
    
    page.update()
    
    if not DONE_TUTO:
        await open_tuto_dlg(0)
        await gen_def_cat()
        page.update()

ft.run(main)