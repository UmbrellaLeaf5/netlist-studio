"""Тесты Canvas, EditorDraft и команд (src/editor/canvas.py, автор А. Пронин).

Контракт: docs/interfaces.md, п. 3.4. Тесты проверяют загрузку черновика,
локальные диагностики, принятие модели и восстановление геометрии.
SyntaxCheck заменён заглушкой из tests/core/fakes.py. Команды вызываются
на настоящем Canvas для проверки применения, отмены и восстановления
из сериализованных данных.

Запуск из корня репозитория:
    python -m pytest tests/editor/test_canvas.py -v
"""

import json

import pytest
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QWheelEvent
from PySide6.QtWidgets import QApplication, QToolButton

from src.core.model import Diagnostic, Netlist, PinRef, Severity, SourceLoc
from src.core.parser import NetlistParser
from src.editor.block_list import BlockList
from src.editor.canvas import (
    AddInstanceCommand,
    AddNetCommand,
    Canvas,
    EditorDraft,
    ExternalPinItem,
    InstanceItem,
    InstancePinItem,
    MoveInstanceCommand,
    NetItem,
    RemoveNetCommand,
    Tool,
    WIRE_CLEARANCE,
)
from src.editor.undo_stack import UndoStack
from tests.core.fakes import make_syntax_module, replaced_modules

SCHEME = """\
primitive resistor p1 p2
block aux
end
block main
  net n1
  pin input n1
  inst r1 prim resistor
  r1.p1 n1
end
"""


def raw(text):
    with replaced_modules(
        {"src.checker.syntax_check": make_syntax_module()}
    ):
        result = NetlistParser().parse(text, filename="example.net")
    assert result.ok, result.diagnostics
    return result.raw


@pytest.fixture
def canvas(qtbot):
    model = Netlist()
    blocks = BlockList()
    qtbot.addWidget(blocks)
    widget = Canvas(model, None, blocks, None, lambda draft: [])
    qtbot.addWidget(widget)
    return widget, model, blocks


def test_wire_tool_connects_two_pins_and_supports_undo_and_redo(canvas, qtbot):
    """Щелчки по двум пинам создают цепь, которую можно отменить и повторить."""
    widget, _, _ = canvas
    widget.set_undo_stack(UndoStack(widget))
    widget.load_draft(
        raw("block main\npin input -\npin output -\nend\n"),
        {
            "version": 1,
            "blocks": {
                "main": {
                    "frame": [0, 0, 300, 240],
                    "pins": {
                        "input": {"side": "left", "offset": 80},
                        "output": {"side": "right", "offset": 160},
                    },
                }
            },
        },
    )
    widget.resize(800, 600)
    widget.show()
    widget.centerOn(QPointF(150, 120))
    widget.set_tool(Tool.WIRE)
    items = {
        item.pin_name: item
        for item in widget.scene().items()
        if isinstance(item, ExternalPinItem)
    }
    block = widget.draft.block("main")

    for name in ("input", "output"):
        position = widget.mapFromScene(items[name].sceneBoundingRect().center())
        assert widget.viewport().rect().contains(position)
        qtbot.mouseClick(widget.viewport(), Qt.LeftButton, pos=position)

    [net] = block.nets()
    assert [pin.net for pin in block.pins()] == [net.name, net.name]
    route = widget.schematic()["blocks"]["main"]["nets"][net.name]
    assert route["segments"]
    assert all(x1 == x2 or y1 == y2 for x1, y1, x2, y2 in route["segments"])
    widget.undo()
    assert block.nets() == []
    assert [pin.net for pin in block.pins()] == [None, None]
    widget.redo()
    assert [pin.net for pin in block.pins()] == [net.name, net.name]
    assert widget.schematic()["blocks"]["main"]["nets"][net.name] == route


