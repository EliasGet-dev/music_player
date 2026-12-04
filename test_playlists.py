"""Automated tests for the three playlist variants.

Run from the project folder:
    python -m unittest -v

Structure
- check_* functions: verify reference integrity by walking the REAL nodes
  (they never call the playlist's own display/search code).
- CommonTests: a mixin with tests that must pass for every variant.
- TestSingly / TestDoubly / TestCircular: plug a variant into the common tests
  and add tests for behaviour that is specific to that variant.
"""

import faulthandler
import unittest

from song import Song
from singly_playlist import SinglyLinkedPlaylist
from doubly_playlist import DoublyLinkedPlaylist
from circular_playlist import CircularLinkedPlaylist

# If a bug creates an endless loop, stop after 60 s with a traceback
# instead of freezing the terminal.
faulthandler.dump_traceback_later(60, exit=True)


# ====================================================================
# Helpers
# ====================================================================
def make_song(song_id, title=None, duration=100):
    """Build a valid song; the title defaults to 'T<id>'."""
    return Song(song_id, title or f"T{song_id}",
                f"Artist{song_id}", f"Album{song_id}", duration)


def check_empty(pl):
    """An empty playlist has size 0 and head, tail, current all None."""
    assert pl.size == 0
    assert pl.head is None and pl.tail is None and pl.current is None


def check_singly(pl):
    """Chain from head reaches tail after `size` nodes; tail.next is None; current is in the chain."""
    if pl.size == 0:
        return check_empty(pl)
    count, node, last, seen_current = 0, pl.head, None, False
    while node is not None:
        count += 1
        assert count <= pl.size, "more nodes than size (cycle or wrong size)"
        seen_current = seen_current or node is pl.current
        last, node = node, node.next
    assert count == pl.size
    assert last is pl.tail
    assert pl.tail.next is None
    assert seen_current


def check_doubly(pl):
    """Everything check_singly checks, plus: head.prev is None and every back link mirrors a forward link."""
    check_singly(pl)
    if pl.size == 0:
        return
    assert pl.head.prev is None
    node = pl.head
    while node.next is not None:
        assert node.next.prev is node, "forward/backward links disagree"
        node = node.next
    count, node = 0, pl.tail                        # walk backward from the tail
    while node is not None:
        count += 1
        assert count <= pl.size
        node = node.prev
    assert count == pl.size


def check_circular(pl):
    """tail.next is head; going round visits `size` nodes and returns to head, never earlier."""
    if pl.size == 0:
        return check_empty(pl)
    node, seen_current = pl.head, False
    for step in range(pl.size):
        if step > 0:
            assert node is not pl.head, "circle closes too early"
        seen_current = seen_current or node is pl.current
        if step == pl.size - 1:
            assert node is pl.tail
        node = node.next
    assert node is pl.head, "after `size` steps we must be back at head"
    assert pl.tail.next is pl.head
    assert seen_current


