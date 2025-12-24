"""
Главный файл запуска приложения форума.
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QDialog
from PyQt5.QtGui import QIcon
import db
import windows


def main():
    # Инициализация базы данных
    print("Инициализация базы данных форума...")
    try:
        db.init_db()
        print("База данных инициализирована успешно.")
    except Exception as e:
        print(f"Ошибка при инициализации БД: {e}")
        sys.exit(1)
    
    # Создание приложения
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Современный стиль интерфейса
    
    # Установка иконки приложения
    icon_paths = ['icon.ico', 'icon.png', 'icon.jpg']
    for icon_path in icon_paths:
        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))
            break
    
    # Окно авторизации (модальный диалог)
    login_window = windows.LoginWindow()
    
    # Показываем окно авторизации и ждем результата
    if login_window.exec_() == QDialog.Accepted and login_window.current_user:
        # Главное окно - автоматически открывается после успешной авторизации
        main_window = windows.MainWindow(login_window.current_user)
        main_window.show()
        sys.exit(app.exec_())
    else:
        # Выход, если авторизация не прошла
        sys.exit(0)


if __name__ == '__main__':
    main()