@pytest.mark.filterwarnings(
    "ignore:.*QDragEnterEvent.*is marked as deprecated:DeprecationWarning"
)
def test_drop_primitive_from_block_list_creates_instance_on_canvas(canvas):
    """Перетаскивание примитива из списка создаёт экземпляр нужного типа."""
    widget, _, blocks = canvas
    widget.set_undo_stack(UndoStack(widget))
    widget.load_draft(raw(SCHEME), None)
    widget.resize(800, 600)
    widget.show()
    widget.centerOn(QPointF(300, 200))
    position = widget.mapFromScene(QPointF(260, 180))
    assert widget.viewport().rect().contains(position)
    item = blocks.primitives.item(0)
    mime = blocks.primitives.mimeData([item])
    # Перегрузка с QPoint доступна и в минимальной версии Qt из проекта.
    enter = QDragEnterEvent(
        position, Qt.CopyAction, mime, Qt.LeftButton, Qt.NoModifier
    )
    drop = QDropEvent(
        QPointF(position), Qt.CopyAction, mime, Qt.LeftButton, Qt.NoModifier
    )

    QApplication.sendEvent(widget.viewport(), enter)
    assert enter.isAccepted()
    QApplication.sendEvent(widget.viewport(), drop)

    assert drop.isAccepted()
    [instance] = [
        inst
        for inst in widget.draft.block("main").instances()
        if inst.name != "r1"
    ]
    assert (instance.kind, instance.type_name) == ("prim", "resistor")
    placed = widget.schematic()["blocks"]["main"]["instances"][instance.name]
    assert placed["pos"] == [260, 180]


def test_drag_external_pin_moves_wire_and_survives_adding_pin(canvas, qtbot):
    """Провод следует за пином, а новая позиция переживает перестройку."""
    widget, _, _ = canvas
    widget.set_undo_stack(UndoStack(widget))
    widget.load_draft(raw(SCHEME), None)
    widget.resize(820, 600)
    widget.show()
    widget.centerOn(QPointF(400, 280))
    widget.set_tool(Tool.SELECT)
    pin = next(i for i in widget.scene().items()
               if isinstance(i, ExternalPinItem))
    wire = next(i for i in widget.scene().items() if isinstance(i, NetItem))
    anchor = pin.anchor_scene()
    start = widget.mapFromScene(pin.sceneBoundingRect().center())
    destination = start + QPoint(100, 120)
    viewport = widget.viewport()
    assert viewport.rect().contains(start)
    assert viewport.rect().contains(destination)

    qtbot.mousePress(viewport, Qt.LeftButton, pos=start)
    qtbot.mouseMove(viewport, pos=destination)

    moved = anchor + QPointF(100, 120)
    assert pin.anchor_scene() == moved
    assert any([moved.x(), moved.y()] in (s[:2], s[2:])
               for s in wire.segments)
    assert [
        moved.x(), moved.y(), moved.x() + WIRE_CLEARANCE, moved.y()
    ] in wire.segments
    assert widget.pin_snapshot("main", "input")["offset"] == anchor.y()
    qtbot.mouseRelease(viewport, Qt.LeftButton, pos=destination)

    block = widget.schematic()["blocks"]["main"]
    assert block["pins"]["input"]["pos"] == list(moved.toTuple())
    widget.undo()
    assert widget.pin_snapshot("main", "input")["offset"] == anchor.y()
    assert "pos" not in widget.pin_snapshot("main", "input")
    widget.redo()
    widget.place_element("pin", "", QPointF(80, 320))
    assert widget.schematic()["blocks"]["main"]["pins"]["input"] == (
        block["pins"]["input"]
    )
    assert widget.schematic()["blocks"]["main"]["nets"] == block["nets"]


def test_zoom_and_fit_show_far_apart_elements(canvas):
    """Колесо меняет масштаб, а кнопка вмещает разнесённые элементы."""
    widget, _, _ = canvas
    widget.set_undo_stack(UndoStack(widget))
    widget.resize(820, 600)
    widget.show()
    controls = widget._zoom_controls
    buttons = controls.findChildren(QToolButton)
    assert controls.parentWidget() is widget.viewport()
    assert widget.viewport().rect().contains(controls.geometry())
    assert all(not button.text() and not button.icon().isNull()
               for button in buttons)
    for first, second in zip(buttons, buttons[1:]):
        assert first.geometry().right() < second.geometry().left()
    center = widget.viewport().rect().center()
    wheel = QWheelEvent(
        QPointF(center), QPointF(widget.viewport().mapToGlobal(center)),
        QPoint(), QPoint(0, 120), Qt.NoButton, Qt.NoModifier,
        Qt.ScrollPhase.NoScrollPhase, False,
    )
    QApplication.sendEvent(widget.viewport(), wheel)
    assert widget.transform().m11() > 1
    widget.place_element("pin_in", "", QPointF(-3800, -400))
    widget.place_element("pin_out", "", QPointF(4600, 1800))
    fit = next(b for b in widget.findChildren(QToolButton)
               if b.toolTip() == "Уместить всю схему")
    fit.click()
    pins = [i for i in widget.scene().items() if isinstance(i, ExternalPinItem)]
    assert len(pins) == 2
    for pin in pins:
        assert widget.viewport().rect().contains(
            widget.mapFromScene(pin.sceneBoundingRect()).boundingRect()
        )


