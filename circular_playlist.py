"""Circular singly linked playlist: tail.next is head whenever the list is non-empty.

Nothing is ever None inside the circle, so every traversal counts `size` nodes
instead of waiting for None (which would loop forever).
"""

from base import PlaylistBase


class CircularNode:
    __slots__ = ("song", "next")

    def __init__(self, song):
        self.song = song
        self.next = None


class CircularLinkedPlaylist(PlaylistBase):

    # ------------------------------------------------------------ helpers
    def _find_by_id(self, song_id):
        """Return the node with this ID, or None. Visits each node at most once."""
        node = self.head
        for _ in range(self.size):                  # empty list: body never runs
            if node.song.song_id == song_id:
                return node
            node = node.next
        return None

    def _node_at(self, index):
        """Return the node at a zero-based index (caller guarantees 0 <= index < size)."""
        node = self.head
        for _ in range(index):
            node = node.next
        return node

    # ------------------------------------------------------ add / insert
    def insert_song(self, position, song):
        """Insert at position 0..size (inclusive). Rejects bad input without changes."""
        if not self._position_ok(position) or not self._can_accept(song):
            return False

        node = CircularNode(song)
        if self.size == 0:                          # a one-node circle points at itself
            node.next = node
            self.head = self.tail = self.current = node
        elif position == 0:                         # new head
            node.next = self.head
            self.tail.next = node                   # keep the circle closed
            self.head = node
        elif position == self.size:                 # new tail
            node.next = self.head
            self.tail.next = node
            self.tail = node
        else:                                       # middle: same as a singly list
            before = self._node_at(position - 1)
            node.next = before.next
            before.next = node

        self.size += 1
        self._report(f"Inserted {song.title!r} at position {position}")
        return True

    def add_song(self, song):
        """Append to the end (inserting at position `size`)."""
        return self.insert_song(self.size, song)

    # ------------------------------------------------------------ remove
    def remove_song(self, song_id):
        """Remove the song with this ID. The new current is the circular successor."""
        if self.size == 0:
            self._report("Cannot remove: playlist is empty")
            return False

        before = self.tail                          # the head's predecessor is the tail
        node = self.head
        steps = 0
        while steps < self.size and node.song.song_id != song_id:
            before = node
            node = node.next
            steps += 1
        if steps == self.size:                      # went all the way round: not found
            self._report(f"Song ID {song_id!r} not found")
            return False

        if self.size == 1:                          # only node: clear everything
            self.head = self.tail = self.current = None
        else:
            before.next = node.next                 # bypass node (head, middle or tail)
            if node is self.current:
                self.current = node.next            # circular successor
            if node is self.head:
                self.head = node.next
            if node is self.tail:
                self.tail = before

        node.next = None                            # detach (also breaks a one-node self-loop)
        self.size -= 1
        self._report(f"Removed song ID {song_id!r}")
        return True

    # -------------------------------------------------------- navigation
    def next_song(self):
        """Advance and return the selected song; from the tail this wraps to the head."""
        if self.current is None:
            self._report("Playlist is empty")
            return None
        self.current = self.current.next
        return self.current.song

    # -------------------------------------------------------- traversals
    def display_playlist(self):
        """Return the playlist as text, in order. '>' marks the selected song."""
        if self.size == 0:
            self._report("Playlist is empty")
            return ""
        text = ""
        node = self.head
        for index in range(self.size):
            s = node.song
            marker = ">" if node is self.current else " "
            text += (f"{marker} {index}. [{s.song_id}] {s.title} - "
                     f"{s.artist} ({s.album}) {s.duration}s\n")
            node = node.next
        return text

    def search_song(self, title):
        """Return every song whose title equals `title`, ignoring letter case."""
        matches = []                                # a list is allowed for search results
        if not isinstance(title, str):
            self._report("Search title must be text")
            return matches
        if self.size == 0:
            self._report("Cannot search: playlist is empty")
            return matches
        wanted = title.casefold()
        node = self.head
        for _ in range(self.size):
            if node.song.title.casefold() == wanted:
                matches.append(node.song)
            node = node.next
        if not matches:
            self._report(f"No songs titled {title!r}")
        return matches

    def total_duration(self):
        """Sum of all durations in seconds (each node counted exactly once)."""
        total = 0
        node = self.head
        for _ in range(self.size):
            total += node.song.duration
            node = node.next
        return total

    # ----------------------------------------------------------- reverse
    def reverse_playlist(self):
        """Reverse by flipping every `next` arrow for exactly `size` nodes.

        `before` starts at the old tail, which repairs the wrap-around link
        automatically, so the circle stays closed.
        """
        before = self.tail
        node = self.head
        for _ in range(self.size):
            after = node.next
            node.next = before
            before = node
            node = after
        self.head, self.tail = self.tail, self.head
        self._report("Playlist reversed")