# ====================================================================
# Tests that every variant must pass
# ====================================================================
class CommonTests:
    """Subclasses supply: make_playlist(), check(pl) and order(pl)."""

    def fill(self, *ids):
        """Playlist containing songs with these IDs, appended in order."""
        pl = self.make_playlist()
        for i in ids:
            pl.add_song(make_song(i))
        return pl

    # ---------------------------------------------------- empty / single
    def test_empty_playlist(self):
        pl = self.make_playlist()
        self.check(pl)
        self.assertIsNone(pl.current_song())
        self.assertIsNone(pl.next_song())
        self.assertEqual(pl.total_duration(), 0)
        self.assertEqual(pl.search_song("x"), [])
        self.assertEqual(pl.display_playlist(), "")
        self.assertFalse(pl.remove_song(1))
        pl.reverse_playlist()
        self.check(pl)

    def test_first_insert_selects(self):
        pl = self.make_playlist()
        pl.add_song(make_song(1))
        self.assertIs(pl.head, pl.tail)
        self.assertIs(pl.head, pl.current)
        self.check(pl)

    def test_insert_into_empty_at_zero(self):
        pl = self.make_playlist()
        self.assertTrue(pl.insert_song(0, make_song(1)))
        self.assertEqual(pl.current_song().song_id, 1)
        self.check(pl)

    def test_insert_single_node_head_and_tail(self):
        pl = self.fill(5)
        self.assertTrue(pl.insert_song(0, make_song(4)))
        self.assertTrue(pl.insert_song(2, make_song(6)))
        self.assertEqual(self.order(pl), [4, 5, 6])
        self.assertEqual(pl.current_song().song_id, 5)
        self.check(pl)

    # ------------------------------------------------------ insert / add
    def test_add_appends(self):
        pl = self.fill(1, 2, 3)
        self.assertEqual(self.order(pl), [1, 2, 3])
        self.assertEqual(pl.tail.song.song_id, 3)
        self.check(pl)

    def test_insert_head_middle_tail(self):
        pl = self.fill(1, 3)
        self.assertTrue(pl.insert_song(1, make_song(2)))    # middle
        self.assertTrue(pl.insert_song(0, make_song(0)))    # head
        self.assertTrue(pl.insert_song(4, make_song(4)))    # tail (position == size)
        self.assertEqual(self.order(pl), [0, 1, 2, 3, 4])
        self.assertEqual(pl.current_song().song_id, 1)      # selection preserved
        self.check(pl)

    def test_rejections_do_not_modify(self):
        pl = self.fill(1)
        bad_songs = [
            make_song(1),                           # duplicate ID
            Song(2, "t", "a", "b", 0),              # duration 0
            Song(3, "t", "a", "b", -5),             # negative
            Song(4, "t", "a", "b", 3.5),            # not an integer
            Song(5, "t", "a", "b", True),           # bool is not a real int
            Song(6, "t", "a", "b", "10"),           # text
            Song(7, "", "a", "b", 10),              # empty title
            "not a song",
            None,
        ]
        for song in bad_songs:
            self.assertFalse(pl.add_song(song))
            self.assertTrue(pl.last_message.startswith("Rejected"))
        for position in (-1, 2, 99, "1", None, 1.0, True):
            self.assertFalse(pl.insert_song(position, make_song(9)))
        self.assertEqual(self.order(pl), [1])
        self.assertEqual(pl.size, 1)
        self.check(pl)

    def test_duplicate_titles_allowed_duplicate_ids_rejected(self):
        pl = self.make_playlist()
        self.assertTrue(pl.add_song(make_song(1, "Same")))
        self.assertTrue(pl.add_song(make_song(2, "Same")))
        self.assertFalse(pl.add_song(make_song(2, "Other")))
        self.assertEqual(self.order(pl), [1, 2])

    def test_string_ids(self):
        pl = self.make_playlist()
        self.assertTrue(pl.add_song(Song("a1", "T", "A", "B", 10)))
        self.assertFalse(pl.add_song(Song("a1", "U", "A", "B", 10)))
        self.assertTrue(pl.add_song(Song(1, "V", "A", "B", 10)))    # 1 and "a1" differ

    # ------------------------------------------------------------ remove
    def test_remove_head_middle_tail(self):
        pl = self.fill(1, 2, 3, 4, 5)
        self.assertTrue(pl.remove_song(1))                  # head
        self.check(pl)
        self.assertEqual(self.order(pl), [2, 3, 4, 5])
        self.assertTrue(pl.remove_song(3))                  # middle
        self.check(pl)
        self.assertEqual(self.order(pl), [2, 4, 5])
        self.assertTrue(pl.remove_song(5))                  # tail
        self.check(pl)
        self.assertEqual(self.order(pl), [2, 4])
        self.assertEqual(pl.tail.song.song_id, 4)
        self.assertEqual(pl.size, 2)

    def test_remove_only_node_clears_everything(self):
        pl = self.fill(1)
        self.assertTrue(pl.remove_song(1))
        check_empty(pl)
        self.assertIsNone(pl.current_song())

    def test_remove_missing(self):
        pl = self.fill(1, 2)
        self.assertFalse(pl.remove_song(99))
        self.assertIn("not found", pl.last_message)
        self.assertEqual(self.order(pl), [1, 2])
        self.check(pl)

    def test_remove_non_current_keeps_selection(self):
        pl = self.fill(1, 2, 3)
        pl.next_song()                                      # current = 2
        pl.remove_song(1)
        self.assertEqual(pl.current_song().song_id, 2)
        self.check(pl)

    def test_remove_current_selects_successor(self):
        pl = self.fill(1, 2, 3)
        pl.next_song()                                      # current = 2
        pl.remove_song(2)
        self.assertEqual(pl.current_song().song_id, 3)
        self.check(pl)

        pl2 = self.fill(1, 2, 3)                            # current = 1 (the head)
        pl2.remove_song(1)
        self.assertEqual(pl2.current_song().song_id, 2)
        self.check(pl2)

    # ------------------------------------------- search / duration / display
    def test_search_ignores_case_and_returns_all(self):
        pl = self.make_playlist()
        pl.add_song(make_song(1, "Echo"))
        pl.add_song(make_song(2, "echo"))
        pl.add_song(make_song(3, "Other"))
        self.assertEqual([s.song_id for s in pl.search_song("ECHO")], [1, 2])
        self.assertEqual(pl.search_song("missing"), [])
        self.assertIn("No songs", pl.last_message)

    def test_total_duration(self):
        pl = self.make_playlist()
        pl.add_song(make_song(1, duration=180))
        pl.add_song(make_song(2, duration=240))
        pl.add_song(make_song(3, duration=200))
        self.assertEqual(pl.total_duration(), 620)

    def test_display_lists_every_song_once_in_order(self):
        pl = self.fill(1, 2, 3)
        text = pl.display_playlist()
        self.assertEqual(text.count("\n"), 3)
        self.assertLess(text.index("T1"), text.index("T2"))
        self.assertLess(text.index("T2"), text.index("T3"))
        self.assertTrue(text.splitlines()[0].startswith(">"))   # current is the first song

    def test_current_song_metadata(self):
        pl = self.fill(7)
        song = pl.current_song()
        self.assertEqual((song.song_id, song.title, song.artist, song.album, song.duration),
                         (7, "T7", "Artist7", "Album7", 100))

    # ----------------------------------------------------------- reverse
    def test_reverse_sizes(self):
        for n in (0, 1, 2, 3, 6):
            pl = self.fill(*range(1, n + 1))
            pl.reverse_playlist()
            self.check(pl)
            self.assertEqual(self.order(pl), list(range(n, 0, -1)))

    def test_reverse_keeps_current(self):
        pl = self.fill(1, 2, 3)
        pl.next_song()                                      # current = 2
        pl.reverse_playlist()
        self.assertEqual(self.order(pl), [3, 2, 1])
        self.assertEqual(pl.current_song().song_id, 2)
        self.check(pl)

    def test_reverse_twice_restores(self):
        pl = self.fill(1, 2, 3, 4)
        pl.reverse_playlist()
        pl.reverse_playlist()
        self.assertEqual(self.order(pl), [1, 2, 3, 4])
        self.check(pl)

    def test_modify_after_reverse(self):
        pl = self.fill(1, 2, 3)
        pl.reverse_playlist()
        pl.add_song(make_song(4))
        pl.insert_song(0, make_song(0))
        pl.remove_song(2)
        self.assertEqual(self.order(pl), [0, 3, 1, 4])
        self.check(pl)

    # ----------------------------------------- specification example (Section 7)
    def test_spec_example_delete_and_reverse(self):
        pl = self.make_playlist()
        for song_id, duration in ((1, 180), (2, 240), (3, 200)):
            pl.add_song(Song(song_id, "ABC"[song_id - 1], "Art", "Alb", duration))
        self.assertEqual(pl.total_duration(), 620)

        pl.next_song()
        self.assertEqual(pl.current_song().title, "B")
        pl.remove_song(2)
        self.assertEqual(self.order(pl), [1, 3])
        self.assertEqual(pl.current_song().title, "C")
        self.assertEqual(pl.total_duration(), 380)

        pl.reverse_playlist()
        self.assertEqual(self.order(pl), [3, 1])
        self.assertEqual(pl.current_song().title, "C")
        self.check(pl)


