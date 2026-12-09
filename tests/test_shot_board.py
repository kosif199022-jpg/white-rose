"""اختبارات لوحة اللقطات: بطاقات وحالة وترتيب واعتماديات."""
import unittest

from white_rose import shot_board as sb


def valid_cards():
    return [
        {"id": "open", "title": "افتتاحية دعاء الصباح",
         "stage": "storyboard"},
        {"id": "idea", "title": "الفكرة تشرح الصدر",
         "stage": "storyboard", "depends_on": ["open"]},
        {"id": "timing", "title": "توقيت اللقطات",
         "stage": "animatic", "depends_on": ["idea"]},
        {"id": "move", "title": "حركة الشخصيات",
         "stage": "animation", "depends_on": ["timing"]},
        {"id": "light", "title": "إضاءة الفجر",
         "stage": "lighting", "depends_on": ["move"]},
        {"id": "export", "title": "التصدير النهائي",
         "stage": "export", "depends_on": ["light"]},
    ]


class PlanTests(unittest.TestCase):
    def test_plan_normalizes_defaults_and_orders(self):
        board = sb.shot_board_plan(valid_cards(), title="دعاء الصباح")
        self.assertEqual(board["kind"], sb.SHOT_BOARD_KIND)
        self.assertEqual(board["title"], "دعاء الصباح")
        self.assertEqual([c["order"] for c in board["cards"]],
                         [0, 1, 2, 3, 4, 5])
        self.assertTrue(all(c["status"] == "todo"
                            for c in board["cards"]))
        self.assertEqual(board["cards"][1]["depends_on"], ["open"])

    def test_plan_accepts_explicit_permutation_orders(self):
        # بطاقات مستقلة بلا اعتماديات بترتيب صريح مقلوب.
        cards = [
            {"id": "a", "title": "أول لقطة", "stage": "storyboard",
             "order": 2},
            {"id": "b", "title": "ثاني لقطة", "stage": "animatic",
             "order": 0},
            {"id": "c", "title": "ثالث لقطة", "stage": "grade",
             "order": 1},
        ]
        board = sb.shot_board_plan(cards)
        self.assertEqual([c["id"] for c in board["cards"]],
                         ["b", "c", "a"])
        self.assertEqual([c["order"] for c in board["cards"]],
                         [0, 1, 2])

    def test_explicit_orders_must_be_a_permutation(self):
        cards = valid_cards()
        cards[0]["order"] = 0
        cards[1]["order"] = 0
        with self.assertRaises(ValueError):
            sb.shot_board_plan(cards)

    def test_partial_orders_rejected(self):
        cards = valid_cards()
        cards[0]["order"] = 0
        with self.assertRaises(ValueError):
            sb.shot_board_plan(cards)

    def test_empty_cards_rejected(self):
        with self.assertRaises(ValueError):
            sb.shot_board_plan([])

    def test_duplicate_id_rejected(self):
        cards = valid_cards()
        cards[1]["id"] = "open"
        with self.assertRaises(ValueError):
            sb.shot_board_plan(cards)

    def test_bad_stage_rejected(self):
        cards = valid_cards()
        cards[0]["stage"] = "shooting"
        with self.assertRaises(ValueError):
            sb.shot_board_plan(cards)

    def test_bad_status_rejected(self):
        cards = valid_cards()
        cards[0]["status"] = "finished"
        with self.assertRaises(ValueError):
            sb.shot_board_plan(cards)

    def test_unknown_dependency_rejected(self):
        cards = valid_cards()
        cards[1]["depends_on"] = ["ghost"]
        with self.assertRaises(ValueError):
            sb.shot_board_plan(cards)

    def test_self_dependency_rejected(self):
        cards = valid_cards()
        cards[0]["depends_on"] = ["open"]
        with self.assertRaises(ValueError):
            sb.shot_board_plan(cards)

    def test_dependency_on_later_card_rejected(self):
        cards = valid_cards()
        cards[0]["depends_on"] = ["idea"]
        with self.assertRaises(ValueError):
            sb.shot_board_plan(cards)

    def test_done_before_dependency_rejected(self):
        cards = valid_cards()
        cards[1]["status"] = "done"
        with self.assertRaises(ValueError):
            sb.shot_board_plan(cards)

    def test_all_done_with_done_deps_ok(self):
        cards = valid_cards()
        for c in cards:
            c["status"] = "done"
        board = sb.shot_board_plan(cards)
        self.assertTrue(sb.shot_board_check(board)["ok"])

    def test_nine_stages_known(self):
        self.assertEqual(len(sb.STAGE_ORDER), 9)
        self.assertEqual(sb.STAGE_ORDER[0], "storyboard")
        self.assertEqual(sb.STAGE_ORDER[-1], "export")


