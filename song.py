"""Song data model and validation.

A Song is only a plain data holder. Validation is a separate function so that
a playlist can be handed an invalid song and reject it without being modified.
"""


class Song:
    """One track: unique ID, title, artist, album and duration in seconds."""

    def __init__(self, song_id, title, artist, album, duration):
        self.song_id = song_id
        self.title = title
        self.artist = artist
        self.album = album
        self.duration = duration

    def __repr__(self):
        return (f"Song({self.song_id!r}, {self.title!r}, "
                f"{self.artist!r}, {self.album!r}, {self.duration}s)")


def _is_real_int(value):
    """True for ints, but not for bools (in Python, True is an int equal to 1)."""
    return isinstance(value, int) and not isinstance(value, bool)


def _is_text(value):
    """True for a string that contains something other than spaces."""
    return isinstance(value, str) and value.strip() != ""


def validate_song(song):
    """Return None if the song is valid, otherwise a message saying what is wrong."""
    if not isinstance(song, Song):
        return "not a Song object"
    if not (_is_real_int(song.song_id) or _is_text(song.song_id)):
        return "song ID must be an integer or a non-empty string"
    if not _is_text(song.title):
        return "title must be a non-empty string"
    if not _is_text(song.artist):
        return "artist must be a non-empty string"
    if not _is_text(song.album):
        return "album must be a non-empty string"
    if not _is_real_int(song.duration) or song.duration <= 0:
        return "duration must be a positive integer (seconds)"
    return None
