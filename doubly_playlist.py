"""Doubly linked playlist: each node has `next` and `prev`.

Rule to remember: every change to a `next` needs a matching change to a `prev`.
head.prev and tail.next are always None.
"""

from base import PlaylistBase


class DoublyNode:
    __slots__ = ("song", "next", "prev")

    def __init__(self, song):
        self.song = song
        self.next = None
        self.prev = None


class DoublyLinkedPlaylist(PlaylistBase):

    # ------------------------------------------------------------ helpers
    def _find_by_id(self, song_id):
        """Return the node with this ID, or None. Walks head -> tail."""
        node = self.head
        while node is not None:
            if node.song.song_id == song_id:
                return node
            node = node.next
        return None

    def _node_at(self, index):
        """Node at a zero-based index, walking from whichever end is closer."""
        if index <= self.size // 2:
            node = self.head
            for _ in range(index):
                node = node.next
        else:
            node = self.tail
            for _ in range(self.size - 1 - index):
                node = node.prev
        return node

    # ------------------------------------------------------ add / insert
    def insert_song(self, position, song):
        """Insert at position 0..size (inclusive). Rejects bad input without changes."""
        if not self._position_ok(position) or not self._can_accept(song):
            return False

        node = DoublyNode(song)
        if self.size == 0:                          # first song selects itself
            self.head = self.tail = self.current = node
        elif position == 0:                         # new head
            node.next = self.head
            self.head.prev = node                   # old head must point back
            self.head = node
        elif position == self.size:                 # new tail
            node.prev = self.tail
            self.tail.next = node                   # old tail must point forward
            self.tail = node
        else:                                       # middle: four references
            after = self._node_at(position)         # node currently AT that position
            before = after.prev
            node.prev = before
            node.next = after
            before.next = node
            after.prev = node

        self.size += 1
        self._report(f"Inserted {song.title!r} at position {position}")
        return True

    def add_song(self, song):
        """Append to the end (inserting at position `size`)."""
        return self.insert_song(self.size, song)

    # ------------------------------------------------------------ remove
    def remove_song(self, song_id):
        """Remove the song with this ID. The new current is the successor, else the predecessor."""
        if self.size == 0:
            self._report("Cannot remove: playlist is empty")
            return False
        node = self._find_by_id(song_id)
        if node is None:
            self._report(f"Song ID {song_id!r} not found")
            return False

        if node.prev is not None:                   # predecessor skips over node
            node.prev.next = node.next
        else:                                       # removing the head
            self.head = node.next
        if node.next is not None:                   # successor skips back over node
            node.next.prev = node.prev
        else:                                       # removing the tail
            self.tail = node.prev

        if node is self.current:                    # choose the new selection
            self.current = node.next if node.next is not None else node.prev

        node.next = node.prev = None                # detach (after choosing current)
        self.size -= 1
        self._report(f"Removed song ID {song_id!r}")
        return True

    # -------------------------------------------------------- navigation
    def next_song(self):
        """Advance and return the selected song; at the tail, stay and report."""
        if self.current is None:
            self._report("Playlist is empty")
            return None
        if self.current.next is None:
            self._report("End of playlist: there is no next song")
            return self.current.song
        self.current = self.current.next
        return self.current.song

    def previous_song(self):
        """Move back and return the selected song; at the head, stay and report."""
        if self.current is None:
            self._report("Playlist is empty")
            return None
        if self.current.prev is None:
            self._report("Start of playlist: there is no previous song")
            return self.current.song
        self.current = self.current.prev
        return self.current.song

    # -------------------------------------------------------- traversals
    def display_playlist(self):
        """Return the playlist as text, in order. '>' marks the selected song."""
        if self.head is None:
            self._report("Playlist is empty")
            return ""
        text = ""
        node = self.head
        index = 0
        while node is not None:
            s = node.song
            marker = ">" if node is self.current else " "
            text += (f"{marker} {index}. [{s.song_id}] {s.title} - "
                     f"{s.artist} ({s.album}) {s.duration}s\n")
            node = node.next
            index += 1
        return text

    def search_song(self, title):
        """Return every song whose title equals `title`, ignoring letter case."""
        matches = []                                # a list is allowed for search results
        if not isinstance(title, str):
            self._report("Search title must be text")
            return matches
        if self.head is None:
            self._report("Cannot search: playlist is empty")
            return matches
        wanted = title.casefold()
        node = self.head
        while node is not None:
            if node.song.title.casefold() == wanted:
                matches.append(node.song)
            node = node.next
        if not matches:
            self._report(f"No songs titled {title!r}")
        return matches

    def total_duration(self):
        """Sum of all durations in seconds."""
        total = 0
        node = self.head
        while node is not None:
            total += node.song.duration
            node = node.next
        return total

    # ----------------------------------------------------------- reverse
    def reverse_playlist(self):
        """Reverse by swapping every node's `next` and `prev`, then head and tail."""
        node = self.head
        while node is not None:
            old_next = node.next
            node.next = node.prev                   # swap this node's two arrows
            node.prev = old_next
            node = old_next                         # keep walking the ORIGINAL direction
        self.head, self.tail = self.tail, self.head
        self._report("Playlist reversed")