def test_external_pin_can_be_placed_freely_by_click(canvas, qtbot):
    """Вход и выход сохраняют выбранную сторону независимо от координат."""
    widget, _, _ = canvas
    widget.set_undo_stack(UndoStack(widget))
    widget.resize(820, 600)
    widget.show()
    widget.centerOn(QPointF(320, 220))
    widget.set_snap_enabled(False)
    for side, point in (("left", QPointF(420, 160)),
                        ("right", QPointF(150, 260))):
        widget.start_external_pin_placement(side)
        qtbot.mouseClick(widget.viewport(), Qt.LeftButton,
                         pos=widget.mapFromScene(point))
    schematic = widget.schematic()
    widget.load_draft(raw("block main\npin a1 -\npin a2 -\nend\n"), schematic)
    pins = widget.schematic()["blocks"]["main"]["pins"]
    assert (pins["a1"]["side"], pins["a1"]["pos"]) == ("left", [420, 160])
    assert (pins["a2"]["side"], pins["a2"]["pos"]) == ("right", [150, 260])
    tooltips = {item.toolTip() for item in widget.scene().items()
                if isinstance(item, ExternalPinItem)}
    assert tooltips == {"Вход · a1", "Выход · a2"}


@pytest.mark.parametrize(("kind", "name"), [("prim", "resistor"), ("sub", "aux")])
def test_instance_pin_button_adds_pin_to_clicked_component(canvas, qtbot, kind, name):
    """Кнопка ждёт щелчок по корпусу и добавляет пин на ближайший край."""
    widget, _, panel = canvas
    widget.set_undo_stack(UndoStack(widget))
    widget.load_draft(raw(SCHEME), None)
    widget.place_element(kind, name, QPointF(440, 240))
    widget.resize(820, 600)
    widget.show()
    widget.centerOn(QPointF(480, 280))
    panel.instancePinRequested.connect(widget.start_instance_pin_placement)
    panel.instance_pin_button.click()
    block = widget.draft.block("main")
    instance = block.instances()[-1]
    count = len(instance.pins())

    for point in (QPointF(450, 390), QPointF(500, 247)):
        qtbot.mouseClick(widget.viewport(), Qt.LeftButton,
                         pos=widget.mapFromScene(point))

    assert len(instance.pins()) == count + 1
    pin = instance.pins()[-1]
    assert widget.instance_pin_snapshot("main", instance.name, pin.name)["side"] == "top"


def test_pan_mode_drags_view_without_editing_canvas(canvas, qtbot):
    """Режим перемещения двигает вид даже при захвате элемента."""
    widget, _, _ = canvas
    widget.set_undo_stack(UndoStack(widget))
    widget.load_draft(raw(SCHEME), None)
    widget.resize(820, 600)
    widget.show()
    widget.set_tool(Tool.PAN)
    widget.centerOn(QPointF(400, 280))
    viewport = widget.viewport()
    instance = next(i for i in widget.scene().items() if isinstance(i, InstanceItem))
    start = widget.mapFromScene(instance.sceneBoundingRect().center())
    shift = QPoint(100, 60)
    original = widget.mapToScene(start)
    schematic = widget.schematic()

    qtbot.mousePress(viewport, Qt.LeftButton, pos=start)
    qtbot.mouseMove(viewport, pos=start + shift)
    qtbot.mouseRelease(viewport, Qt.LeftButton, pos=start + shift)

    assert (widget.mapToScene(start + shift) - original).manhattanLength() <= 2
    assert widget.mapToScene(start) != original
    assert widget.schematic() == schematic

    widget.set_tool(Tool.SELECT)
    start = widget.mapFromScene(QPointF(450, 320))
    original = widget.mapToScene(start)
    qtbot.mousePress(viewport, Qt.LeftButton, pos=start)
    qtbot.mouseMove(viewport, pos=start + QPoint(40, 30))
    qtbot.mouseRelease(viewport, Qt.LeftButton, pos=start + QPoint(40, 30))
    assert widget.mapToScene(start) == original


