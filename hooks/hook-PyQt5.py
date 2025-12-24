"""
Кастомный hook для PyQt5 с правильным сбором плагинов Qt.
Объединенный hook для всех модулей PyQt5.
Переопределяет стандартные hooks, чтобы избежать проблем с путями.
"""

# Экспортируем для использования в других hooks

from PyInstaller.utils.hooks import collect_submodules, collect_data_files
import os

# Собираем все модули PyQt5
hiddenimports = []
hiddenimports.extend(collect_submodules('PyQt5.QtCore'))
hiddenimports.extend(collect_submodules('PyQt5.QtGui'))
hiddenimports.extend(collect_submodules('PyQt5.QtWidgets'))

# Собираем данные
datas = []
datas.extend(collect_data_files('PyQt5.QtCore'))
datas.extend(collect_data_files('PyQt5.QtGui'))
datas.extend(collect_data_files('PyQt5.QtWidgets'))

# Собираем плагины платформы вручную (важно для работы приложения)
binaries = []
try:
    import PyQt5
    pyqt5_path = os.path.dirname(PyQt5.__file__)
    plugins_path = os.path.join(pyqt5_path, 'Qt5', 'plugins', 'platforms')
    if os.path.exists(plugins_path):
        for file in os.listdir(plugins_path):
            if file.endswith('.dll'):
                src = os.path.join(plugins_path, file)
                binaries.append((src, 'PyQt5/Qt5/plugins/platforms'))
except Exception:
    pass


