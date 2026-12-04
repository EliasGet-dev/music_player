# Music Playler Project

Data Structures and Algorithms mini-project. A music playler built on
three linked-list structures implemented from scratch in Python: a singly
linked list, a doubly linked list and a circular singly linked list. Each
playlist stores song metadata and simulates navigation by moving a `current`
reference. There is no audio playback, graphical interface, database or
external API as it was explicitly stated on the project overview.

**Name:** Elias Getachew 
**ID:** UGR/1737/17
**Section:** 01

## Requirements

- Python 3.8 or newer
- No third-party packages

## How to run

Open a terminal **inside this folder**, then run:

    python demo.py
    python -m unittest -v

`demo.py` reproduces the example from the project specification for all three
variants. The test run should finish with `Ran 87 tests ... OK`.

## Project structure

| File | Purpose |
|---|---|
| `song.py` | `Song` data model and `validate_song` |
| `base.py` | Bookkeeping shared by all variants (reporting, validation, current song) |
| `singly_playlist.py` | Singly linked playlist |
| `doubly_playlist.py` | Doubly linked playlist |
| `circular_playlist.py` | Circular singly linked playlist |
| `demo.py` | Demonstration of the specification example |
| `test_playlists.py` | Automated tests |
| `docs/` | Project report |

## Operations

All operations are implemented in all three variants, except `previous_song`,
which exists only in the doubly linked playlist.

| Method | What it does |
|---|---|
| `add_song(song)` | Append a song to the end |
| `insert_song(position, song)` | Insert at a zero-based position from 0 to the current size, inclusive |
| `remove_song(song_id)` | Remove the song with this ID |
| `search_song(title)` | Return all songs with this title, ignoring letter case |
| `current_song()` | Return the selected song, or `None` if the playlist is empty |
| `next_song()` | Advance the selection and return the selected song |
| `previous_song()` | Move the selection back (doubly linked only) |
| `display_playlist()` | Return every song in playlist order using linked traversal |
| `total_duration()` | Return the combined duration in seconds |
| `reverse_playlist()` | Reverse the playlist by rearranging node references |

## Quick example

    from song import Song
    from doubly_playlist import DoublyLinkedPlaylist

    playlist = DoublyLinkedPlaylist(verbose=True)
    playlist.add_song(Song(1, "A", "Artist A", "Album A", 180))
    playlist.add_song(Song(2, "B", "Artist B", "Album B", 240))
    playlist.add_song(Song(3, "C", "Artist C", "Album C", 200))

    playlist.next_song()                    # B is now selected
    print(playlist.total_duration())        # 620
    print(playlist.display_playlist())      # '>' marks the selected song

## Design decisions

- **Validation:** `validate_song` is separate from the `Song` class, so a
  playlist can receive an invalid song and reject it without being modified.
  Duplicate IDs, durations that are not positive integers (booleans are also
  refused) and out-of-range positions are all rejected with no change.
- **Reporting:** operations return `True`/`False` (or the song). A message is
  stored in `last_message` and printed when `verbose=True`.
- **Boundaries:** at the end (or start) of a linear playlist, `next_song` and
  `previous_song` leave `current` unchanged, report the boundary and return
  the current song.
- **Selection:** the first insertion selects the new song. Later insertions
  and reversal keep the selection. Removing the current song selects its
  successor, otherwise its predecessor (the circular successor in the circular
  list). Removing the only song clears the selection.
- **Search:** a whole-title match ignoring case; all matches are returned.
- **IDs:** compared with `==`, so `1` and `"1"` are different IDs. Duplicate
  detection is a linear scan because dictionaries and sets are not allowed,
  which makes add and insert O(n) in the worst case.
- **Restrictions:** the engine uses no built-in list, dict, set or deque. A
  Python list is used only to return search results.
- **Circular list:** every traversal counts `size` nodes instead of waiting
  for `None`, so it always terminates and visits each node exactly once.

## Testing

The suite contains 87 tests: 23 shared tests that run against all three
variants, plus variant-specific tests (4 singly, 7 doubly, 7 circular). After
every modification, an integrity check walks the real nodes and verifies
`head`, `tail`, `current` and `size`; the singly tail ends in `None`; the
doubly forward and backward links mirror each other; and the circular tail
points back to the head. The tests cover empty and single-node playlists,
insertion and deletion at the head, middle and tail, every rejection case,
boundary behaviour, reversal, and the example from the specification.

## Report

The `docs/` folder contains the project report: design diagrams, complexity
analysis with assumptions, per-node memory overhead, test outcomes, and a
comparison of the three variants.