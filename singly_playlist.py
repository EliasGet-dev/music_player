"""Singly linked playlist: each node has `next`; the last node's next is None."""

from base import PlaylistBase


class SinglyNode:
    __slots__ = ("song", "next")      # no per-object dict: smaller nodes

    def __init__(self, song):
        self.song = song
        self.next = None


class SinglyLinkedPlaylist(PlaylistBase):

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

        node = SinglyNode(song)
        if self.size == 0:                          # first song selects itself
            self.head = self.tail = self.current = node
        elif position == 0:                         # new head
            node.next = self.head
            self.head = node
        elif position == self.size:                 # new tail
            self.tail.next = node
            self.tail = node
        else:                                       # middle: ORDER MATTERS
            before = self._node_at(position - 1)
            node.next = before.next                 # 1) new node takes over the rest
            before.next = node                      # 2) predecessor points to it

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

        before = None                               # trails one node behind `node`
        node = self.head
        while node is not None and node.song.song_id != song_id:
            before = node
            node = node.next
        if node is None:
            self._report(f"Song ID {song_id!r} not found")
            return False

        if before is None:                          # removing the head
            self.head = node.next
        else:                                       # head/middle/tail: bypass the node
            before.next = node.next
        if node is self.tail:                       # removed the last node
            self.tail = before                      # None if it was the only node
        if node is self.current:                    # choose the new selection
            self.current = node.next if node.next is not None else before

        node.next = None                            # detach (after we used node.next above)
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
        """Reverse by flipping every `next` arrow. Songs are not moved or copied."""
        before = None
        node = self.head
        while node is not None:
            after = node.next                       # save the rest BEFORE breaking the link
            node.next = before                      # flip the arrow
            before = node                           # advance both pointers
            node = after
        self.head, self.tail = self.tail, self.head
        self._report("Playlist reversed")