# ====================================================================
# Singly linked
# ====================================================================
class TestSingly(CommonTests, unittest.TestCase):
    def make_playlist(self):
        return SinglyLinkedPlaylist()

    def check(self, pl):
        check_singly(pl)

    def order(self, pl):
        """Song IDs from head to tail, read straight from the nodes."""
        ids, node = [], pl.head
        while node is not None:
            ids.append(node.song.song_id)
            node = node.next
        return ids

    def test_end_boundary_leaves_current_unchanged(self):
        pl = self.fill(1, 2)
        pl.next_song()
        self.assertEqual(pl.next_song().song_id, 2)         # still the last song
        self.assertEqual(pl.current_song().song_id, 2)
        self.assertIn("End", pl.last_message)
        self.assertIsNone(pl.tail.next)

    def test_forward_navigation_example(self):
        pl = self.fill(1, 2, 3)
        self.assertEqual([pl.next_song().song_id, pl.next_song().song_id], [2, 3])

    def test_remove_current_tail_selects_predecessor(self):
        pl = self.fill(1, 2, 3)
        pl.next_song()
        pl.next_song()                                      # current = 3 (tail)
        pl.remove_song(3)
        self.assertEqual(pl.current_song().song_id, 2)
        self.check(pl)

    def test_no_previous_song_in_singly(self):
        self.assertFalse(hasattr(SinglyLinkedPlaylist, "previous_song"))


