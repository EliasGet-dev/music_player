"""Demonstration of the specification example for all three playlist variants.

Run:  python demo.py
"""

from song import Song
from singly_playlist import SinglyLinkedPlaylist
from doubly_playlist import DoublyLinkedPlaylist
from circular_playlist import CircularLinkedPlaylist


def make_songs():
    """Sample songs A (180 s), B (240 s) and C (200 s) with distinct IDs."""
    a = Song(1, "A", "Artist A", "Album A", 180)
    b = Song(2, "B", "Artist B", "Album B", 240)
    c = Song(3, "C", "Artist C", "Album C", 200)
    return a, b, c


def fill(playlist):
    """Append A, B, C in that order and return them."""
    a, b, c = make_songs()
    playlist.add_song(a)
    playlist.add_song(b)
    playlist.add_song(c)
    return a, b, c


def show(playlist, label):
    print(f"--- {label} ---")
    print(playlist.display_playlist(), end="")
    print(f"current: {playlist.current_song().title}   "
          f"total: {playlist.total_duration()}s\n")


def delete_and_reverse(playlist):
    """With B selected, delete B, then reverse. Checks the numbers from the spec."""
    a, b, c = fill(playlist)
    assert playlist.total_duration() == 620

    playlist.next_song()                    # A -> B is now selected
    playlist.remove_song(b.song_id)
    show(playlist, "after deleting B")      # order A, C | current C | 380 s
    assert playlist.total_duration() == 380
    assert playlist.current_song().title == "C"

    playlist.reverse_playlist()
    show(playlist, "after reverse")         # order C, A | current C
    assert playlist.current_song().title == "C"


if __name__ == "__main__":
    print("===== SINGLY: navigation =====")
    singly = SinglyLinkedPlaylist(verbose=True)
    fill(singly)
    singly.next_song()
    singly.next_song()                      # now on C
    singly.next_song()                      # boundary is reported, C stays selected
    print("current:", singly.current_song().title, "\n")

    print("===== DOUBLY: navigation =====")
    doubly = DoublyLinkedPlaylist(verbose=True)
    fill(doubly)
    doubly.next_song()
    doubly.next_song()                      # now on C
    doubly.previous_song()                  # back to B
    print("current:", doubly.current_song().title, "\n")

    print("===== CIRCULAR: navigation =====")
    circular = CircularLinkedPlaylist(verbose=True)
    fill(circular)
    circular.next_song()
    circular.next_song()                    # now on C
    circular.next_song()                    # wraps around to A
    print("current:", circular.current_song().title, "\n")

    for name, variant in (("SINGLY", SinglyLinkedPlaylist),
                          ("DOUBLY", DoublyLinkedPlaylist),
                          ("CIRCULAR", CircularLinkedPlaylist)):
        print(f"===== {name}: delete B, then reverse =====")
        delete_and_reverse(variant(verbose=True))