@pytest.mark.parametrize(("side", "direction"), [("left", 1), ("right", -1)])
def test_wire_clears_external_pins_on_same_edge(canvas, qtbot, side, direction):
    """Провод между стрелками на одной стороне уходит внутрь блока."""
    widget, _, _ = canvas
    widget.set_undo_stack(UndoStack(widget))
    widget.load_draft(raw("block main\npin a1 -\npin a3 -\nend\n"), {
        "blocks": {"main": {
            "frame": [0, 0, 360, 300],
            "pins": {"a1": {"side": side, "offset": 80},
                     "a3": {"side": side, "offset": 150}},
        }},
    })
    widget.resize(600, 450)
    widget.show()
    widget.set_tool(Tool.WIRE)
    pins = sorted(
        (i for i in widget.scene().items() if isinstance(i, ExternalPinItem)),
        key=lambda item: item.pin_name,
    )
    for pin in pins:
        pos = widget.mapFromScene(pin.sceneBoundingRect().center())
        qtbot.mouseClick(widget.viewport(), Qt.LeftButton, pos=pos)

    route = widget.schematic()["blocks"]["main"]["nets"]["n1"]["segments"]
    edge = 80 if side == "left" else 280
    inset = edge + direction * WIRE_CLEARANCE
    assert [edge, 80, inset, 80] in route
    assert [edge, 150, inset, 150] in route
    assert [inset, 80, inset, 150] in route
    assert not any(x1 == x2 == edge for x1, _, x2, _ in route)


def test_instance_pin_label_follows_pointer_before_release(canvas, qtbot):
    """Подпись и кружок используют одну позицию до записи геометрии."""
    widget, _, _ = canvas
    widget.set_undo_stack(UndoStack(widget))
    widget.load_draft(raw(SCHEME), None)
    widget.resize(820, 600)
    widget.show()
    widget.centerOn(QPointF(400, 280))
    pin = next(i for i in widget.scene().items()
               if isinstance(i, InstancePinItem) and i.pin_name == "p1")
    component = pin.parentItem()
    saved = widget.instance_pin_snapshot("main", "r1", "p1")
    start = widget.mapFromScene(pin.scenePos())
    target = QPointF(90, 0)
    end = widget.mapFromScene(component.mapToScene(target))

    qtbot.mousePress(widget.viewport(), Qt.LeftButton, pos=start)
    qtbot.mouseMove(widget.viewport(), pos=end)

    assert component.pin_local("p1") == pin.pos() == target
    assert widget.instance_pin_snapshot("main", "r1", "p1") == saved
    qtbot.mouseRelease(widget.viewport(), Qt.LeftButton, pos=end)
    assert widget.instance_pin_snapshot("main", "r1", "p1")["side"] == "top"


def test_wire_clears_component_and_follows_drag(canvas, qtbot):
    """Ветка выходит из вывода наружу и следует за корпусом при переносе."""
    widget, _, _ = canvas
    widget.set_undo_stack(UndoStack(widget))
    widget.load_draft(raw(SCHEME), None)
    widget.resize(820, 600)
    widget.show()
    widget.centerOn(QPointF(400, 280))
    instance = next(i for i in widget.scene().items()
                    if isinstance(i, InstanceItem))
    wire = next(i for i in widget.scene().items() if isinstance(i, NetItem))
    initial = widget.schematic()["blocks"]["main"]["nets"]["n1"]
    x, y = instance.pos().toTuple()
    pin_y = y + instance.size()[1] / 2
    assert [x, pin_y, x - WIRE_CLEARANCE, pin_y] in wire.segments
    assert not any(a == b == x for a, _, b, _ in wire.segments)

    start = widget.mapFromScene(instance.sceneBoundingRect().center())
    end = start + QPoint(140, 120)
    viewport = widget.viewport()
    qtbot.mousePress(viewport, Qt.LeftButton, pos=start)
    qtbot.mouseMove(viewport, pos=end)

    x, y = instance.pos().toTuple()
    pin_y = y + instance.size()[1] / 2
    tip = [x, pin_y, x - WIRE_CLEARANCE, pin_y]
    assert tip in wire.segments
    assert wire.segments != initial["segments"]
    qtbot.mouseRelease(viewport, Qt.LeftButton, pos=end)

    def saved_route():
        return widget.schematic()["blocks"]["main"]["nets"]["n1"]

    moved = saved_route()
    assert tip in moved["segments"]
    widget.undo()
    assert saved_route() == initial
    widget.redo()
    assert saved_route() == moved