class FromShotsTests(unittest.TestCase):
    def test_from_shots_chains_dependencies(self):
        board = sb.shot_board_from_shots(
            [{"label": "دعاء الصباح يشرح الصدر"},
             {"label": "الطمأنينة تملأ القلب"},
             {"label": "خاتمة دعاء الصباح"}],
            stage="storyboard", title="دعاء")
        self.assertEqual([c["id"] for c in board["cards"]],
                         ["shot-01", "shot-02", "shot-03"])
        self.assertEqual(board["cards"][1]["depends_on"], ["shot-01"])
        self.assertEqual(board["cards"][2]["depends_on"], ["shot-02"])
        self.assertEqual(board["cards"][0]["depends_on"], [])
        self.assertTrue(all(c["stage"] == "storyboard"
                            for c in board["cards"]))

    def test_from_shots_empty_rejected(self):
        with self.assertRaises(ValueError):
            sb.shot_board_from_shots([])

    def test_from_shots_bad_stage_rejected(self):
        with self.assertRaises(ValueError):
            sb.shot_board_from_shots([{"label": "أ"}], stage="shoot")


class OpsTests(unittest.TestCase):
    def test_add_appends_and_keeps_original(self):
        board = sb.shot_board_plan(valid_cards())
        bigger = sb.shot_board_add(
            board, {"id": "grade", "title": "تدرج الألوان",
                    "stage": "grade", "depends_on": ["export"]})
        self.assertEqual(len(board["cards"]), 6)
        self.assertEqual(len(bigger["cards"]), 7)
        self.assertEqual(bigger["cards"][-1]["order"], 6)
        self.assertEqual(bigger["cards"][-1]["status"], "todo")

    def test_add_duplicate_id_rejected(self):
        board = sb.shot_board_plan(valid_cards())
        with self.assertRaises(ValueError):
            sb.shot_board_add(board, {"id": "open", "title": "مكررة",
                                      "stage": "storyboard"})

    def test_add_unknown_dependency_rejected(self):
        board = sb.shot_board_plan(valid_cards())
        with self.assertRaises(ValueError):
            sb.shot_board_add(board, {"id": "x", "title": "شبح",
                                      "stage": "grade",
                                      "depends_on": ["ghost"]})

    def test_move_renumbers(self):
        board = sb.shot_board_plan([
            {"id": "a", "title": "أول لقطة", "stage": "storyboard"},
            {"id": "b", "title": "ثاني لقطة", "stage": "storyboard"},
            {"id": "c", "title": "ثالث لقطة", "stage": "animatic"},
        ])
        moved = sb.shot_board_move(board, "c", 0)
        self.assertEqual([c["id"] for c in moved["cards"]],
                         ["c", "a", "b"])
        self.assertEqual([c["order"] for c in moved["cards"]],
                         [0, 1, 2])
        # اللوحة الأصلية لم تتغير.
        self.assertEqual([c["id"] for c in board["cards"]],
                         ["a", "b", "c"])

    def test_move_breaking_dependency_rejected(self):
        board = sb.shot_board_plan(valid_cards())
        with self.assertRaises(ValueError):
            sb.shot_board_move(board, "light", 1)

    def test_move_out_of_range_rejected(self):
        board = sb.shot_board_plan(valid_cards())
        with self.assertRaises(ValueError):
            sb.shot_board_move(board, "open", 6)
        with self.assertRaises(ValueError):
            sb.shot_board_move(board, "ghost", 0)

    def test_reorder_full_permutation(self):
        board = sb.shot_board_plan([
            {"id": "a", "title": "أول لقطة", "stage": "storyboard"},
            {"id": "b", "title": "ثاني لقطة", "stage": "storyboard"},
            {"id": "c", "title": "ثالث لقطة", "stage": "animatic"},
        ])
        reordered = sb.shot_board_reorder(board, ["c", "a", "b"])
        self.assertEqual([c["id"] for c in reordered["cards"]],
                         ["c", "a", "b"])
        self.assertEqual([c["order"] for c in reordered["cards"]],
                         [0, 1, 2])

    def test_reorder_missing_or_extra_rejected(self):
        board = sb.shot_board_plan(valid_cards())
        with self.assertRaises(ValueError):
            sb.shot_board_reorder(board, ["open", "idea"])
        with self.assertRaises(ValueError):
            ids = [c["id"] for c in board["cards"]] + ["ghost"]
            sb.shot_board_reorder(board, ids)

    def test_reorder_breaking_dependency_rejected(self):
        board = sb.shot_board_plan(valid_cards())
        ids = [c["id"] for c in board["cards"]]
        ids.reverse()
        with self.assertRaises(ValueError):
            sb.shot_board_reorder(board, ids)

    def test_set_status_done_requires_done_deps(self):
        board = sb.shot_board_plan(valid_cards())
        with self.assertRaises(ValueError):
            sb.shot_board_set_status(board, "idea", "done")
        done = sb.shot_board_set_status(board, "open", "done")
        done = sb.shot_board_set_status(done, "idea", "done")
        self.assertEqual(done["cards"][1]["status"], "done")
        self.assertEqual(board["cards"][0]["status"], "todo")

    def test_set_status_unknown_rejected(self):
        board = sb.shot_board_plan(valid_cards())
        with self.assertRaises(ValueError):
            sb.shot_board_set_status(board, "open", "finished")
        with self.assertRaises(ValueError):
            sb.shot_board_set_status(board, "ghost", "done")

    def test_undone_blocked_when_dependent_done(self):
        board = sb.shot_board_plan(valid_cards())
        done = sb.shot_board_set_status(board, "open", "done")
        done = sb.shot_board_set_status(done, "idea", "done")
        with self.assertRaises(ValueError):
            sb.shot_board_set_status(done, "open", "todo")

    def test_active_card_blocked_when_dep_blocked(self):
        board = sb.shot_board_plan(valid_cards())
        blocked = sb.shot_board_set_status(board, "open", "blocked")
        with self.assertRaises(ValueError):
            sb.shot_board_set_status(blocked, "idea", "in_progress")
        # todo مع اعتماد متوقف مسموح: البطاقة تنتظر فقط.
        check = sb.shot_board_check(blocked)
        self.assertTrue(check["ok"], check["findings"])


