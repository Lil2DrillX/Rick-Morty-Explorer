from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QLineEdit, QTextEdit, QTabWidget, QListWidget, QTableWidget, QTableWidgetItem,
    QComboBox, QMessageBox
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from api import *
from storage import *
import requests

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        try:
            self.setWindowTitle("Rick & Morty Explorer")
            self.resize(900, 700)
            self.tabs = QTabWidget()
            self.setCentralWidget(self.tabs)

            
            self.tab_character = QWidget()
            self.tab_random = QWidget()
            self.tab_episode = QWidget()
            self.tab_location = QWidget()
            self.tab_episodes_list = QWidget()
            self.tab_encyclopedia = QWidget()
            self.tab_history = QWidget()

            for tab, name in [
                (self.tab_character, "Поиск персонажа"),
                (self.tab_random, "Случайный персонаж"),
                (self.tab_episode, "Поиск эпизода"),
                (self.tab_location, "Поиск локации"),
                (self.tab_episodes_list, "Список эпизодов"),
                (self.tab_encyclopedia, "Энциклопедия"),
                (self.tab_history, "История")
            ]:
                self.tabs.addTab(tab, name)

            self.setup_tab_character()
            self.setup_tab_random()
            self.setup_tab_episode()
            self.setup_tab_location()
            self.setup_tab_episodes_list()
            self.setup_tab_encyclopedia()
            self.setup_tab_history()
        except Exception as e:
            print(f"Ошибка инициализации окна: {e}")

   
    def setup_tab_character(self):
        layout = QVBoxLayout()
        hlayout = QHBoxLayout()
        self.char_input = QLineEdit()
        self.char_input.setPlaceholderText("Введите имя персонажа")
        btn_find = QPushButton("Найти")
        btn_find.clicked.connect(self.get_character)
        hlayout.addWidget(self.char_input)
        hlayout.addWidget(btn_find)

        self.char_image = QLabel()
        self.char_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.char_output = QTextEdit()
        self.char_output.setReadOnly(True)
        btn_add = QPushButton("Добавить в энциклопедию")
        btn_add.clicked.connect(self.add_char_to_encyclopedia)

        layout.addLayout(hlayout)
        layout.addWidget(self.char_image)
        layout.addWidget(self.char_output)
        layout.addWidget(btn_add)
        self.tab_character.setLayout(layout)

    def get_character(self):
        try:
            name = self.char_input.text().strip()
            if not name:
                QMessageBox.warning(self, "Ошибка", "Введите имя персонажа")
                return
            data = find_character_by_name(name)
            self.display_character(data)
        except Exception as e:
            print(f"Ошибка get_character: {e}")

    def display_character(self, data):
        try:
            if not data or "results" not in data:
                self.char_output.setText("Персонаж не найден")
                self.char_image.clear()
                add_history(f"Персонаж '{self.char_input.text()}' не найден")
                return
            ch = data["results"][0]
            text = (
                f"Имя: {ch.get('name','')}\n"
                f"Статус: {ch.get('status','')}\n"
                f"Вид: {ch.get('species','')}\n"
                f"Локация: {ch.get('location',{}).get('name','')}\n"
                f"Эпизодов: {len(ch.get('episode',[]))}"
            )
            self.char_output.setText(text)

            img_url = ch.get("image")
            self.load_image(img_url, self.char_image)

            add_history(f"Найден персонаж: {ch.get('name','')}")
        except Exception as e:
            print(f"Ошибка display_character: {e}")

    def add_char_to_encyclopedia(self):
        try:
            data = find_character_by_name(self.char_input.text())
            if not data or "results" not in data:
                QMessageBox.warning(self, "Ошибка", "Персонаж не найден")
                return
            ch = data["results"][0]
            record = {
                "name": ch.get("name",""),
                "status": ch.get("status",""),
                "species": ch.get("species",""),
                "location": ch.get("location",{}).get("name",""),
                "episodes": len(ch.get("episode",[]))
            }
            save_to_encyclopedia(record)
            QMessageBox.information(self, "Сохранено", f"{ch.get('name','')} добавлен в энциклопедию")
            add_history(f"Добавлен в энциклопедию: {ch.get('name','')}")
            self.refresh_encyclopedia()
        except Exception as e:
            print(f"Ошибка add_char_to_encyclopedia: {e}")

    def setup_tab_random(self):
        layout = QVBoxLayout()
        btn_random = QPushButton("🎲 Получить случайного персонажа")
        btn_random.clicked.connect(self.get_random_character)
        self.random_image = QLabel()
        self.random_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.random_output = QTextEdit()
        self.random_output.setReadOnly(True)
        btn_add = QPushButton("Добавить в энциклопедию")
        btn_add.clicked.connect(self.add_random_to_encyclopedia)
        layout.addWidget(btn_random)
        layout.addWidget(self.random_image)
        layout.addWidget(self.random_output)
        layout.addWidget(btn_add)
        self.tab_random.setLayout(layout)

    def get_random_character(self):
        try:
            data = random_character()
            if not data:
                self.random_output.setText("Ошибка получения персонажа")
                self.random_image.clear()
                add_history("Случайный персонаж: ошибка")
                return
            ch = data
            text = (
                f"Имя: {ch.get('name','')}\n"
                f"Статус: {ch.get('status','')}\n"
                f"Вид: {ch.get('species','')}\n"
                f"Локация: {ch.get('location',{}).get('name','')}\n"
                f"Эпизодов: {len(ch.get('episode',[]))}"
            )
            self.random_output.setText(text)
            img_url = ch.get("image")
            self.load_image(img_url, self.random_image)
            add_history(f"Случайный персонаж: {ch.get('name','')}")
        except Exception as e:
            print(f"Ошибка get_random_character: {e}")

    def add_random_to_encyclopedia(self):
        try:
            text = self.random_output.toPlainText()
            if not text:
                return
            name_line = text.splitlines()[0]
            name = name_line.replace("Имя: ", "")
            data = find_character_by_name(name)
            if not data or "results" not in data:
                return
            ch = data["results"][0]
            record = {
                "name": ch.get("name",""),
                "status": ch.get("status",""),
                "species": ch.get("species",""),
                "location": ch.get("location",{}).get("name",""),
                "episodes": len(ch.get("episode",[]))
            }
            save_to_encyclopedia(record)
            QMessageBox.information(self, "Сохранено", f"{ch.get('name','')} добавлен в энциклопедию")
            add_history(f"Добавлен в энциклопедию: {ch.get('name','')}")
            self.refresh_encyclopedia()
        except Exception as e:
            print(f"Ошибка add_random_to_encyclopedia: {e}")

    
    def setup_tab_episode(self):
        layout = QVBoxLayout()
        hlayout = QHBoxLayout()
        self.episode_input = QLineEdit()
        self.episode_input.setPlaceholderText("Введите номер или код эпизода (S01E05)")
        btn_find = QPushButton("Найти")
        btn_find.clicked.connect(self.get_episode)
        hlayout.addWidget(self.episode_input)
        hlayout.addWidget(btn_find)
        self.episode_output = QTextEdit()
        self.episode_output.setReadOnly(True)
        layout.addLayout(hlayout)
        layout.addWidget(self.episode_output)
        self.tab_episode.setLayout(layout)

    def get_episode(self):
        try:
            code = self.episode_input.text().strip()
            if not code:
                QMessageBox.warning(self, "Ошибка", "Введите номер эпизода")
                return
            ep = get_episode_by_number(code)
            if not ep:
                self.episode_output.setText("Эпизод не найден")
                add_history(f"Поиск эпизода '{code}' — не найдено")
                return
            text = (
                f"Название: {ep.get('name','')}\n"
                f"Дата выхода: {ep.get('air_date','')}\n"
                f"Код: {ep.get('episode','')}\n"
                f"Персонажи (первые 5):\n"
            )
            chars = ep.get("characters", [])[:5]
            for url in chars:
                ch = safe_request(url)
                if ch and "name" in ch:
                    text += f"- {ch['name']}\n"
                else:
                    text += f"- (не удалось загрузить)\n"
            self.episode_output.setText(text)
            add_history(f"Просмотр эпизода: {ep.get('name','')}")
        except Exception as e:
            print(f"Ошибка get_episode: {e}")

    
    def setup_tab_location(self):
        layout = QVBoxLayout()
        hlayout = QHBoxLayout()
        self.location_input = QLineEdit()
        self.location_input.setPlaceholderText("Введите имя локации")
        btn_find = QPushButton("Найти")
        btn_find.clicked.connect(self.get_location)
        hlayout.addWidget(self.location_input)
        hlayout.addWidget(btn_find)
        self.location_output = QTextEdit()
        self.location_output.setReadOnly(True)
        layout.addLayout(hlayout)
        layout.addWidget(self.location_output)
        self.tab_location.setLayout(layout)

    def get_location(self):
        try:
            name = self.location_input.text().strip()
            if not name:
                QMessageBox.warning(self, "Ошибка", "Введите имя локации")
                return
            loc = find_location_by_name(name)
            if not loc:
                self.location_output.setText("Локация не найдена")
                add_history(f"Поиск локации '{name}' — не найдено")
                return
            text = (
                f"Название: {loc.get('name','')}\n"
                f"Тип: {loc.get('type','')}\n"
                f"Измерение: {loc.get('dimension','')}\n"
                f"Количество жителей: {len(loc.get('residents',[]))}"
            )
            self.location_output.setText(text)
            add_history(f"Просмотр локации: {loc.get('name','')}")
        except Exception as e:
            print(f"Ошибка get_location: {e}")

    
    def setup_tab_episodes_list(self):
        layout = QVBoxLayout()
        hlayout = QHBoxLayout()
        self.season_filter = QComboBox()
        self.season_filter.addItem("Все сезоны")
        btn_load = QPushButton("📥 Загрузить список эпизодов")
        btn_load.clicked.connect(self.load_episodes)
        hlayout.addWidget(self.season_filter)
        hlayout.addWidget(btn_load)
        self.episodes_table = QTableWidget()
        self.episodes_table.setColumnCount(4)
        self.episodes_table.setHorizontalHeaderLabels(["№", "Название", "Код", "Дата выхода"])
        layout.addLayout(hlayout)
        layout.addWidget(self.episodes_table)
        self.tab_episodes_list.setLayout(layout)

    def load_episodes(self):
        try:
            episodes = list_all_episodes()
            self.episodes_table.setRowCount(0)
            for i, ep in enumerate(episodes):
                self.episodes_table.insertRow(i)
                self.episodes_table.setItem(i, 0, QTableWidgetItem(str(i+1)))
                self.episodes_table.setItem(i, 1, QTableWidgetItem(ep.get("name","")))
                self.episodes_table.setItem(i, 2, QTableWidgetItem(ep.get("episode","")))
                self.episodes_table.setItem(i, 3, QTableWidgetItem(ep.get("air_date","")))
            add_history("Просмотр списка эпизодов")
        except Exception as e:
            print(f"Ошибка load_episodes: {e}")


    def setup_tab_encyclopedia(self):
        layout = QVBoxLayout()
        self.encyclopedia_list = QListWidget()
        self.encyclopedia_output = QTextEdit()
        self.encyclopedia_output.setReadOnly(True)
        btn_delete = QPushButton("Удалить выделенное")
        btn_delete.clicked.connect(self.delete_from_encyclopedia)
        btn_clear = QPushButton("Очистить энциклопедию")
        btn_clear.clicked.connect(self.clear_encyclopedia)
        layout.addWidget(self.encyclopedia_list)
        layout.addWidget(self.encyclopedia_output)
        layout.addWidget(btn_delete)
        layout.addWidget(btn_clear)
        self.tab_encyclopedia.setLayout(layout)
        self.refresh_encyclopedia()
        self.encyclopedia_list.itemClicked.connect(self.show_encyclopedia_details)

    def refresh_encyclopedia(self):
        self.encyclopedia_list.clear()
        enc = load_encyclopedia()
        for ch in enc:
            self.encyclopedia_list.addItem(ch.get("name",""))

    def show_encyclopedia_details(self, item):
        try:
            enc = load_encyclopedia()
            for ch in enc:
                if ch.get("name","") == item.text():
                    text = (
                        f"Имя: {ch.get('name','')}\n"
                        f"Статус: {ch.get('status','')}\n"
                        f"Вид: {ch.get('species','')}\n"
                        f"Локация: {ch.get('location','')}\n"
                        f"Эпизодов: {ch.get('episodes','')}"
                    )
                    self.encyclopedia_output.setText(text)
        except Exception as e:
            print(f"Ошибка show_encyclopedia_details: {e}")

    def delete_from_encyclopedia(self):
        try:
            item = self.encyclopedia_list.currentItem()
            if not item:
                return
            enc = load_encyclopedia()
            enc = [ch for ch in enc if ch.get("name","") != item.text()]
            with open("encyclopedia.json","w", encoding="utf-8") as f:
                json.dump(enc, f, ensure_ascii=False, indent=2)
            self.refresh_encyclopedia()
        except Exception as e:
            print(f"Ошибка delete_from_encyclopedia: {e}")

    def clear_encyclopedia(self):
        try:
            with open("encyclopedia.json","w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=2)
            self.refresh_encyclopedia()
        except Exception as e:
            print(f"Ошибка clear_encyclopedia: {e}")

  
    def setup_tab_history(self):
        layout = QVBoxLayout()
        self.history_output = QTextEdit()
        self.history_output.setReadOnly(True)
        btn_export = QPushButton("Экспорт истории в JSON")
        btn_export.clicked.connect(self.export_history)
        layout.addWidget(self.history_output)
        layout.addWidget(btn_export)
        self.tab_history.setLayout(layout)
        self.refresh_history()

    def refresh_history(self):
        hist = load_history()
        self.history_output.setText("\n".join(hist))

    def export_history(self):
        try:
            hist = load_history()
            with open("history_export.json","w", encoding="utf-8") as f:
                json.dump(hist, f, ensure_ascii=False, indent=2)
            QMessageBox.information(self, "Экспорт", "История экспортирована в history_export.json")
        except Exception as e:
            print(f"Ошибка export_history: {e}")

    
    def load_image(self, url, label):
        try:
            if url:
                resp = requests.get(url, timeout=5)
                resp.raise_for_status()
                pixmap = QPixmap()
                pixmap.loadFromData(resp.content)
                label.setPixmap(pixmap.scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio))
            else:
                label.clear()
        except Exception as e:
            print(f"Ошибка загрузки картинки: {e}")
            label.clear()
