"""
Кастомный hook для PyQt5.QtWidgets, переопределяющий стандартный hook.
Использует наш объединенный hook вместо стандартного, чтобы избежать проблем с путями.
"""

from PyInstaller.utils.hooks import collect_submodules, collect_data_files
import os

# Собираем модули
hiddenimports = collect_submodules('PyQt5.QtWidgets')

# Собираем данные
datas = collect_data_files('PyQt5.QtWidgets')

# Собираем плагины платформы вручную (без использования add_qt5_dependencies)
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


