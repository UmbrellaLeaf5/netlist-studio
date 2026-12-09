"""Главное окно оболочки и точка входа Qt-приложения.

Окно делегирует открытие редактора и запуск чекера ProcessRunner.
Автор модуля по спецификации: К. Транович.
"""

from __future__ import annotations

import sys

from PySide6.QtCore import QByteArray, QSize, QTimer, Qt
from PySide6.QtGui import QCloseEvent, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
    QToolButton,
)

from src.ui_theme import ASSETS, DARK_STYLE
from .process_runner import ProcessRunner
from .settings import Settings

_APP_ICON = ASSETS / "logo.svg"


class MainWindow(QMainWindow):
    """Главное окно: редактор, чекер и выход.

    _settings и _runner — переданные общие сервисы. _exit_requested
    означает, что пользователь подтвердил остановку чекера для выхода.
    Этот флаг позволяет дождаться завершения без блокировки потока GUI.
    """

    def __init__(self, settings: Settings, runner: ProcessRunner) -> None:
        """Создать кнопки и восстановить геометрию из settings.

        runner уже создан вызывающим кодом; новое управление процессами
        здесь не создаётся. Все ошибки запуска показываются через его
        failedToStart. Конструктор не запускает редактор или чекер.
        """
        super().__init__()
        self._settings = settings
        self._runner = runner
        runner.set_window_owner(self)
        self._exit_requested = False
        self.setWindowTitle("Нетлист")
        self.setWindowIcon(QIcon(str(_APP_ICON)))
        self.resize(940, 620)
        self._build_ui()
        self._restore_geometry()
        runner.failedToStart.connect(self._show_launch_error)
        runner.checkerFinished.connect(self._finish_shutdown)

    def closeEvent(self, event: QCloseEvent) -> None:
        """Сохранить окно и не оставить управляемый чекер без владельца.

        При активной проверке сначала спрашиваем разрешение на остановку.
        Закрытие откладывается до сигнала завершения, поэтому QProcess
        не уничтожается во время работы. Редакторы сами проверяют правки.
        """
        if self._runner.is_checker_running():
            event.ignore()
            self._request_shutdown()
            return
        if not self._runner.close_editors():
            self._exit_requested = False
            self.setEnabled(True)
            event.ignore()
            return
        # Закрытие дочернего диалога сохраняет и ещё не запущенную форму.
        for dialog in self.findChildren(QDialog):
            dialog.close()
        try:
            self._settings.set("window/geometry", self.saveGeometry())
            self._settings.sync()
        except OSError as error:
            QMessageBox.warning(self, "Настройки не сохранены", str(error))
        super().closeEvent(event)

    def _build_ui(self) -> None:
        """Собирает стартовый экран из логотипа и трёх карточек действий."""
        central = QWidget(self)
        central.setObjectName("launcher")
        self.setStyleSheet(DARK_STYLE + """
            QWidget#launcher {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 #302666, stop:0.36 #171b2e, stop:0.8 #171b2e,
                    stop:1 #29235b);
            }
            QLabel#launcherTitle { font-size: 40px; font-weight: 700; }
            QLabel#launcherSubtitle { color: #b7bfdf; font-size: 19px; }
            QToolButton {
                background: #232942; color: #f0f1ff; border: 2px solid #444d70;
                border-radius: 17px; font-size: 18px; font-weight: 600;
            }
            QToolButton:hover { background: #5146ba; border-color: #9c8cff; }
            QLabel#cardTitle { color: #f0f1ff; font-size: 18px; font-weight: 600; }
            QLabel#cardDescription { color: #b7bfdf; font-size: 13px; }
        """)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(36, 24, 36, 24)
        layout.setSpacing(12)
        layout.addStretch()
        logo = QLabel(central)
        logo.setPixmap(self.windowIcon().pixmap(104, 104))
        layout.addWidget(logo, alignment=Qt.AlignHCenter)
        heading = QLabel("Проект «Нетлист»", central)
        heading.setObjectName("launcherTitle")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(heading)
        subtitle = QLabel("Редактор схем и проверка нетлистов", central)
        subtitle.setObjectName("launcherSubtitle")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        layout.addSpacing(26)
        cards = QHBoxLayout()
        cards.setSpacing(15)
        actions = (
            ("Редактор", "Создание и редактирование схем",
             "editor", lambda: self._runner.run_editor()),
            ("Чекер", "Проверка и анализ нетлистов",
             "checker", self._open_checker),
            ("Выход", "Завершение работы", "exit", self.close),
        )
        for title, description, name, action in actions:
            card = self._action_card(central, title, description, name)
            card.clicked.connect(action)
            cards.addWidget(card, 1)
        layout.addLayout(cards)
        layout.addStretch()
        self.setCentralWidget(central)

    def _action_card(
        self, parent: QWidget, title: str, description: str, name: str
    ) -> QToolButton:
        """Размещает иконку и две строки внутри одной кликабельной карточки."""
        card = QToolButton(parent)
        card.setObjectName(name + "_button")
        card.setAccessibleName(title)
        card.setAccessibleDescription(description)
        card.setMinimumSize(158, 168)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 14, 12, 12)
        layout.setSpacing(6)
        icon = QLabel(card)
        icon.setPixmap(QIcon(str(ASSETS / f"{name}.png")).pixmap(QSize(56, 56)))
        heading = QLabel(title, card)
        heading.setObjectName("cardTitle")
        caption = QLabel(description, card)
        caption.setObjectName("cardDescription")
        caption.setWordWrap(True)
        for label in (icon, heading, caption):
            # Вся карточка реагирует на мышь, включая подпись и иконку.
            label.setAttribute(Qt.WA_TransparentForMouseEvents)
            label.setAlignment(Qt.AlignCenter)
            layout.addWidget(label)
        return card

    def _restore_geometry(self) -> None:
        """Пропустить повреждённую геометрию вместо отказа при старте."""
        geometry = self._settings.get("window/geometry")
        if isinstance(geometry, (QByteArray, bytes, bytearray)):
            self.restoreGeometry(QByteArray(geometry))

    def _open_checker(self) -> None:
        """Передать главное окно как владельца немодального диалога."""
        self._runner.open_checker_dialog(self)

    def _request_shutdown(self) -> None:
        """Запросить остановку только один раз, даже при повторном закрытии."""
        if self._exit_requested:
            return
        answer = QMessageBox.question(
            self,
            "Завершить проверку?",
            "Чекер ещё работает. Остановить проверку и выйти из приложения?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self._exit_requested = True
        self.setEnabled(False)
        self._runner.kill_checker()
        # Процесс мог закончиться, пока был открыт вопрос. В этом случае
        # нового finished уже не будет, а окно всё равно нужно закрыть.
        if not self._runner.is_checker_running():
            QTimer.singleShot(0, self.close)

    def _finish_shutdown(self, _code: int) -> None:
        """Продолжить ранее подтверждённый выход после завершения чекера."""
        if self._exit_requested:
            QTimer.singleShot(0, self.close)

    def _show_launch_error(self, message: str) -> None:
        """Показать ошибку или завершить уже подтверждённый выход."""
        if self._exit_requested:
            # FailedToStart не сопровождается checkerFinished.
            QTimer.singleShot(0, self.close)
            return
        QMessageBox.critical(self, "Ошибка запуска", message)


def main(argv: list[str] | None = None) -> int:
    """Создать приложение и вернуть код его цикла событий.

    argv — список аргументов Qt, включая имя программы; None берёт sys.argv.
    Функция предназначена для отдельного запуска оболочки. В тестах с уже
    созданным QApplication нужно создавать MainWindow, а не второй цикл.
    """
    if QApplication.instance() is not None:
        raise RuntimeError("QApplication уже существует; создайте MainWindow.")
    if sys.platform == "win32":
        from ctypes import windll

        # Windows группирует окно под значком приложения вместо Python.
        windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "NetlistStudio.Shell"
        )
    arguments = list(sys.argv if argv is None else argv)
    app = QApplication(arguments or ["netlist-shell"])
    app.setOrganizationName("Netlist")
    app.setApplicationName("Shell")
    settings = Settings()
    runner = ProcessRunner(settings)
    window = MainWindow(settings, runner)
    app.setWindowIcon(window.windowIcon())
    window.show()
    # Ссылки на window и runner живут до возвращения exec(): сборщик мусора
    # не должен уничтожить владельца QProcess во время обработки событий.
    return app.exec()
