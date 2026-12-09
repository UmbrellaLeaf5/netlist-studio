"""Список блоков и примитивов редактора.

Автор: А. Пронин. Контракт: docs/interfaces.md, раздел 3.4.

Виджет не меняет черновик: он только сообщает о запросах сигналами.
``Canvas`` превращает их в команды ``UndoStack``. Текущий открытый блок
всегда подсвечен, но ``select`` не испускает ``blockActivated``.
"""

from __future__ import annotations

import json

from PySide6.QtCore import QMimeData, Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

ELEMENT_MIME = "application/x-netlist-element"


class _DragList(QListWidget):
    """Список, элементы которого можно перетащить на холст."""

    def __init__(self, kind: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.kind = kind
        self.setDragEnabled(True)
        self.setDragDropMode(QAbstractItemView.DragOnly)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setAlternatingRowColors(False)

    def mimeData(self, items) -> QMimeData:  # type: ignore[override]
        data = QMimeData()
        if items:
            item = items[0]
            kind = item.data(Qt.UserRole) or self.kind
            type_name = item.data(Qt.UserRole + 1) or item.text()
            payload = {"kind": str(kind), "type": str(type_name)}
            data.setData(
                ELEMENT_MIME,
                json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            )
        return data

    def supportedDropActions(self) -> Qt.DropAction:
        """Разрешает перенос на холст и перестановку внутри списка."""
        return Qt.CopyAction | Qt.MoveAction


class _BlockDragList(_DragList):
    """Запрашивает новый порядок, сохраняя перенос блока на холст."""

    reorderRequested = Signal(str, int)

    def __init__(self, parent: QWidget) -> None:
        super().__init__("sub", parent)
        self.setDragDropMode(QAbstractItemView.DragDrop)
        self.setDefaultDropAction(Qt.CopyAction)
        self.setDropIndicatorShown(False)

    def dragEnterEvent(self, event) -> None:
        """Принимает перестановку только из этого списка."""
        event.setAccepted(event.source() is self)

    def dragMoveEvent(self, event) -> None:
        """Показывает, что строку можно оставить в списке."""
        event.setAccepted(event.source() is self)

    def dropEvent(self, event) -> None:
        """Передаёт новый индекс без самостоятельного изменения списка."""
        if event.source() is not self or self.currentItem() is None:
            event.ignore()
            return
        point = event.position().toPoint()
        item = self.itemAt(point)
        source = self.currentRow()
        target = self.count() - 1
        if item is not None:
            target = self.row(item)
            if point.y() > self.visualItemRect(item).center().y():
                target += 1
            if source < target:
                target -= 1
        if target != source:
            self.reorderRequested.emit(self.currentItem().text(), target)
        event.setDropAction(Qt.CopyAction)
        event.accept()


class BlockList(QWidget):
    """Левая панель: определения блоков и примитивы файла."""

    blockActivated = Signal(str)
    createRequested = Signal()
    createPrimitiveRequested = Signal()
    externalPinRequested = Signal(str)
    instancePinRequested = Signal()
    deleteRequested = Signal(str)
    copyRequested = Signal(str)
    moveRequested = Signal(str, int)
    propertiesRequested = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumWidth(260)
        self.setMaximumWidth(420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        title = QLabel("Список блоков")
        title.setStyleSheet("font-weight: 600; font-size: 13px;")
        layout.addWidget(title)

        blocks_label = QLabel("Блоки")
        blocks_label.setStyleSheet("font-weight: 500;")
        layout.addWidget(blocks_label)

        self.blocks = _BlockDragList(self)
        self.blocks.setMinimumHeight(160)
        layout.addWidget(self.blocks, 1)

        self.add_button = QPushButton("Добавить новый блок")
        layout.addWidget(self.add_button)

        primitives_label = QLabel("Примитивы")
        primitives_label.setStyleSheet("font-weight: 500;")
        layout.addWidget(primitives_label)

        self.primitives = _DragList("prim", self)
        self.primitives.setMinimumHeight(120)
        layout.addWidget(self.primitives, 1)
        self.add_primitive_button = QPushButton("Добавить новый примитив", self)
        self.add_primitive_button.clicked.connect(self.createPrimitiveRequested)
        layout.addWidget(self.add_primitive_button)

        elements_label = QLabel("Элементы")
        elements_label.setStyleSheet("font-weight: 500;")
        layout.addWidget(elements_label)

        self.instance_pin_button = QPushButton("Пин элемента", self)
        self.instance_pin_button.clicked.connect(self.instancePinRequested.emit)
        layout.addWidget(self.instance_pin_button)

        for side, text in (("left", "Входной внешний пин"),
                           ("right", "Выходной внешний пин")):
            button = QPushButton(text, self)
            button.clicked.connect(
                lambda _checked=False, side=side:
                self.externalPinRequested.emit(side)
            )
            layout.addWidget(button)

        hint = QLabel(
            "Перетащите блок или примитив. Чтобы добавить пин, нажмите кнопку."
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #667085; font-size: 11px;")
        layout.addWidget(hint)

        self.blocks.itemClicked.connect(self._on_block_clicked)
        self.blocks.setContextMenuPolicy(Qt.CustomContextMenu)
        self.blocks.customContextMenuRequested.connect(
            self._block_menu
        )
        self.add_button.clicked.connect(self.createRequested.emit)
        self.blocks.reorderRequested.connect(self.moveRequested)

    # ---- данные ------------------------------------------------------
    def set_blocks(self, names: list[str]) -> None:
        current = self.current()
        self.blocks.blockSignals(True)
        self.blocks.clear()
        for name in names:
            self.blocks.addItem(QListWidgetItem(name))
        if current in names:
            self.blocks.setCurrentRow(names.index(current))
        self.blocks.blockSignals(False)

    def set_primitives(self, names: list[str]) -> None:
        self.primitives.blockSignals(True)
        self.primitives.clear()
        for name in names:
            self.primitives.addItem(QListWidgetItem(name))
        self.primitives.blockSignals(False)

    def select(self, name: str) -> None:
        for row in range(self.blocks.count()):
            if self.blocks.item(row).text() == name:
                self.blocks.blockSignals(True)
                self.blocks.setCurrentRow(row)
                self.blocks.blockSignals(False)
                return

    def current(self) -> str | None:
        item = self.blocks.currentItem()
        return item.text() if item is not None else None

    # ---- обработчики -------------------------------------------------
    def _on_block_clicked(self, item: QListWidgetItem) -> None:
        self.blockActivated.emit(item.text())

    def _block_menu(self, position) -> None:
        item = self.blocks.itemAt(position)
        if item is None:
            self.createRequested.emit()
            return
        self.blocks.setCurrentItem(item)
        name = item.text()
        menu = QMenu(self)
        create = menu.addAction("Новый блок…")
        delete = menu.addAction("Удалить")
        copy = menu.addAction("Копировать…")
        menu.addSeparator()
        up = menu.addAction("Вверх")
        down = menu.addAction("Вниз")
        properties = menu.addAction("Свойства…")
        action = menu.exec(self.blocks.mapToGlobal(position))
        if action is create:
            self.createRequested.emit()
        elif action is delete:
            self.deleteRequested.emit(name)
        elif action is copy:
            self.copyRequested.emit(name)
        elif action is up:
            row = self.blocks.currentRow()
            if row > 0:
                self.moveRequested.emit(name, row - 1)
        elif action is down:
            row = self.blocks.currentRow()
            if row < self.blocks.count() - 1:
                self.moveRequested.emit(name, row + 1)
        elif action is properties:
            self.propertiesRequested.emit(name)


__all__ = ["BlockList", "ELEMENT_MIME"]
