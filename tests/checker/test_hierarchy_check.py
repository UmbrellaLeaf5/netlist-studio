import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from src.checker import hierarchy_check
from src.core.hierarchy import HierEdge
from src.core.model import CheckOptions, Severity, SourceLoc
from tests.core.fakes import FakeBlock, FakeInstance, FakePrimitive, FakeView, loc


def walker(missing=(), reachable=()):
    result = Mock(spec_set=["missing", "reachable"])
    result.missing.return_value = list(missing)
    result.reachable.return_value = set(reachable)
    return result


def index(blocks, primitives=None):
    return SimpleNamespace(blocks=blocks, primitives=primitives or {})


class HierarchyCheckTest(unittest.TestCase):
    def test_valid_hierarchy(self):
        main = FakeBlock("main")
        view = FakeView([main])
        graph = walker(reachable={"main"})

        self.assertEqual(
            hierarchy_check.check(view, walker=graph,
                                  index=index({"main": [main]})),
            [],
        )
        graph.missing.assert_called_once_with()
        graph.reachable.assert_called_once_with("main")

    def test_duplicate_definitions(self):
        main = FakeBlock("main", loc(1))
        duplicate = FakeBlock("main", loc(4))
        first_primitive = FakePrimitive("D", loc=loc(2))
        duplicate_primitive = FakePrimitive("D", loc=loc(6))
        view = FakeView([main, duplicate], [first_primitive, duplicate_primitive])

        result = hierarchy_check.check(
            view,
            walker=walker(reachable={"main"}),
            index=index({"main": [main, duplicate]},
                        {"D": [first_primitive, duplicate_primitive]}),
        )

        self.assertEqual([(diag.code, diag.loc.line) for diag in result],
                         [("E203", 4), ("E205", 6)])

    def test_missing_block_and_root(self):
        other = FakeBlock("other", loc(1))
        edge = HierEdge("other", "x", "missing", loc(2))
        view = FakeView([other], source_file="test.net")
        graph = walker(missing=[edge])

        result = hierarchy_check.check(
            view, walker=graph, index=index({"other": [other]})
        )

        self.assertEqual([diag.code for diag in result], ["E201", "E204"])
        self.assertEqual(result[0].loc, loc(2))
        self.assertEqual(result[1].loc, SourceLoc("test.net", None))
        graph.reachable.assert_not_called()

    def test_unknown_primitive_strict_and_relaxed(self):
        instance = FakeInstance("d", "prim", "unknown", loc(3))
        main = FakeBlock("main", instance_list=[instance])
        view = FakeView([main])
        graph = walker(reachable={"main"})
        model_index = index({"main": [main]})

        strict = hierarchy_check.check(view, CheckOptions(), graph, model_index)
        relaxed = hierarchy_check.check(
            view, CheckOptions(strict_primitives=False), graph, model_index
        )

        self.assertEqual((strict[0].code, strict[0].severity),
                         ("E202", Severity.ERROR))
        self.assertEqual((relaxed[0].code, relaxed[0].severity),
                         ("W202", Severity.WARNING))

    def test_unreachable_block(self):
        main = FakeBlock("main", loc(1))
        unused = FakeBlock("unused", loc(5))
        view = FakeView([main, unused])

        result = hierarchy_check.check(
            view,
            walker=walker(reachable={"main"}),
            index=index({"main": [main], "unused": [unused]}),
        )

        self.assertEqual([(diag.code, diag.block, diag.loc.line) for diag in result],
                         [("W206", "unused", 5)])

    def test_missing_block_text_names_instance(self):
        # Текст как в примере вывода п. 6.3.
        main = FakeBlock("main")
        edge = HierEdge("main", "x1", "block7", loc(30))
        view = FakeView([main])

        result = hierarchy_check.check(
            view, walker=walker([edge], {"main"}), index=index({"main": [main]})
        )

        self.assertEqual(result[0].format(), "test.net:30: error E201 [hierarchy] "
                         "инстанс 'x1' ссылается на несуществующий блок 'block7'")

    def test_wrong_kind_is_left_to_subcircuit_check(self):
        # sub на примитив и prim на блок — это E403, наборы проверок не пересекаются.
        primitive = FakePrimitive("D")
        leaf = FakeBlock("leaf")
        main = FakeBlock("main", instance_list=[
            FakeInstance("x", "sub", "D", loc(3)), FakeInstance("y", "prim", "leaf", loc(4)),
        ])
        view = FakeView([main, leaf], [primitive])
        graph = walker(missing=[HierEdge("main", "x", "D", loc(3))],
                       reachable={"main", "leaf"})

        result = hierarchy_check.check(
            view, walker=graph,
            index=index({"main": [main], "leaf": [leaf]}, {"D": [primitive]}),
        )

        self.assertEqual(result, [])

    def test_missing_block_in_repeated_definition(self):
        # walker видит только первое определение leaf, второе проверяется отдельно.
        main = FakeBlock("main", loc(1))
        leaf = FakeBlock("leaf", loc(5))
        duplicate = FakeBlock("leaf", loc(8), instance_list=[
            FakeInstance("g", "sub", "ghost", loc(9)), FakeInstance("s", "sub", "leaf", loc(10)),
        ])
        view = FakeView([main, leaf, duplicate])

        result = hierarchy_check.check(
            view, walker=walker(reachable={"main", "leaf"}),
            index=index({"main": [main], "leaf": [leaf, duplicate]}),
        )

        self.assertEqual([(diag.code, diag.loc.line, diag.obj) for diag in result],
                         [("E203", 8, "leaf"), ("E201", 9, "g")])

    def test_accepts_other_keywords(self):
        main = FakeBlock("main")

        self.assertEqual(
            hierarchy_check.check(FakeView([main]), walker=walker(reachable={"main"}),
                                  index=index({"main": [main]}), flat=True),
            [],
        )

    def test_codes_match_section_7(self):
        self.assertEqual(hierarchy_check.CODES, {
            "E201": "подсхема ссылается на несуществующий блок (неполнота иерархии)",
            "E202": "примитив не объявлен (не входит в разрешённый набор)",
            "W202": "примитив не объявлен (при --lenient-primitives)",
            "E203": "повторное определение блока",
            "E204": "нет корневого блока",
            "E205": "повторное объявление примитива",
            "W206": "блок недостижим из корневого",
        })


if __name__ == "__main__":
    unittest.main()