# ====================================================================
# Doubly linked
# ====================================================================
class TestDoubly(CommonTests, unittest.TestCase):
    def make_playlist(self):
        return DoublyLinkedPlaylist()

    def check(self, pl):
        check_doubly(pl)

    def order(self, pl):
        """Song IDs head to tail; also proves the backward walk is the exact mirror."""
        forward, node = [], pl.head
        while node is not None:
            forward.append(node.song.song_id)
            node = node.next
        backward, node = [], pl.tail
        while node is not None:
            backward.append(node.song.song_id)
            node = node.prev
        assert forward == backward[::-1], "backward walk is not the mirror of the forward walk"
        return forward

    def test_next_then_previous(self):
        pl = self.fill(1, 2, 3)
        pl.next_song()
        self.assertEqual(pl.next_song().song_id, 3)
        self.assertEqual(pl.previous_song().song_id, 2)

    def test_boundaries_leave_current_unchanged(self):
        pl = self.fill(1, 2)
        self.assertEqual(pl.previous_song().song_id, 1)     # already at the head
        self.assertIn("Start", pl.last_message)
        pl.next_song()
        self.assertEqual(pl.next_song().song_id, 2)         # already at the tail
        self.assertIn("End", pl.last_message)
        self.assertEqual(pl.current_song().song_id, 2)

    def test_previous_on_empty(self):
        pl = self.make_playlist()
        self.assertIsNone(pl.previous_song())
        self.assertIn("empty", pl.last_message)

    def test_end_links_are_none(self):
        pl = self.fill(1, 2, 3)
        self.assertIsNone(pl.head.prev)
        self.assertIsNone(pl.tail.next)

    def test_remove_current_tail_selects_predecessor(self):
        pl = self.fill(1, 2, 3)
        pl.next_song()
        pl.next_song()                                      # current = 3 (tail)
        pl.remove_song(3)
        self.assertEqual(pl.current_song().song_id, 2)
        self.check(pl)

    def test_insert_middle_from_both_halves(self):
        pl = self.fill(0, 2, 4, 6, 8)
        pl.insert_song(1, make_song(1))                     # near the head
        pl.insert_song(3, make_song(3))
        pl.insert_song(5, make_song(5))                     # near the tail
        self.assertEqual(self.order(pl), [0, 1, 2, 3, 4, 5, 6, 8])
        self.check(pl)

    def test_reverse_swaps_prev_links_and_previous_works(self):
        pl = self.fill(1, 2, 3)
        pl.reverse_playlist()
        self.assertIsNone(pl.head.prev)
        self.assertIsNone(pl.tail.next)
        self.assertEqual(pl.current_song().song_id, 1)      # node 1 is now the tail
        self.assertEqual(pl.previous_song().song_id, 2)
        self.assertEqual(pl.previous_song().song_id, 3)
        self.assertEqual(pl.previous_song().song_id, 3)     # head boundary: unchanged