def test_wire_drawn_between_opposite_pins_goes_around_body(canvas, qtbot):
    """Соединение противоположных выводов огибает корпус по сетке."""
    widget, _, _ = canvas
    widget.set_undo_stack(UndoStack(widget))
    widget.load_draft(raw(
        "primitive resistor p1 p2\nblock main\ninst r1 prim resistor\n"
        "r1.p1 -\nr1.p2 -\nend\n"
    ), None)
    widget.resize(820, 600)
    widget.show()
    widget.centerOn(QPointF(400, 280))
    widget.set_tool(Tool.WIRE)
    instance = next(i for i in widget.scene().items()
                    if isinstance(i, InstanceItem))
    x, y = instance.pos().toTuple()
    width, height = instance.size()
    pin_y = y + height / 2
    for pin_x in (x, x + width):
        point = widget.mapFromScene(QPointF(pin_x, pin_y))
        qtbot.mouseClick(widget.viewport(), Qt.LeftButton, pos=point)

    route = widget.schematic()["blocks"]["main"]["nets"]["n1"]["segments"]
    left = [x, pin_y, x - WIRE_CLEARANCE, pin_y]
    right = [x + width, pin_y, x + width + WIRE_CLEARANCE, pin_y]
    assert left in route and right in route
    for x1, y1, x2, y2 in route:
        assert x1 == x2 or y1 == y2
        assert (max(x1, x2) <= x or min(x1, x2) >= x + width
                or max(y1, y2) <= y - WIRE_CLEARANCE
                or min(y1, y2) >= y + height + WIRE_CLEARANCE)


def test_placed_subcircuit_inherits_external_pin_sides(canvas):
    """Четыре внешних пина блока появляются на тех же сторонах подсхемы."""
    widget, _, _ = canvas
    widget.set_undo_stack(UndoStack(widget))
    widget.load_draft(raw("block main\nend\nblock block1\nend\n"), None)
    widget.open_block("block1")
    widget.place_element("pin", "", QPointF(80, 120))
    widget.place_element("pin", "", QPointF(80, 220))
    widget.place_element("pin", "", QPointF(1120, 120))
    widget.place_element("pin", "", QPointF(1120, 220))
    widget.open_block("main")
    widget.place_element("sub", "block1", QPointF(260, 100))

    [instance] = widget.draft.block("main").instances()
    pins = widget.schematic()["blocks"]["main"]["instances"][instance.name]
    assert {name: pin["side"] for name, pin in pins["pins"].items()} == {
        "a1": "left", "a2": "left", "a3": "right", "a4": "right",
    }


def test_draft_keeps_orphan_connection_for_editor_diagnostics():
    """Подключение к отсутствующему экземпляру остаётся в черновике, чтобы
    редактор мог показать ошибку.
    """
    draft = EditorDraft.from_raw(raw("block main\nnet n1\nu1.p1 n1\nend\n"))

    [orphan] = draft.block("main").orphan_connections()
    assert (orphan.ref.instance, orphan.ref.pin, orphan.net) == (
        "u1",
        "p1",
        "n1",
    )


def test_draft_edits_do_not_modify_source_model():
    """Правка черновика не должна менять модель до принятия изменений."""
    model = Netlist()
    model.add_block("main").add_net("n1")
    draft = EditorDraft.from_model(model)

    draft.block("main").add_net("draft_only")

    assert [net.name for net in model.block("main").nets()] == ["n1"]


def test_new_document_replaces_draft_but_leaves_accepted_model(canvas):
    """Создание нового черновика оставляет в нём только main и не меняет
    принятую модель.
    """
    widget, model, _ = canvas
    widget.load_draft(raw(SCHEME), None)
    model.add_block("accepted")

    widget.new_document()

    assert [b.name for b in widget.draft.blocks()] == ["main"]
    assert [b.name for b in model.blocks()] == ["accepted"]


def test_load_opens_main_even_when_another_block_comes_first(canvas):
    """При загрузке холст открывает main, даже если он записан после другого
    блока. Панель блоков показывает тот же выбор.
    """
    widget, _, blocks = canvas

    widget.load_draft(raw(SCHEME), None)

    assert widget.current_block == "main"
    assert blocks.current() == "main"
    assert widget.schematic()["blocks"]["main"]["instances"]["r1"]["pos"]


