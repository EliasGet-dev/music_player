"""Bookkeeping shared by all three playlist variants.

Only things that do NOT depend on how the nodes are linked live here.
The linking logic is written separately in each variant.
"""

from song import validate_song


class PlaylistBase:
    def __init__(self, verbose=False):
        self.head = None          # first node
        self.tail = None          # last node
        self.current = None       # selected node
        self.size = 0             # number of songs
        self.verbose = verbose    # print messages as well as storing them
        self.last_message = ""    # most recent report, handy for tests

    def _report(self, message):
        """Store a message and print it if verbose."""
        self.last_message = message
        if self.verbose:
            print(message)

    def is_empty(self):
        return self.size == 0

    def current_song(self):
        """Return the selected song's metadata, or None if the playlist is empty."""
        return None if self.current is None else self.current.song

    def _position_ok(self, position):
        """Valid insert positions are the integers 0..size inclusive."""
        bad = (isinstance(position, bool) or not isinstance(position, int)
               or position < 0 or position > self.size)
        if bad:
            self._report(f"Rejected: position {position!r} out of range 0..{self.size}")
            return False
        return True

    def _can_accept(self, song):
        """Validate the song and check for a duplicate ID. Never modifies the list."""
        problem = validate_song(song)
        if problem is not None:
            self._report(f"Rejected: {problem}")
            return False
        if self._find_by_id(song.song_id) is not None:    # provided by each variant
            self._report(f"Rejected: duplicate song ID {song.song_id!r}")
            return False
        return True
