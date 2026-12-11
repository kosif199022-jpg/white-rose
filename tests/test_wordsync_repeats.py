import unittest
from white_rose.wordsync import wordsync_compile


def planned(id_,word,a,b):
    return dict(id=id_,word=word,target_start_s=a,target_end_s=b)


def measured(id_,word,a,b):
    return dict(id=id_,word=word,start_s=a,end_s=b)


class RepeatTimingTest(unittest.TestCase):
    def test_omitted_second_copy_does_not_steal_first_words_timing(self):
        report=wordsync_compile("repeat",[planned("s1","يَا",.2,.4),
                                          planned("s2","يَا",1.4,1.6)],
                                 [measured("h1","يا",.21,.41)],2,fps=25)
        self.assertEqual(report["stats"]["missed"],["s2"])
        self.assertEqual(report["pairs"][0]["script_id"],"s1")
        self.assertEqual(report["pairs"][0]["word"],"يَا")
        self.assertEqual([(r["word_id"], r["frame_start"],r["frame_end"])
                          for r in report["highlight_runs"]],[("s1",5,10)])

    def test_later_copy_is_selected_when_that_is_what_was_heard(self):
        report=wordsync_compile("repeat",[planned("s1","يا",.2,.4),
                                          planned("s2","يا",1.4,1.6)],
                                 [measured("h1","يا",1.41,1.61)],2)
        self.assertEqual(report["stats"]["missed"],["s1"])

    def test_extra_repeat_keeps_the_recording_nearest_the_script(self):
        report=wordsync_compile("repeat",[planned("s1","يا",.2,.4)],
                                 [measured("h1","يا",.21,.41),measured("h2","يا",1.41,1.61)],2)
        self.assertEqual(report["stats"]["extra"],["h2"])

    def test_exact_word_wins_even_when_the_other_word_is_closer(self):
        report=wordsync_compile("repeat",[planned("s1","يا",.2,.4)],
                                 [measured("h1","هو",.2,.4),measured("h2","يا",1.41,1.61)],2)
        self.assertEqual(report["stats"]["extra"],["h1"])
        self.assertEqual(report["pairs"][0]["heard_id"],"h2")