class CheckReadyReportTests(unittest.TestCase):
    def test_ready_lists_only_todo_with_done_deps(self):
        board = sb.shot_board_plan(valid_cards())
        self.assertEqual([c["id"] for c in sb.shot_board_ready(board)],
                         ["open"])
        done = sb.shot_board_set_status(board, "open", "done")
        self.assertEqual([c["id"] for c in sb.shot_board_ready(done)],
                         ["idea"])

    def test_check_reports_cycle_and_order_gap(self):
        bad = {"kind": sb.SHOT_BOARD_KIND, "title": "سيئة",
               "cards": [
                   {"id": "a", "title": "أ", "stage": "storyboard",
                    "status": "todo", "order": 0, "depends_on": ["b"]},
                   {"id": "b", "title": "ب", "stage": "storyboard",
                    "status": "todo", "order": 2, "depends_on": ["a"]},
               ]}
        check = sb.shot_board_check(bad)
        self.assertFalse(check["ok"])
        codes = {f["code"] for f in check["findings"]}
        self.assertIn("dependency-cycle", codes)
        self.assertIn("order-gap", codes)
        self.assertIn("dependency-order", codes)

    def test_check_reports_unknown_dep_and_empty_title(self):
        bad = {"kind": sb.SHOT_BOARD_KIND, "title": "",
               "cards": [
                   {"id": "a", "title": "", "stage": "storyboard",
                    "status": "todo", "order": 0,
                    "depends_on": ["ghost"]},
               ]}
        check = sb.shot_board_check(bad)
        codes = {f["code"] for f in check["findings"]}
        self.assertIn("unknown-dependency", codes)
        self.assertIn("empty-title", codes)

    def test_check_empty_board(self):
        bad = {"kind": sb.SHOT_BOARD_KIND, "title": "", "cards": []}
        check = sb.shot_board_check(bad)
        self.assertFalse(check["ok"])
        self.assertIn("empty-board",
                      {f["code"] for f in check["findings"]})

    def test_report_counts_and_text(self):
        board = sb.shot_board_plan(valid_cards())
        board = sb.shot_board_set_status(board, "open", "done")
        board = sb.shot_board_set_status(board, "idea", "blocked")
        report = sb.shot_board_report(board)
        self.assertEqual(report["capability"], "direct.shot_board")
        self.assertEqual(report["cards"], 6)
        self.assertEqual(report["done"], 1)
        self.assertEqual(report["by_status"]["blocked"], 1)
        self.assertEqual(report["by_stage"]["storyboard"], 2)
        self.assertEqual(report["blocked"], ["idea"])
        self.assertEqual(report["ready"], [])
        self.assertTrue(report["ok"])
        self.assertIn("لوحة لقطات", report["text"])
        self.assertIn("جاهزة للتسليم", report["text"])

    def test_handler_cards_and_board(self):
        report = sb.HANDLERS["direct.shot_board"](
            {"cards": valid_cards(), "title": "دعاء"})
        self.assertTrue(report["ok"])
        self.assertEqual(report["capability"], "direct.shot_board")
        board = sb.shot_board_plan(valid_cards())
        report2 = sb.HANDLERS["direct.shot_board"]({"board": board})
        self.assertTrue(report2["ok"])
        with self.assertRaises(ValueError):
            sb.HANDLERS["direct.shot_board"]({})

    def test_info_contract(self):
        self.assertEqual(set(sb.HANDLERS), set(sb.INFO))
        self.assertIn("direct.shot_board", sb.INFO)
        self.assertIn("cards", sb.INFO["direct.shot_board"][1])


if __name__ == "__main__":
    unittest.main()