def test_open_block_synchronizes_selection_and_clears_previous_selection(
    canvas, qtbot
):
    """При переходе в другой блок панель выделяет его, а выбор объектов на
    холсте сбрасывается.
    """
    widget, _, blocks = canvas
    widget.load_draft(raw(SCHEME), None)
    widget.select([("main", "inst", "r1")])
    assert widget.selected() == [("main", "inst", "r1")]

    with qtbot.waitSignal(widget.currentBlockChanged) as change:
        widget.open_block("aux")

    assert change.args == ["aux"]
    assert blocks.current() == "aux"
    assert widget.selected() == []


def test_schematic_restores_explicit_instance_position(canvas):
    """Координаты и размер экземпляра берутся из схематика вместо
    автоматической раскладки.
    """
    widget, _, _ = canvas
    geometry = {
        "version": 1,
        "blocks": {
            "main": {"instances": {"r1": {"pos": [240, 160], "size": [90, 50]}}}
        },
    }

    widget.load_draft(raw(SCHEME), geometry)

    instance = widget.schematic()["blocks"]["main"]["instances"]["r1"]
    assert (instance["pos"], instance["size"]) == ([240, 160], [90, 50])


def test_invalid_schematic_values_are_laid_out_automatically(canvas):
    """Неверные значения в правильном JSON схематика не мешают загрузке:
    такие объекты раскладываются автоматически, как отсутствующие.
    """
    widget, _, _ = canvas
    damaged = {
        "version": 1,
        "blocks": {
            "main": {
                "frame": "oops",
                "pins": {"input": {"side": "middle", "offset": "x"}},
                "instances": {"r1": {"pos": [240, "x"], "size": None,
                                     "pins": {"p1": "left"}}},
                "nets": {"n1": {"segments": [[1, 2]], "junctions": 3}},
            }
        },
    }
    widget.load_draft(raw(SCHEME), None)
    expected = widget.schematic()["blocks"]["main"]

    widget.load_draft(raw(SCHEME), damaged)

    assert widget.schematic()["blocks"]["main"] == expected


@pytest.mark.parametrize(
    ("body", "code"),
    [
        ("inst u1 sub aux\ninst u1 sub aux", "E404"),
        ("net n1\npin p1 n1\npin p1 n1", "E503"),
        ("net n1\nnet n1", "E602"),
        ("pin p1 missing", "E601"),
        ("u1.p1 -", "E405"),
    ],
    ids=[
        "duplicate-instance",
        "duplicate-pin",
        "duplicate-net",
        "unknown-net",
        "orphan",
    ],
)
def test_validate_reports_local_error_before_accepting_draft(
    canvas, body, code
):
    """Каждый некорректный черновик даёт свой код ошибки. Проверка оставляет
    принятую модель пустой.
    """
    widget, model, _ = canvas
    widget.load_draft(raw(f"block main\n{body}\nend\n"), None)

    diagnostics = widget.validate()

    assert [diag.code for diag in diagnostics] == [code]
    assert diagnostics[0].severity is Severity.ERROR
    assert model.is_empty()


def test_invalid_commit_keeps_last_accepted_model(canvas, qtbot):
    """Если черновик содержит ошибку, холст сообщает об отказе и сохраняет
    последнее принятое состояние.
    """
    widget, model, _ = canvas
    model.add_block("main").add_net("accepted")
    widget.load_draft(raw("block main\npin p1 missing\nend\n"), None)

    with qtbot.waitSignal(widget.committed) as committed:
        diagnostics = widget.commit()

    assert committed.args == [False]
    assert [diag.code for diag in diagnostics] == ["E601"]
    assert [net.name for net in model.block("main").nets()] == ["accepted"]


def test_valid_commit_preserves_connections_in_accepted_model(canvas, qtbot):
    """При принятии корректного черновика подключение экземпляра к цепи
    переносится в модель.
    """
    widget, model, _ = canvas
    widget.load_draft(raw(SCHEME), None)

    with qtbot.waitSignal(widget.committed) as committed:
        assert widget.commit() == []

    assert committed.args == [True]
    assert model.block("main").instance("r1").pins()[0].net == "n1"


