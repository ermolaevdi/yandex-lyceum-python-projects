# -*- coding: utf-8 -*-
import random
import sys
import os
from enum import IntEnum

from PyQt5.QtCore import Qt, QUrl, QTimer
from PyQt5.QtGui import QFont, QPalette, QIcon
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtWidgets import QLabel, QWidget, QApplication, QGridLayout, QMessageBox, QPushButton, QComboBox


class FifteenGame(QWidget):
    """ FifteenGame main program """

    def __init__(self):
        super().__init__()
        self.game = False
        self.level = 1
        self.blocks = []
        self.numbers = []
        self.zero_row = 0
        self.zero_column = 0
        self.number_of_moves = 0
        self.time = 0
        self.gltMain = QGridLayout()
        self.media_player = QMediaPlayer()
        self.media_content = QMediaContent(QUrl.fromLocalFile("victory_melody.wav"))
        self.level_label = QLabel("Сложность:", self)
        self.level_combobox = QComboBox(self)
        self.about_button = QPushButton("О программе", self)
        self.start_button = QPushButton("СТАРТ", self)
        self.reset_button = QPushButton("СБРОС", self)
        self.moves_label = QLabel("Рекорд ходов:", self)
        self.moves_records = QLabel(self.read_moves_records(1), self)
        self.games_label = QLabel("Сыгранных игр:", self)
        self.games_played = QLabel(self.read_games_played(1), self)
        self.steps_label = QLabel("Сделано ходов:", self)
        self.steps = QLabel("0", self)
        self.timer = QTimer()
        self.time_label = QLabel("Время:", self)
        self.timer_label = QLabel("00:00", self)
        self.ui()

    def ui(self):
        # Макет
        self.setLayout(self.gltMain)
        # Ширина и высота окна
        self.setFixedSize(600, 600)
        # Заголовок окна
        self.setWindowTitle('! Fifteen game by Dmitriy Ermolaev !')
        # Цвет фона окна
        self.setStyleSheet("background-color:#C0C0C0;")
        # Иконка
        self.setWindowIcon(QIcon('icon.ico'))

        # "Сложность:"
        self.level_label.setGeometry(60, 573, 75, 20)

        # "Сделано ходов:"
        self.steps_label.setGeometry(60, 550, 95, 20)
        # Вывод количества ходов
        self.steps.setGeometry(160, 550, 95, 20)

        # "Рекорд ходов:"
        self.moves_label.setGeometry(327, 550, 95, 20)
        # Вывод рекордов ходов
        self.moves_records.setGeometry(430, 548, 95, 40)

        # "Сыгранных игр:"
        self.games_label.setGeometry(327, 570, 95, 20)
        # Вывод количества сыгранных игр
        self.games_played.setGeometry(430, 568, 95, 40)

        # Выбор уровня
        self.level_combobox.setGeometry(140, 573, 120, 20)
        self.level_combobox.addItems(["Уровень 1", "Уровень 2", "Уровень 3", "Уровень 4", "Уровень 5",
                                      "Уровень 6", "Уровень 7"])
        self.level_combobox.currentIndexChanged.connect(self.level_changed)

        # "О программе"
        self.about_button.setGeometry(86, 13, 86, 30)
        self.about_button.clicked.connect(self.show_about_dialog)

        # "СТАРТ"
        self.start_button.setGeometry(258, 13, 86, 30)
        self.start_button.clicked.connect(self.initialization)

        # "СБРОС"
        self.reset_button.setGeometry(430, 13, 86, 30)
        self.reset_button.clicked.connect(self.reset)
        self.reset_button.setEnabled(self.game)

        # Таймер
        self.timer_label.setGeometry(483, 570, 40, 20)
        self.timer.timeout.connect(self.update_time)
        self.time_label.setGeometry(480, 550, 40, 20)

        self.starting()
        self.show()

    # Вывод игрового поля
    def starting(self):
        self.number_of_moves = 0
        self.numbers = list(range(1, 16))
        self.numbers.append(0)
        # Добавляем число в двумерный массив
        for row in range(4):
            self.blocks.append([])
            for column in range(4):
                temp = self.numbers[row * 4 + column]
                if temp == 0:
                    self.zero_row = row
                    self.zero_column = column
                self.blocks[row].append(temp)

        # print(self.blocks)
        self.update_panel()

    # Экстренное завершение программы
    def reset(self):
        self.game = False
        # Перезагрузка всех кнопок
        self.start_button.setEnabled(not self.game)
        self.reset_button.setEnabled(self.game)
        self.level_combobox.setEnabled(not self.game)
        self.steps.setText("0")
        self.blocks = []
        # Остановка таймера
        self.timer.stop()
        self.time = 0
        self.timer_label.setText("00:00")
        # Вызов макета - игрового поля
        self.starting()

    # Инициализируем макет
    def initialization(self):
        self.blocks = []
        self.starting()

        # Расстановка позиции игрового поля
        stir_counter = False
        while stir_counter is False:
            count = 0
            zero_location = False

            # Количество перемешиваний
            # print(self.level)
            n = 1
            if self.level == 1:
                n = 8
            elif self.level == 2:
                n = 27
            elif self.level == 3:
                n = 64
            elif self.level == 4:
                n = 128
            elif self.level == 5:
                n = 216
            elif self.level == 6:
                n = 343
            elif self.level == 7:
                n = 512

            for i in range(n):
                random_num = random.randint(0, 3)
                self.move(Movement(random_num))

            # Проверка головоломки на возможность её решения
            for row in range(4):
                for column in range(4):
                    if (self.blocks[row][column] == 0) and (row == 0) and (column == 0):
                        count += row
                        zero_location = False
                    elif (self.blocks[row][column] == 0) and (row != 0) and (column != 0):
                        count += row
                        zero_location = True
                    elif (row == 3) and (column == 3) and (zero_location == False):
                        pass
                    elif (zero_location == True) and (row != 0):
                        if self.blocks[row - 1][3] == 0:
                            if self.blocks[row - 1][2] < self.blocks[row][column]:
                                count += 1
                    elif (zero_location == True) and (column != 0):
                        if self.blocks[row][column - 1] == 0:
                            if column == 0:
                                if self.blocks[row - 1][3] < self.blocks[row][column]:
                                    count += 1
                                else:
                                    if self.blocks[row][column - 2] < self.blocks[row][column]:
                                        count += 1

            if (count % 2) == 0:
                stir_counter = True

        # Перезагрузка всех кнопок
        self.game = True
        self.start_button.setEnabled(not self.game)
        self.reset_button.setEnabled(self.game)
        self.level_combobox.setEnabled(not self.game)
        # Запуск таймера
        self.timer.start(1000)

        self.update_panel()

    # Выпадающий список (комбобокс) для выбора уровня
    def level_changed(self, index):
        self.level = int(self.level_combobox.itemText(index)[-1:])
        self.moves_records.setText(self.read_moves_records(self.level))
        self.games_played.setText(self.read_games_played(self.level))

    # Обнаружение события нажатия клавиши
    def keyPressEvent(self, event):
        if self.game:
            key = event.key()
            # Обновление количества сделанных ходов
            self.number_of_moves += 1
            self.steps.setText(str(self.number_of_moves))
            if key == Qt.Key_8:
                self.move(Movement.UP)
            if key == Qt.Key_2:
                self.move(Movement.DOWN)
            if key == Qt.Key_4:
                self.move(Movement.LEFT)
            if key == Qt.Key_6:
                self.move(Movement.RIGHT)

            self.update_panel()

            # Если игра завершилась...
            if self.check_result():
                self.game = False
                self.steps.setText("0")

                # Перезагрузка всех кнопок
                self.start_button.setEnabled(not self.game)
                self.reset_button.setEnabled(self.game)
                self.level_combobox.setEnabled(not self.game)

                # Остановка таймера
                self.timer.stop()
                self.time = 0
                self.timer_label.setText("00:00")

                self.blocks = []

                # Сохранение и вывод количества сыгранных игр на данном уровне
                self.write_games_played(self.level, int(self.read_games_played(self.level)) + 1)
                self.games_played.setText(self.read_games_played(self.level))

                # Если установлен новый рекорд ходов на данном уровне
                # print(self.number_of_moves)
                rff = int(self.read_moves_records(self.level))
                if rff > self.number_of_moves:
                    self.write_moves_records(self.level, self.number_of_moves)
                    self.moves_records.setText(self.read_moves_records(self.level))

                congratulations = ["Поздравлю с победой!\nВы усовершенствовали свои навыки и продемонстрировали их "
                                   "на практике!",
                                   "Поздравляю с решением головоломки!\nПопробуй-ка обыграть меня ещё раз!",
                                   "Ура! Теперь Вы поднялись на ещё одну ступеньку выше! Поздравляю Вас, мастер игры в"
                                   " 'Пятнашки' :)",
                                   "Отличная новость!\nЖелаю не останавливаться на достигнутом и двигаться только "
                                   "вперёд!",
                                   "Поздравляю Вас с по-настоящему блестящим уровнем мастерства в игре "
                                   "'Пятнашки' :)\nПусть удача и успех сопутствуют на пути к победе!",
                                   "Вау, какой у Вас превосходный уровень!\nВаши старания наконец-то были "
                                   "вознаграждены :)",
                                   "Просто класс!\nВы - покоритель игры 'Пятнашки'\n(=^･ｪ^=)"]

                random_number = random.randint(0, len(congratulations) - 1)
                # Включение музыки
                self.start_music()
                # Поздравительное сообщение
                if QMessageBox.Ok == QMessageBox.information(self, "Результат", congratulations[random_number]):
                    self.starting()

    # Алгоритм перемещения блока
    def move(self, movement):
        if movement == Movement.UP:  # Вверх
            if self.zero_row != 3:
                self.blocks[self.zero_row][self.zero_column] = self.blocks[self.zero_row + 1][self.zero_column]
                self.blocks[self.zero_row + 1][self.zero_column] = 0
                self.zero_row += 1
        if movement == Movement.DOWN:  # Вниз
            if self.zero_row != 0:
                self.blocks[self.zero_row][self.zero_column] = self.blocks[self.zero_row - 1][self.zero_column]
                self.blocks[self.zero_row - 1][self.zero_column] = 0
                self.zero_row -= 1
        if movement == Movement.LEFT:  # Влево
            if self.zero_column != 3:
                self.blocks[self.zero_row][self.zero_column] = self.blocks[self.zero_row][self.zero_column + 1]
                self.blocks[self.zero_row][self.zero_column + 1] = 0
                self.zero_column += 1
        if movement == Movement.RIGHT:  # Вправо
            if self.zero_column != 0:
                self.blocks[self.zero_row][self.zero_column] = self.blocks[self.zero_row][self.zero_column - 1]
                self.blocks[self.zero_row][self.zero_column - 1] = 0
                self.zero_column -= 1

    # Обновление панели
    def update_panel(self):
        for row in range(4):
            for column in range(4):
                self.gltMain.addWidget(Block(self.blocks[row][column]), row, column)
                # print(self.blocks)
        self.setLayout(self.gltMain)

    # Проверка состояния игрового поля
    def check_result(self):
        # Проверка: равно ли значение блока в правом нижнем углу 0?
        if self.blocks[3][3] != 0:
            return False
        for row in range(4):
            for column in range(4):
                # Проверка: если значение блока в правом нижнем углу 0, то пропуск
                if row == 3 and column == 3:
                    pass
                # Проверка: является ли номер квадратного блока правильным?
                elif self.blocks[row][column] != row * 4 + column + 1:
                    return False
        return True

    # Функция для чтения из файла рекордов ходов
    def read_moves_records(self, line_number):
        # Путь к файлу
        file_path = 'records.txt'

        # Проверка существования файла
        if not os.path.exists(file_path):
            self.write_moves_records(1, 10000)
            # Вывод сообщения об ошибке, если файл отсутствует
            # QMessageBox.critical(None, "Ошибка", "Данного файла не существует")
            # return

        # Чтение строки из файла
        with open(file_path, 'r') as file:
            lines = file.readlines()

            # Если количество строк меньше заданного номера строки, выводим сообщение об ошибке
            if len(lines) < line_number:
                # print(len(lines))
                # Вывод сообщения об ошибке
                QMessageBox.critical(None, "Ошибка", "В файле нет значения для указанного уровня")
                return

            return str(lines[line_number - 1])
            # QMessageBox.information(None, "Значение", f"Число: {number}")

    # Функция для записи в файл рекордов ходов
    def write_moves_records(self, line_number, record_number):
        # Путь к файлу
        file_path = 'records.txt'

        # Создание файла, если он не существует
        if not os.path.exists(file_path):
            open(file_path, 'w').close()

        # Запись значения в соответствующую строку файла
        with open(file_path, 'r+') as file:
            lines = file.readlines()
            # print(len(lines))
            # Если количество строк меньше общего количества, то добавляем недостающие строки
            if len(lines) < 7:
                # print(len(lines))
                while len(lines) < 7:
                    lines += ['10000\n']

            # Записываем значение на нужную строку
            lines[line_number - 1] = str(record_number) + '\n'
            # Устанавливаем указатель файла в начало
            file.seek(0)
            # Записываем измененные строки в файл
            file.writelines(lines)

    # Функция для чтения из файла количества сыгранных игр
    def read_games_played(self, line_number):
        # Путь к файлу
        file_path = 'games.txt'

        # Проверка существования файла
        if not os.path.exists(file_path):
            self.write_games_played(1, 0)
            # Вывод сообщения об ошибке, если файл отсутствует
            # QMessageBox.critical(None, "Ошибка", "Данного файла не существует")
            # return

        # Чтение строки из файла
        with open(file_path, 'r') as file:
            lines = file.readlines()

            # Если количество строк меньше заданного номера строки, выводим сообщение об ошибке
            if len(lines) < line_number:
                # print(len(lines))
                # Вывод сообщения об ошибке
                QMessageBox.critical(None, "Ошибка", "В файле нет значения для указанного уровня")
                return

            return str(lines[line_number - 1])
            # QMessageBox.information(None, "Значение", f"Число: {number}")

    # Функция для записи в файл количества сыгранных игр
    def write_games_played(self, line_number, number_of_games):
        # Путь к файлу
        file_path = 'games.txt'

        # Создание файла, если он не существует
        if not os.path.exists(file_path):
            open(file_path, 'w').close()

        # Запись значения в соответствующую строку файла
        with open(file_path, 'r+') as file:
            lines = file.readlines()
            # print(len(lines))
            # Если количество строк меньше общего количества, то добавляем недостающие строки
            if len(lines) < 7:
                # print(len(lines))
                while len(lines) < 7:
                    lines += ['0\n']

            # Записываем значение на нужную строку
            lines[line_number - 1] = str(number_of_games) + '\n'
            # Устанавливаем указатель файла в начало
            file.seek(0)
            # Записываем измененные строки в файл
            file.writelines(lines)

    # Поздравительная музыка
    def start_music(self):
        # self.media_player = QMediaPlayer()
        # Воспроизводимый файл с музыкой
        # self.media_content = QMediaContent(QUrl.fromLocalFile("victory_melody.wav"))
        self.media_player.setMedia(self.media_content)
        self.media_player.play()

    # Обновляем отображение времени
    def update_time(self):
        self.time += 1
        minutes = self.time // 60
        seconds = self.time % 60
        # Формат времени
        time_str = '{:02d}:{:02d}'.format(minutes, seconds)
        self.timer_label.setText(time_str)

    # Диалоговое окно - "О программе"
    def show_about_dialog(self):
        about_text = "Пятнашки - головоломка, которой многие из нас развлекались в свободное время детства. " \
                     "Некоторые люди полагают, что пятнашки изобретены в Советском Союзе, но это не совсем так, " \
                     "ведь игра придумана аж в конце 19 века!\n\n" \
                     "Игровое поле разделено на квадраты. При нужном расположении они создают цельную картину, " \
                     "как пазл. При старте программа перемешивает части изображения случайным способом. " \
                     "Есть одно пустое поле, на которое можно переместить соседний рисунок. " \
                     "Таким образом, перемещая изображения, игроку необходимо восстановить начальную картинку." \
                     "\n\nПеремещение вверх: цифра 8.\nПеремещение вниз: цифра 2.\n" \
                     "Перемещение вправо: цифра 6.\nПеремещение влево: цифра 4.\n\n" \
                     "Удачи и успехов Вам при решении различных головоломок!\n\n\nPS: " \
                     "Разработчик - Ермолаев Дмитрий :)\n© 2023"

        QMessageBox.about(self, "О программе", about_text)


class Movement(IntEnum):
    UP = 0
    DOWN = 1
    LEFT = 2
    RIGHT = 3


class Block(QLabel):
    """ Playing field """

    def __init__(self, number):
        super().__init__()
        self.number = number
        self.setFixedSize(80, 80)
        # Шрифт текста
        type_f = QFont()
        type_f.setPointSize(20)
        type_f.setBold(True)
        self.setFont(type_f)
        # Цвет текста
        palette = QPalette()
        palette.setColor(QPalette.WindowText, Qt.white)
        self.setPalette(palette)
        # Выравнивание текста
        self.setAlignment(Qt.AlignCenter)

        # Устанавливаем цвет фона, скругленный угол и текстовое содержимое блока
        if self.number == 0:
            self.setStyleSheet("background-color:white;border-radius:40px;")
        else:
            self.setStyleSheet("background-color:#CD853F;border-radius:40px;")
            self.setText(str(self.number))


if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = FifteenGame()
    ex.show()
    sys.exit(app.exec_())
