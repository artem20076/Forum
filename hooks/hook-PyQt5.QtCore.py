"""
Custom hook for PyQt5.QtCore to override default hook.
Avoids using add_qt5_dependencies which fails with non-ASCII paths.
"""

from PyInstaller.utils.hooks import collect_submodules, collect_data_files
import os

# Collect modules
hiddenimports = collect_submodules('PyQt5.QtCore')

# Collect data files
datas = collect_data_files('PyQt5.QtCore')

# Collect platform plugins manually (without using add_qt5_dependencies)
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


