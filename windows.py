"""
Модуль с классами окон PyQt5 для форума.
"""

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QLineEdit, QPushButton, QTableWidget, 
                             QTableWidgetItem, QComboBox, QTextEdit, QDialog,
                             QMessageBox, QMenuBar, QMenu, QAction, QHeaderView,
                             QGroupBox, QScrollArea)
from PyQt5.QtCore import Qt, QDateTime
from PyQt5.QtGui import QFont, QIcon
import db
import os


class LoginWindow(QDialog):
    """Окно авторизации."""
    
    def __init__(self):
        super().__init__()
        self.current_user = None
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle('Авторизация - Форум')
        self.setFixedSize(500, 520)
        
        # Установка иконки окна
        icon_paths = ['icon.ico', 'icon.png', 'icon.jpg']
        for icon_path in icon_paths:
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
                break
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
            }
            QLabel {
                color: #333333;
            }
            QLineEdit {
                background-color: white;
                border: 2px solid #dee2e6;
                border-radius: 10px;
                padding: 14px 18px;
                font-size: 14px;
                color: #212529;
            }
            QLineEdit:focus {
                border: 2px solid #2196F3;
                background-color: #ffffff;
            }
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 16px;
                border-radius: 10px;
                font-weight: bold;
                font-size: 16px;
                border: none;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(0)
        layout.setContentsMargins(60, 50, 60, 50)
        
        # Заголовок
        title = QLabel('ВХОД В СИСТЕМУ')
        title.setFont(QFont('Segoe UI', 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #1976D2; margin-bottom: 0px; padding-bottom: 25px;")
        layout.addWidget(title)
        
        # Поле логина
        login_container = QVBoxLayout()
        login_container.setSpacing(8)
        login_label = QLabel('Логин:')
        login_label.setFont(QFont('Segoe UI', 12, QFont.Medium))
        login_label.setStyleSheet("color: #495057; font-weight: 600; padding-left: 2px;")
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText('Введите логин')
        self.login_input.setMinimumHeight(50)
        login_container.addWidget(login_label)
        login_container.addWidget(self.login_input)
        layout.addLayout(login_container)
        
        layout.addSpacing(18)
        
        # Поле пароля
        password_container = QVBoxLayout()
        password_container.setSpacing(8)
        password_label = QLabel('Пароль:')
        password_label.setFont(QFont('Segoe UI', 12, QFont.Medium))
        password_label.setStyleSheet("color: #495057; font-weight: 600; padding-left: 2px;")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Введите пароль')
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(50)
        password_container.addWidget(password_label)
        password_container.addWidget(self.password_input)
        layout.addLayout(password_container)
        
        layout.addSpacing(25)
        
        # Кнопка входа
        self.login_button = QPushButton('Войти')
        self.login_button.clicked.connect(self.login)
        self.login_button.setMinimumHeight(52)
        layout.addWidget(self.login_button)
        
        layout.addSpacing(15)
        
        # Кнопка регистрации
        register_button = QPushButton('Регистрация')
        register_button.clicked.connect(self.show_register)
        register_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 14px;
                border-radius: 10px;
                font-weight: bold;
                font-size: 15px;
                border: none;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        register_button.setMinimumHeight(52)
        layout.addWidget(register_button)
        
        layout.addSpacing(12)
        
        # Подсказка
        hint = QLabel('По умолчанию: admin/admin, user/user')
        hint.setStyleSheet("color: #6c757d; font-size: 11px; padding-top: 5px;")
        hint.setAlignment(Qt.AlignCenter)
        hint.setWordWrap(True)
        layout.addWidget(hint)
        
        self.setLayout(layout)
        
        # Enter для входа
        self.password_input.returnPressed.connect(self.login)
        self.login_input.returnPressed.connect(self.login)
        
        # Фокус на поле логина
        self.login_input.setFocus()
    
    def login(self):
        username = self.login_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, 'Ошибка', 'Введите логин и пароль')
            return
        
        user = db.auth_user(username, password)
        if user:
            self.current_user = user
            self.accept()  # Закрываем диалог с успешным результатом
        else:
            QMessageBox.warning(self, 'Ошибка', 'Неверный логин или пароль')
            self.password_input.clear()
    
    def show_register(self):
        """Открывает диалог регистрации."""
        dialog = RegisterDialog(self)
        if dialog.exec_() == QDialog.Accepted and dialog.registered_user:
            # Автоматически авторизуем зарегистрированного пользователя
            self.current_user = dialog.registered_user
            self.accept()  # Закрываем окно авторизации с успешным результатом


class RegisterDialog(QDialog):
    """Диалог регистрации нового пользователя."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.registered_user = None
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle('Регистрация - Форум')
        self.setFixedSize(500, 480)
        
        # Установка иконки окна
        icon_paths = ['icon.ico', 'icon.png', 'icon.jpg']
        for icon_path in icon_paths:
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
                break
        
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
            }
            QLabel {
                color: #333333;
            }
            QLineEdit {
                background-color: white;
                border: 2px solid #dee2e6;
                border-radius: 10px;
                padding: 14px 18px;
                font-size: 14px;
                color: #212529;
            }
            QLineEdit:focus {
                border: 2px solid #4CAF50;
                background-color: #ffffff;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 16px;
                border-radius: 10px;
                font-weight: bold;
                font-size: 16px;
                border: none;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton#cancel_button {
                background-color: #6c757d;
            }
            QPushButton#cancel_button:hover {
                background-color: #5a6268;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(0)
        layout.setContentsMargins(60, 45, 60, 45)
        
        # Заголовок
        title = QLabel('РЕГИСТРАЦИЯ')
        title.setFont(QFont('Segoe UI', 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #4CAF50; margin-bottom: 0px; padding-bottom: 22px;")
        layout.addWidget(title)
        
        # Поле логина
        login_container = QVBoxLayout()
        login_container.setSpacing(8)
        login_label = QLabel('Логин:')
        login_label.setFont(QFont('Segoe UI', 12, QFont.Medium))
        login_label.setStyleSheet("color: #495057; font-weight: 600; padding-left: 2px;")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('Введите логин')
        self.username_input.setMinimumHeight(48)
        login_container.addWidget(login_label)
        login_container.addWidget(self.username_input)
        layout.addLayout(login_container)
        
        layout.addSpacing(14)
        
        # Поле пароля
        password_container = QVBoxLayout()
        password_container.setSpacing(8)
        password_label = QLabel('Пароль:')
        password_label.setFont(QFont('Segoe UI', 12, QFont.Medium))
        password_label.setStyleSheet("color: #495057; font-weight: 600; padding-left: 2px;")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Введите пароль')
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(48)
        password_container.addWidget(password_label)
        password_container.addWidget(self.password_input)
        layout.addLayout(password_container)
        
        layout.addSpacing(14)
        
        # Поле подтверждения пароля
        confirm_container = QVBoxLayout()
        confirm_container.setSpacing(8)
        confirm_label = QLabel('Подтвердите пароль:')
        confirm_label.setFont(QFont('Segoe UI', 12, QFont.Medium))
        confirm_label.setStyleSheet("color: #495057; font-weight: 600; padding-left: 2px;")
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText('Повторите пароль')
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.setMinimumHeight(48)
        confirm_container.addWidget(confirm_label)
        confirm_container.addWidget(self.confirm_password_input)
        layout.addLayout(confirm_container)
        
        layout.addSpacing(14)
        
        layout.addSpacing(22)
        
        # Кнопки
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        
        register_button = QPushButton('Зарегистрироваться')
        register_button.clicked.connect(self.register)
        register_button.setMinimumHeight(52)
        button_layout.addWidget(register_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.setObjectName('cancel_button')
        cancel_button.clicked.connect(self.reject)
        cancel_button.setMinimumHeight(52)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
        # Enter для регистрации
        self.confirm_password_input.returnPressed.connect(self.register)
        
        # Фокус на поле логина
        self.username_input.setFocus()
    
    def register(self):
        """Регистрирует нового пользователя."""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        confirm_password = self.confirm_password_input.text()
        
        # Валидация
        if not username:
            QMessageBox.warning(self, 'Ошибка', 'Введите логин')
            self.username_input.setFocus()
            return
        
        if len(username) < 3:
            QMessageBox.warning(self, 'Ошибка', 'Логин должен содержать минимум 3 символа')
            self.username_input.setFocus()
            return
        
        if not password:
            QMessageBox.warning(self, 'Ошибка', 'Введите пароль')
            self.password_input.setFocus()
            return
        
        if len(password) < 4:
            QMessageBox.warning(self, 'Ошибка', 'Пароль должен содержать минимум 4 символа')
            self.password_input.setFocus()
            return
        
        if password != confirm_password:
            QMessageBox.warning(self, 'Ошибка', 'Пароли не совпадают')
            self.confirm_password_input.clear()
            self.confirm_password_input.setFocus()
            return
        
        # Проверка существования пользователя
        if db.get_user_by_username(username):
            QMessageBox.warning(self, 'Ошибка', 'Пользователь с таким логином уже существует')
            self.username_input.clear()
            self.username_input.setFocus()
            return
        
        # Создание пользователя (используем логин как ФИО)
        try:
            user = db.create_user(username, password, username, role='USER')
            self.registered_user = user
            self.accept()  # Закрываем окно регистрации, пользователь будет автоматически авторизован
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка при регистрации: {str(e)}')


class MainWindow(QMainWindow):
    """Главное окно приложения."""
    
    def __init__(self, user):
        super().__init__()
        self.current_user = user
        self.init_ui()
        self.load_topics()
    
    def init_ui(self):
        self.setWindowTitle(f'Тикет-система - {self.current_user.full_name} ({self.current_user.role})')
        self.setGeometry(100, 100, 1200, 700)
        
        # Установка иконки окна
        icon_paths = ['icon.ico', 'icon.png', 'icon.jpg']
        for icon_path in icon_paths:
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
                break
        
        # Стили для главного окна
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
                background-color: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #1976D2;
            }
            QLabel {
                color: #333333;
            }
            QComboBox {
                background-color: white;
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                padding: 8px 12px;
                min-width: 140px;
                font-size: 13px;
            }
            QComboBox:hover {
                border: 2px solid #2196F3;
            }
            QComboBox::drop-down {
                border: none;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 6px;
                gridline-color: #f0f0f0;
                selection-background-color: #E3F2FD;
            }
            QTableWidget::item {
                padding: 10px;
            }
            QTableWidget::item:selected {
                background-color: #2196F3;
                color: white;
            }
            QHeaderView::section {
                background-color: #2196F3;
                color: white;
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton {
                background-color: #f0f0f0;
                color: #333333;
                padding: 12px 24px;
                border-radius: 6px;
                font-weight: 500;
                font-size: 13px;
                border: 1px solid #e0e0e0;
                min-height: 20px;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
                border: 1px solid #bdbdbd;
            }
            QPushButton:pressed {
                background-color: #d0d0d0;
            }
        """)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Главный layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        central_widget.setLayout(main_layout)
        
        # Меню
        self.create_menu()
        
        # Панель фильтров
        filter_group = QGroupBox('Фильтры')
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(20)
        filter_layout.setContentsMargins(20, 25, 20, 20)
        
        category_label = QLabel('Категория:')
        category_label.setStyleSheet("font-weight: 500; color: #555555;")
        filter_layout.addWidget(category_label)
        self.category_filter = QComboBox()
        self.category_filter.addItem('Все категории')
        categories = db.get_all_categories()
        for cat in categories:
            self.category_filter.addItem(cat.name, cat.id)
        self.category_filter.currentIndexChanged.connect(self.load_topics)
        filter_layout.addWidget(self.category_filter)
        
        filter_layout.addStretch()
        filter_group.setLayout(filter_layout)
        main_layout.addWidget(filter_group)
        
        # Таблица тем
        self.topics_table = QTableWidget()
        self.topics_table.setColumnCount(7)
        self.topics_table.setHorizontalHeaderLabels([
            'ID', '📌', 'Заголовок', 'Автор', 'Ответы', 'Просмотры', 'Обновлено'
        ])
        self.topics_table.setColumnHidden(0, True)  # Скрываем ID
        self.topics_table.horizontalHeader().setStretchLastSection(True)
        self.topics_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.topics_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.topics_table.doubleClicked.connect(self.open_topic)
        self.topics_table.setAlternatingRowColors(True)
        self.topics_table.setStyleSheet("alternate-background-color: #f9f9f9;")
        main_layout.addWidget(self.topics_table)
        
        # Панель кнопок
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        button_layout.setContentsMargins(0, 10, 0, 0)
        
        self.create_button = QPushButton('➕ Создать тему')
        self.create_button.clicked.connect(self.create_topic)
        self.create_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 12px 24px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
                border: none;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """)
        button_layout.addWidget(self.create_button)
        
        self.open_button = QPushButton('🔍 Открыть')
        self.open_button.clicked.connect(self.open_topic)
        button_layout.addWidget(self.open_button)
        
        self.refresh_button = QPushButton('🔄 Обновить')
        self.refresh_button.clicked.connect(self.load_topics)
        button_layout.addWidget(self.refresh_button)
        
        button_layout.addStretch()
        main_layout.addLayout(button_layout)
    
    def create_menu(self):
        menubar = self.menuBar()
        
        # Меню "Форум"
        forum_menu = menubar.addMenu('Форум')
        create_action = QAction('Создать тему', self)
        create_action.triggered.connect(self.create_topic)
        forum_menu.addAction(create_action)
        
        # Меню "Пользователи" (только для ADMIN)
        if self.current_user.role == 'ADMIN':
            users_menu = menubar.addMenu('Пользователи')
            users_action = QAction('Управление пользователями', self)
            users_action.triggered.connect(self.show_users_info)
            users_menu.addAction(users_action)
            
            add_user_action = QAction('Добавить пользователя', self)
            add_user_action.triggered.connect(self.add_user)
            users_menu.addAction(add_user_action)
        
        # Меню "Выход"
        exit_action = QAction('Выход', self)
        exit_action.triggered.connect(self.close)
        menubar.addAction(exit_action)
    
    def show_users_info(self):
        """Открывает диалог управления пользователями."""
        dialog = UserManageDialog(self)
        dialog.exec_()
    
    def add_user(self):
        """Открывает диалог добавления нового пользователя."""
        dialog = AddUserDialog(self)
        if dialog.exec_():
            self.show_users_info()  # Обновляем список пользователей
    
    def load_topics(self):
        """Загружает темы форума в таблицу с учетом фильтров."""
        category_id = None
        if self.category_filter.currentIndex() > 0:
            category_id = self.category_filter.currentData()
        
        topics = db.get_topics(category_id=category_id)
        
        self.topics_table.setRowCount(len(topics))
        
        for row, topic in enumerate(topics):
            # ID (скрытая колонка)
            self.topics_table.setItem(row, 0, QTableWidgetItem(str(topic.id)))
            
            # Иконка закрепления
            pin_icon = '📌' if topic.is_pinned == 'YES' else ''
            self.topics_table.setItem(row, 1, QTableWidgetItem(pin_icon))
            
            # Заголовок
            title_item = QTableWidgetItem(topic.title)
            if topic.is_locked == 'YES':
                title_item.setText('🔒 ' + topic.title)
            self.topics_table.setItem(row, 2, title_item)
            
            # Автор
            author = db.get_user_by_id(topic.author_id)
            author_name = author.full_name if author else 'Неизвестно'
            self.topics_table.setItem(row, 3, QTableWidgetItem(author_name))
            
            # Количество ответов
            self.topics_table.setItem(row, 4, QTableWidgetItem(str(topic.posts_count)))
            
            # Просмотры
            self.topics_table.setItem(row, 5, QTableWidgetItem(str(topic.views_count)))
            
            # Дата обновления
            updated_str = topic.updated_at.strftime('%d.%m.%Y %H:%M') if topic.updated_at else ''
            self.topics_table.setItem(row, 6, QTableWidgetItem(updated_str))
        
        self.topics_table.resizeColumnsToContents()
    
    def create_topic(self):
        """Открывает диалог создания темы."""
        dialog = TopicCreateDialog(self, self.current_user)
        if dialog.exec_():
            self.load_topics()
    
    def open_topic(self):
        """Открывает диалог просмотра темы."""
        current_row = self.topics_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите тему для просмотра')
            return
        
        topic_id = int(self.topics_table.item(current_row, 0).text())
        topic = db.get_topic_by_id(topic_id)
        
        if topic:
            dialog = TopicViewDialog(self, self.current_user, topic)
            if dialog.exec_():
                self.load_topics()


class TopicCreateDialog(QDialog):
    """Диалог создания новой темы форума."""
    
    def __init__(self, parent, user):
        super().__init__(parent)
        self.user = user
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle('Создать тему')
        self.setModal(True)
        self.setMinimumWidth(600)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        
        # Заголовок темы
        title_label = QLabel('Заголовок темы:')
        title_label.setFont(QFont('Segoe UI', 11, QFont.Medium))
        title_label.setStyleSheet("color: #495057; font-weight: 600;")
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText('Введите заголовок темы')
        self.title_input.setMinimumHeight(45)
        layout.addWidget(title_label)
        layout.addWidget(self.title_input)
        
        # Категория
        category_label = QLabel('Категория:')
        category_label.setFont(QFont('Segoe UI', 11, QFont.Medium))
        category_label.setStyleSheet("color: #495057; font-weight: 600;")
        self.category_combo = QComboBox()
        categories = db.get_all_categories()
        for cat in categories:
            self.category_combo.addItem(cat.name, cat.id)
        self.category_combo.setMinimumHeight(45)
        layout.addWidget(category_label)
        layout.addWidget(self.category_combo)
        
        # Содержание (первое сообщение)
        content_label = QLabel('Содержание:')
        content_label.setFont(QFont('Segoe UI', 11, QFont.Medium))
        content_label.setStyleSheet("color: #495057; font-weight: 600;")
        self.content_input = QTextEdit()
        self.content_input.setPlaceholderText('Введите текст первого сообщения...')
        self.content_input.setMinimumHeight(200)
        layout.addWidget(content_label)
        layout.addWidget(self.content_input)
        
        # Кнопки
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        save_button = QPushButton('Создать тему')
        save_button.clicked.connect(self.save_topic)
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 12px 24px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        button_layout.addWidget(save_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
        
        self.title_input.setFocus()
    
    def save_topic(self):
        """Создает новую тему."""
        title = self.title_input.text().strip()
        content = self.content_input.toPlainText().strip()
        category_id = self.category_combo.currentData()
        
        if not title:
            QMessageBox.warning(self, 'Ошибка', 'Введите заголовок темы')
            return
        
        if not content:
            QMessageBox.warning(self, 'Ошибка', 'Введите содержание темы')
            return
        
        try:
            db.create_topic(title, content, self.user.id, category_id)
            QMessageBox.information(self, 'Успех', 'Тема создана')
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка при создании темы: {str(e)}')


class TopicViewDialog(QDialog):
    """Диалог просмотра темы форума с постами."""
    
    def __init__(self, parent, user, topic):
        super().__init__(parent)
        self.user = user
        self.topic = topic
        self.init_ui()
        self.load_posts()
    
    def init_ui(self):
        pin_icon = '📌 ' if self.topic.is_pinned == 'YES' else ''
        lock_icon = '🔒 ' if self.topic.is_locked == 'YES' else ''
        self.setWindowTitle(f'{pin_icon}{lock_icon}Тема: {self.topic.title}')
        self.setModal(True)
        self.setMinimumSize(800, 700)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Информация о теме
        info_group = QGroupBox('Информация о теме')
        info_layout = QVBoxLayout()
        info_layout.setSpacing(10)
        
        # Заголовок
        title_label = QLabel(f'<b>Заголовок:</b> {self.topic.title}')
        title_label.setFont(QFont('Segoe UI', 12, QFont.Bold))
        title_label.setWordWrap(True)
        info_layout.addWidget(title_label)
        
        # Детали
        category = db.get_category_by_id(self.topic.category_id)
        category_name = category.name if category else 'Неизвестно'
        
        author = db.get_user_by_id(self.topic.author_id)
        author_name = author.full_name if author else 'Неизвестно'
        
        details = f"""
        <b>Категория:</b> {category_name}<br>
        <b>Автор:</b> {author_name}<br>
        <b>Создана:</b> {self.topic.created_at.strftime('%d.%m.%Y %H:%M') if self.topic.created_at else 'Неизвестно'}<br>
        <b>Ответов:</b> {self.topic.posts_count}<br>
        <b>Просмотров:</b> {self.topic.views_count}<br>
        """
        if self.topic.updated_at:
            details += f"<b>Обновлена:</b> {self.topic.updated_at.strftime('%d.%m.%Y %H:%M')}<br>"
        
        details_label = QLabel(details)
        info_layout.addWidget(details_label)
        
        # Управление темой (для ADMIN)
        if self.user.role == 'ADMIN':
            admin_layout = QHBoxLayout()
            admin_layout.addWidget(QLabel('Управление:'))
            
            pin_button = QPushButton('📌 Закрепить' if self.topic.is_pinned == 'NO' else '📌 Открепить')
            pin_button.clicked.connect(self.toggle_pin)
            admin_layout.addWidget(pin_button)
            
            lock_button = QPushButton('🔒 Закрыть' if self.topic.is_locked == 'NO' else '🔓 Открыть')
            lock_button.clicked.connect(self.toggle_lock)
            admin_layout.addWidget(lock_button)
            
            admin_layout.addStretch()
            info_layout.addLayout(admin_layout)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        # Посты
        posts_group = QGroupBox('Сообщения')
        posts_layout = QVBoxLayout()
        
        # Список постов
        self.posts_area = QTextEdit()
        self.posts_area.setReadOnly(True)
        self.posts_area.setMinimumHeight(300)
        posts_layout.addWidget(self.posts_area)
        
        # Поле для нового поста
        if self.topic.is_locked == 'NO':
            new_post_label = QLabel('Новое сообщение:')
            self.new_post_input = QTextEdit()
            self.new_post_input.setPlaceholderText('Введите ваше сообщение...')
            self.new_post_input.setMinimumHeight(120)
            posts_layout.addWidget(new_post_label)
            posts_layout.addWidget(self.new_post_input)
            
            # Кнопка добавления поста
            add_post_button = QPushButton('💬 Отправить сообщение')
            add_post_button.clicked.connect(self.add_post)
            add_post_button.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    color: white;
                    padding: 10px 20px;
                    border-radius: 6px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #1976D2;
                }
            """)
            posts_layout.addWidget(add_post_button)
        else:
            locked_label = QLabel('🔒 Тема закрыта для новых сообщений')
            locked_label.setStyleSheet("color: #d32f2f; font-weight: bold; padding: 10px;")
            locked_label.setAlignment(Qt.AlignCenter)
            posts_layout.addWidget(locked_label)
        
        posts_group.setLayout(posts_layout)
        layout.addWidget(posts_group)
        
        # Кнопка закрытия
        close_button = QPushButton('Закрыть')
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)
        
        self.setLayout(layout)
    
    def load_posts(self):
        """Загружает посты темы."""
        posts = db.get_posts_by_topic(self.topic.id)
        
        if not posts:
            self.posts_area.setPlainText('Сообщений пока нет.')
            return
        
        text = ""
        for post_num, post in enumerate(posts, 1):
            author = db.get_user_by_id(post.author_id)
            author_name = author.full_name if author else 'Неизвестно'
            date_str = post.created_at.strftime('%d.%m.%Y %H:%M') if post.created_at else ''
            
            text += f"{'='*60}\n"
            text += f"Сообщение #{post_num} от {author_name}\n"
            text += f"Дата: {date_str}\n"
            text += f"{'='*60}\n"
            text += f"{post.content}\n\n"
        
        self.posts_area.setPlainText(text)
    
    def add_post(self):
        """Добавляет новый пост в тему."""
        if self.topic.is_locked == 'YES':
            QMessageBox.warning(self, 'Ошибка', 'Тема закрыта для новых сообщений')
            return
        
        content = self.new_post_input.toPlainText().strip()
        if not content:
            QMessageBox.warning(self, 'Ошибка', 'Введите текст сообщения')
            return
        
        try:
            db.add_post(self.topic.id, self.user.id, content)
            self.new_post_input.clear()
            self.load_posts()
            # Обновляем тему
            self.topic = db.get_topic_by_id(self.topic.id)
            QMessageBox.information(self, 'Успех', 'Сообщение добавлено')
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка при добавлении сообщения: {str(e)}')
    
    def toggle_pin(self):
        """Закрепляет/открепляет тему."""
        try:
            new_pin = 'YES' if self.topic.is_pinned == 'NO' else 'NO'
            db.update_topic(self.topic.id, is_pinned=new_pin)
            self.topic = db.get_topic_by_id(self.topic.id)
            QMessageBox.information(self, 'Успех', 'Тема обновлена')
            self.init_ui()
            self.load_posts()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка: {str(e)}')
    
    def toggle_lock(self):
        """Закрывает/открывает тему."""
        try:
            new_lock = 'YES' if self.topic.is_locked == 'NO' else 'NO'
            db.update_topic(self.topic.id, is_locked=new_lock)
            self.topic = db.get_topic_by_id(self.topic.id)
            QMessageBox.information(self, 'Успех', 'Тема обновлена')
            self.init_ui()
            self.load_posts()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка: {str(e)}')