def test_warning_does_not_prevent_commit(qtbot):
    """Предупреждение возвращается в списке диагностик и не мешает принять
    черновик.
    """
    warning = Diagnostic(
        "W604", Severity.WARNING, "editor", "test", SourceLoc(None, None)
    )
    model = Netlist()
    widget = Canvas(model, None, None, None, lambda draft: [warning])
    qtbot.addWidget(widget)

    with qtbot.waitSignal(widget.committed) as committed:
        assert widget.commit() == [warning]

    assert committed.args == [True]
    assert model.find_block("main") is not None


def test_reset_replaces_unaccepted_changes_with_model_state(canvas):
    """Сброс убирает непринятые правки и возвращает в черновик содержимое
    модели.
    """
    widget, model, _ = canvas
    model.add_block("main").add_net("accepted")
    widget.load_draft(raw("block main\nnet pending\nend\n"), None)

    widget.reset_to_model()

    assert [net.name for net in widget.draft.block("main").nets()] == [
        "accepted"
    ]


def test_add_instance_command_restores_position_after_undo_and_redo(
    canvas, qtbot
):
    """Отмена убирает добавленный экземпляр. Повтор возвращает его на то же
    место.
    """
    widget, _, _ = canvas
    widget.load_draft(raw("primitive resistor p1 p2\nblock main\nend\n"), None)
    command = AddInstanceCommand("main", "r1", "prim", "resistor", (240, 160))

    with qtbot.waitSignal(widget.draftChanged):
        command.redo(widget)
    command.undo(widget)
    assert not widget.draft.block("main").instances()
    command.redo(widget)

    assert widget.schematic()["blocks"]["main"]["instances"]["r1"]["pos"] == [
        240,
        160,
    ]


def test_serialized_move_command_retains_both_positions(canvas):
    """Команда, восстановленная из JSON, сохраняет обе позиции для отмены и
    повторного применения.
    """
    widget, _, _ = canvas
    widget.load_draft(raw(SCHEME), None)
    command = MoveInstanceCommand("main", "r1", (100, 100), (240, 160))
    restored = MoveInstanceCommand.from_dict(
        json.loads(json.dumps(command.to_dict()))
    )

    restored.redo(widget)
    assert widget.schematic()["blocks"]["main"]["instances"]["r1"]["pos"] == [
        240,
        160,
    ]
    restored.undo(widget)

    assert widget.schematic()["blocks"]["main"]["instances"]["r1"]["pos"] == [
        100,
        100,
    ]


def test_undo_remove_net_restores_connections_and_geometry(canvas):
    """Отмена удаления цепи восстанавливает её геометрию и оба подключения."""
    widget, _, _ = canvas
    widget.load_draft(raw("block main\npin p1 -\npin p2 -\nend\n"), None)
    geometry = {"segments": [[20, 20, 80, 20]], "junctions": []}
    AddNetCommand(
        "main", "n1", geometry, [PinRef(None, "p1"), PinRef(None, "p2")]
    ).redo(widget)
    command = RemoveNetCommand(widget.net_snapshot("main", "n1"))

    command.redo(widget)
    assert [p.net for p in widget.draft.block("main").pins()] == [None, None]
    command.undo(widget)

    assert [p.net for p in widget.draft.block("main").pins()] == ["n1", "n1"]
    assert widget.schematic()["blocks"]["main"]["nets"]["n1"] == geometry


@pytest.mark.parametrize(
    ("block", "instance"),
    [("aux", "r1"), ("main", "r2")],
    ids=["other-block", "other-instance"],
)
def test_moves_of_different_instances_are_not_merged(block, instance):
    """Команды перемещения разных экземпляров или блоков нельзя объединять."""
    first = MoveInstanceCommand("main", "r1", (20, 20), (40, 40))
    second = MoveInstanceCommand(block, instance, (40, 40), (80, 80))

    assert first.merge_with(second) is False


def test_merged_move_undo_returns_to_start_of_drag(canvas):
    """Отмена объединённого движения возвращает экземпляр в точку, откуда
    начали перетаскивать.
    """
    widget, _, _ = canvas
    widget.load_draft(raw(SCHEME), None)
    start = tuple(
        widget.schematic()["blocks"]["main"]["instances"]["r1"]["pos"]
    )
    first = MoveInstanceCommand("main", "r1", start, (240, 160))
    second = MoveInstanceCommand("main", "r1", (240, 160), (280, 180))
    first.redo(widget)
    second.redo(widget)
    assert first.merge_with(second)

    first.undo(widget)

    assert widget.schematic()["blocks"]["main"]["instances"]["r1"][
        "pos"
    ] == list(start)
