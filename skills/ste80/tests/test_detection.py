"""Detection tests for scripts/ste_check.py: tells, tense regexes, sentence splitting, word counts and --compare.

Each test pins one fix made in the ste80 fork (see the 4.2.0 entry in the repo CHANGELOG).
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import ste_check  # noqa: E402


def rules(text: str, strict: bool = False, **kw) -> list[str]:
    return [f.rule for f in ste_check.check(text, strict, **kw)]


class TestTells(unittest.TestCase):
    def test_contracted_not_x_but_y(self) -> None:
        self.assertIn("not-x-but-y", rules("This isn't just a cache, it's a database.\n"))

    def test_curly_apostrophes_do_not_hide_tells(self) -> None:
        self.assertIn("not-x-but-y", rules("It’s not just a cache, it’s a database.\n"))
        self.assertIn("run-up", rules("Let’s dive in.\n"))

    def test_strict_flags_lets_and_curly_contractions(self) -> None:
        self.assertIn("contraction", rules("Let's start the pump.\n", strict=True))
        self.assertIn("contraction", rules("Don’t start the pump.\n", strict=True))

    def test_swap_words_match_inflected_forms(self) -> None:
        for sentence in ("The SDK leverages the cache.", "The team utilizes Redis.",
                         "We showcased the demo.", "The job is utilizing the cache."):
            self.assertIn("word", rules(sentence + "\n"), sentence)

    def test_swap_words_do_not_match_longer_words(self) -> None:
        self.assertNotIn("word", rules("Employees and providers use it.\n"))

    def test_and_fostering_rider(self) -> None:
        self.assertIn("ing-rider", rules("The team shipped dark mode and fostering a calm experience.\n"))

    def test_en_dash_between_words_but_not_ranges(self) -> None:
        self.assertIn("dash", rules("The migration – which took six weeks – is done.\n"))
        self.assertNotIn("dash", rules("The job takes 10–15 minutes.\n"))

    def test_let_me_know_what_you_think(self) -> None:
        self.assertIn("chatbot", rules("Try it today. Let me know what you think!\n"))


class TestTenseRegexes(unittest.TestCase):
    def test_adjectives_are_not_passive(self) -> None:
        text = ("The light is red. The list is none of your concern. It is indeed fast. "
                "The best time is when the queue is empty. The drop is significant.\n")
        self.assertNotIn("passive", rules(text))

    def test_real_passives_still_flagged(self) -> None:
        self.assertIn("passive", rules("The token is validated by the gateway.\n"))
        self.assertIn("passive", rules("The file is written by the job.\n"))
        for text in ("The file was overwritten.", "The cloth is woven by hand.", "The fix is proven.",
                     "The work is undertaken by the team."):
            self.assertIn("passive", rules(text + "\n"), text)

    def test_has_plus_non_participle_is_not_perfect(self) -> None:
        self.assertNotIn("perfect-tense", rules("She has often said so. He has children.\n"))

    def test_real_perfect_tense_still_flagged(self) -> None:
        self.assertIn("perfect-tense", rules("The job has failed.\n"))
        self.assertIn("perfect-tense", rules("The team has already shipped it.\n"))
        self.assertIn("perfect-tense", rules("The key has been rotated.\n"))

    def test_ing_adjective_is_not_progressive(self) -> None:
        self.assertNotIn("progressive", rules("The result is interesting.\n"))
        self.assertIn("progressive", rules("The job is running.\n"))


class TestSentenceLimits(unittest.TestCase):
    def test_leading_condition_description_gets_25(self) -> None:
        # 22 words: a description that starts with "When". Strict limit for descriptions is 25.
        text = ("When the nightly job finishes, the report service sends a summary of the failed "
                "runs to the team channel in the morning.\n")
        self.assertNotIn("sentence-length", rules(text, strict=True))

    def test_verify_instruction_gets_20(self) -> None:
        # 22 words: an instruction that starts with "Verify". Strict limit for instructions is 20.
        text = ("Verify that the backup of the production database is complete and that the restore "
                "test on the staging host passed last night.\n")
        found = [f for f in ste_check.check(text, True) if f.rule == "sentence-length"]
        self.assertEqual(len(found), 1)
        self.assertIn("instruction", found[0].message)

    def test_condition_then_command_is_instruction(self) -> None:
        text = ("If the job still runs after 30 minutes, abort it and roll back the database with the "
                "script from the release notes.\n")
        found = [f for f in ste_check.check(text, True) if f.rule == "sentence-length"]
        self.assertEqual(len(found), 1)
        self.assertIn("instruction", found[0].message)

    def test_abbreviations_do_not_split_sentences(self) -> None:
        stats = ste_check.summary("The U.S. team ships in Jan. and the U.K. team ships in Fig. 3 later.\n")
        self.assertEqual(stats["sentences"], 1)

    def test_word_count_tokens(self) -> None:
        self.assertEqual(ste_check.count_words("Run ./rollback.sh 2026.11 or press Ctrl+C, e.g. now."), 8)
        self.assertEqual(ste_check.count_words("The well-known API waits 40 ms."), 5)


class TestQuotesHeadingsAndBlocks(unittest.TestCase):
    def test_quoted_text_is_not_linted(self) -> None:
        text = 'The guide says "it is not just a cache, it is a database; it scales".\n'
        self.assertEqual(rules(text), [])
        self.assertNotIn("word", rules('The label says "you should restart".\n', strict=True))

    def test_heading_is_its_own_unit_and_may_use_ing(self) -> None:
        text = "## Getting started\nThe tool runs fast.\n"
        self.assertNotIn("ing-form", rules(text))
        self.assertEqual(ste_check.summary(text)["sentences"], 2)

    def test_unclosed_fence_warns(self) -> None:
        self.assertIn("unclosed-fence", rules("```\ncode here\nThe seamless tool runs.\n"))

    def test_indented_code_is_skipped(self) -> None:
        self.assertEqual(rules("Run this:\n\n    leverage --robust; x — y\n"), [])


class TestModeWordLists(unittest.TestCase):
    CONNECTORS = ("However, the tool uses the API via HTTPS to provide data and ensure that it is "
                  "fresh, whether or not the cache is warm.\n")

    def test_connectors_flag_only_in_strict(self) -> None:
        self.assertNotIn("word", rules(self.CONNECTORS))
        self.assertIn("word", rules(self.CONNECTORS, strict=True))

    def test_strict_skips_names_dates_and_follow(self) -> None:
        self.assertNotIn("word", rules("Merge to the main branch in May 2024 and follow the steps.\n", strict=True))

    def test_linked_to_from_is_not_vague_association(self) -> None:
        self.assertNotIn("vague-association", rules("The page is linked to from the README.\n"))

    def test_strict_could_message_allows_past_ability(self) -> None:
        msgs = [f.message for f in ste_check.check("The pump could fail.\n", True) if f.rule == "word"]
        self.assertTrue(any("past" in m for m in msgs), msgs)


class TestCompareFixes(unittest.TestCase):
    def test_dropped_qualifiers_are_counted(self) -> None:
        original = ("It cuts latency, in most cases by up to 60%. You may need to call `cache.flush()`. "
                    "The TTL can be changed.\n")
        rewrite = "It cuts latency by 60%. Call `cache.flush()`. You can change the TTL.\n"
        msgs = " ".join(f.message for f in ste_check.compare_texts(original, rewrite)
                        if f.rule == "fidelity-certainty")
        for lost in ("in most cases", "up to", "may"):
            self.assertIn(lost, msgs)

    def test_up_to_without_a_number_is_not_a_qualifier(self) -> None:
        self.assertEqual(ste_check.compare_texts("Sign up to the mailing list.\n", "Join the mailing list.\n"), [])

    def test_dropped_typically(self) -> None:
        findings = ste_check.compare_texts("The job typically takes 10 minutes.\n", "The job takes 10 minutes.\n")
        self.assertEqual([f.rule for f in findings], ["fidelity-certainty"])

    def test_spaced_units(self) -> None:
        original = "The TTL is 300 seconds.\n"
        self.assertEqual([f.rule for f in ste_check.compare_texts(original, "The TTL is 300 ms.\n")],
                         ["fidelity-number"])
        self.assertEqual(ste_check.compare_texts(original, "The TTL is 300 s.\n"), [])
        self.assertEqual(ste_check.compare_texts(original, "The TTL is 300 seconds.\n"), [])

    def test_inline_code_moved_to_fenced_block(self) -> None:
        original = "Send the file to `POST /v2/import`.\n"
        rewrite = "Send the file to this endpoint:\n\n```\nPOST /v2/import\n```\n"
        self.assertEqual(ste_check.compare_texts(original, rewrite), [])


if __name__ == "__main__":
    unittest.main()