class UserManageDialog(QDialog):
    """Диалог управления пользователями."""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.init_ui()
        self.load_users()
    
    def init_ui(self):
        self.setWindowTitle('Управление пользователями')
        self.setModal(True)
        self.setMinimumSize(700, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Таблица пользователей
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(4)
        self.users_table.setHorizontalHeaderLabels(['ID', 'Логин', 'ФИО', 'Роль'])
        self.users_table.horizontalHeader().setStretchLastSection(True)
        self.users_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.users_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.users_table.setAlternatingRowColors(True)
        layout.addWidget(self.users_table)
        
        # Кнопки
        button_layout = QHBoxLayout()
        
        add_button = QPushButton('➕ Добавить пользователя')
        add_button.clicked.connect(self.add_user)
        add_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        button_layout.addWidget(add_button)
        
        refresh_button = QPushButton('🔄 Обновить')
        refresh_button.clicked.connect(self.load_users)
        button_layout.addWidget(refresh_button)
        
        button_layout.addStretch()
        
        close_button = QPushButton('Закрыть')
        close_button.clicked.connect(self.accept)
        button_layout.addWidget(close_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def load_users(self):
        """Загружает список пользователей в таблицу."""
        users = db.get_all_users()
        self.users_table.setRowCount(len(users))
        
        for row, user in enumerate(users):
            self.users_table.setItem(row, 0, QTableWidgetItem(str(user.id)))
            self.users_table.setItem(row, 1, QTableWidgetItem(user.username))
            self.users_table.setItem(row, 2, QTableWidgetItem(user.full_name))
            self.users_table.setItem(row, 3, QTableWidgetItem(user.role))
        
        self.users_table.resizeColumnsToContents()
    
    def add_user(self):
        """Открывает диалог добавления нового пользователя."""
        dialog = AddUserDialog(self)
        if dialog.exec_():
            self.load_users()


class AddUserDialog(QDialog):
    """Диалог добавления нового пользователя."""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle('Добавить пользователя')
        self.setModal(True)
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        
        # Логин
        login_label = QLabel('Логин:')
        login_label.setFont(QFont('Segoe UI', 11, QFont.Medium))
        login_label.setStyleSheet("color: #495057; font-weight: 600;")
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText('Введите логин')
        self.login_input.setMinimumHeight(45)
        layout.addWidget(login_label)
        layout.addWidget(self.login_input)
        
        # Пароль
        password_label = QLabel('Пароль:')
        password_label.setFont(QFont('Segoe UI', 11, QFont.Medium))
        password_label.setStyleSheet("color: #495057; font-weight: 600;")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Введите пароль')
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(45)
        layout.addWidget(password_label)
        layout.addWidget(self.password_input)
        
        # ФИО
        name_label = QLabel('ФИО:')
        name_label.setFont(QFont('Segoe UI', 11, QFont.Medium))
        name_label.setStyleSheet("color: #495057; font-weight: 600;")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText('Введите ФИО')
        self.name_input.setMinimumHeight(45)
        layout.addWidget(name_label)
        layout.addWidget(self.name_input)
        
        # Роль
        role_label = QLabel('Роль:')
        role_label.setFont(QFont('Segoe UI', 11, QFont.Medium))
        role_label.setStyleSheet("color: #495057; font-weight: 600;")
        self.role_combo = QComboBox()
        self.role_combo.addItems(['USER', 'ADMIN'])
        self.role_combo.setMinimumHeight(45)
        layout.addWidget(role_label)
        layout.addWidget(self.role_combo)
        
        # Кнопки
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        save_button = QPushButton('Сохранить')
        save_button.clicked.connect(self.save_user)
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 12px 24px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        button_layout.addWidget(save_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
        
        # Фокус на поле логина
        self.login_input.setFocus()
    
    def save_user(self):
        """Сохраняет нового пользователя."""
        username = self.login_input.text().strip()
        password = self.password_input.text()
        full_name = self.name_input.text().strip()
        role = self.role_combo.currentText()
        
        # Валидация
        if not username:
            QMessageBox.warning(self, 'Ошибка', 'Введите логин')
            return
        
        if not password:
            QMessageBox.warning(self, 'Ошибка', 'Введите пароль')
            return
        
        if not full_name:
            QMessageBox.warning(self, 'Ошибка', 'Введите ФИО')
            return
        
        try:
            # Проверяем, существует ли пользователь с таким логином
            existing_users = db.get_all_users()
            for user in existing_users:
                if user.username.lower() == username.lower():
                    QMessageBox.warning(self, 'Ошибка', 'Пользователь с таким логином уже существует')
                    return
            
            # Создаем пользователя
            db.create_user(username, password, full_name, role)
            QMessageBox.information(self, 'Успех', f'Пользователь {username} успешно создан')
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, 'Ошибка', f'Ошибка при создании пользователя: {str(e)}')