# ====================================================================
# Circular singly linked
# ====================================================================
class TestCircular(CommonTests, unittest.TestCase):
    def make_playlist(self):
        return CircularLinkedPlaylist()

    def check(self, pl):
        check_circular(pl)

    def order(self, pl):
        """Song IDs from head, visiting exactly `size` nodes."""
        ids, node = [], pl.head
        for _ in range(pl.size):
            ids.append(node.song.song_id)
            node = node.next
        return ids

    def test_wraps_from_tail_to_head(self):
        pl = self.fill(1, 2, 3)
        pl.next_song()
        pl.next_song()                                      # current = 3 (tail)
        self.assertEqual(pl.next_song().song_id, 1)

    def test_traversal_terminates_and_visits_each_once(self):
        pl = self.fill(1, 2, 3)
        visited, node = [], pl.head
        for _ in range(pl.size + 5):                        # generous bound
            visited.append(node)
            node = node.next
            if node is pl.head:
                break
        self.assertEqual(len(visited), 3)                   # stopped after exactly 3
        self.assertEqual(len({id(n) for n in visited}), 3)  # all different nodes
        self.assertEqual(pl.display_playlist().count("\n"), 3)
        self.assertEqual(pl.total_duration(), 300)          # nothing counted twice
        self.assertEqual(len(pl.search_song("T2")), 1)

    def test_single_node_points_to_itself(self):
        pl = self.fill(1)
        self.assertIs(pl.head.next, pl.head)
        self.assertEqual(pl.next_song().song_id, 1)
        pl.remove_song(1)
        self.check(pl)

    def test_tail_points_to_head_after_every_operation(self):
        pl = self.fill(1, 2, 3)
        pl.insert_song(0, make_song(0))
        self.assertIs(pl.tail.next, pl.head)
        pl.insert_song(4, make_song(4))
        self.assertIs(pl.tail.next, pl.head)
        pl.remove_song(0)
        self.assertIs(pl.tail.next, pl.head)
        pl.remove_song(4)
        self.assertIs(pl.tail.next, pl.head)
        pl.reverse_playlist()
        self.assertIs(pl.tail.next, pl.head)

    def test_remove_current_tail_selects_circular_successor(self):
        pl = self.fill(1, 2, 3)
        pl.next_song()
        pl.next_song()                                      # current = 3 (tail)
        pl.remove_song(3)
        self.assertEqual(pl.current_song().song_id, 1)      # wraps to the head
        self.check(pl)

    def test_remove_head_when_two_nodes(self):
        pl = self.fill(1, 2)
        pl.remove_song(1)
        self.assertIs(pl.head.next, pl.head)
        self.check(pl)

    def test_reverse_keeps_circle_closed_and_navigation_wraps(self):
        pl = self.fill(1, 2, 3)
        pl.reverse_playlist()
        self.assertIs(pl.tail.next, pl.head)
        pl.next_song()
        pl.next_song()
        pl.next_song()                                      # three steps round a 3-song circle
        self.assertEqual(pl.current_song().song_id, 1)


if __name__ == "__main__":
    unittest.main()
