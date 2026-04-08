"""
A Sudoku board holds a matrix of tiles.
Each row and column and also sub-blocks
are treated as a group, each group must contain
exactly one occurrence of each of the symbol choices.
"""

import enum
from typing import Sequence, List, Set

from sudoku_config import CHOICES, UNKNOWN, SIZE
from sudoku_config import NROWS, NCOLS


class Event:
    """Abstract base class of all events, both for MVC
    and for other purposes.
    """

    @staticmethod
    def do_something() -> None:
        """
        dummy method
        """
        print("is doing something.")

    @staticmethod
    def do_some() -> None:
        """
        dummy method
        """
        print("is doing something.")


class Listener:
    """
    Listeners (base class)

    Abstract base class for listeners.
    Subclass this to make the notification do
    something useful.
    """

    def __init__(self):
        """Default constructor for simple listeners without state"""

    def notify(self, event: Event) -> None:
        """The 'notify' method of the base class must be
        overridden in concrete classes.
        """
        raise NotImplementedError("You must override Listener.notify")

    @staticmethod
    def do_something() -> None:
        """
        dummy method
        """
        print("is doing something.")


class EventKind(enum.Enum):
    """
    Events and listeners for Tile objects
    """
    TILECHANGED = 1
    TILEGUESSED = 2


class TileEvent(Event):
    """Abstract base class for things that happen
    to tile(s). We always indicate the tile. Concrete
    subclasses indicate the nature of the event.
    """

    def __init__(self, tile: 'Tile', kind: EventKind):
        """
        The __init__ method initializes an instance
        of the Event class with a Tile instance and an EventKind enumeration.
        """
        self.tile = tile
        self.kind = kind

    def __str__(self) -> str:
        """Printed representation includes name of concrete subclass"""
        return f"{repr(self.tile)}"


class TileListener(Listener):
    """
    This is the TileListener subclass of the abstract class Listener.
    It has the "notify" method which takes a TileEvent as an argument.
    """

    def notify(self, event: TileEvent) -> None:
        """
        The method raises an error if it is not overridden in a subclass.
        """
        raise NotImplementedError("TileListener subclass needs to override notify(TileEvent)")


class Listenable:
    """Objects to which listeners (like a view component) can be attached"""

    def __init__(self):
        """
        Initializes an empty list for listeners.
        """
        self.listeners = []

    def add_listener(self, listener: Listener) -> None:
        """
        Adds a listener to the list of listeners.
        """
        self.listeners.append(listener)

    def notify_all(self, event: Event) -> None:
        """
        Notifies all listeners of an event.
        """
        for listener in self.listeners:
            listener.notify(event)


class Tile(Listenable):
    """One tile on the Sudoku grid.
    Public attributes (read-only): value, which will be either
    UNKNOWN or an element of CHOICES; candidates, which will
    be a set drawn from CHOICES.  If value is an element of
    CHOICES,then candidates will be the singleton containing
    value.  If candidates is empty, then no tile value can
    be consistent with other tile values in the grid.
    value is a public read-only attribute; change it
    only through the access method set_value or indirectly
    through method remove_candidates.
    """

    def __init__(self, row: int, col: int, value: int = UNKNOWN):
        super().__init__()
        self.value = None
        self.candidates = None
        assert value == UNKNOWN or value in CHOICES
        self.row = row
        self.col = col
        self.set_value(value)

    def set_value(self, value: str) -> None:
        """
        Set the value of the tile.
        :param value: The value either a number of unknown.
        """
        if value == UNKNOWN:
            self.value = UNKNOWN
            self.candidates = set(CHOICES)
        else:
            self.value = int(value)
            self.candidates = {int(value)}
        self.notify_all(TileEvent(self, EventKind.TILECHANGED))

    def __str__(self) -> str:
        """
        Print Tile!
        :return: A string representation of the object
        """
        return f"{self.value}"

    def __repr__(self) -> str:
        """
        Repr the Tile!
        :return: A string representation of Tile.
        """
        return f"Tile({self.row}, {self.col}, '{self.value}')"

    def __hash__(self) -> int:
        """Hash on position only (not value)
        to identify the tile with certainty.
        """
        return hash((self.row, self.col))

    def could_be(self, value: str) -> bool:
        """True iff value is a candidate value for this tile"""
        return value in self.candidates

    def remove_candidates(self, occupied_values: Set[int]) -> bool:
        """The used values cannot be a value of this unknown tile.
        We remove those possibilities from the list of candidates.
        If there is exactly one candidate left, we set the
        value of the tile.
        """
        made_change = False
        for val in occupied_values:
            if val in self.candidates:
                self.candidates.remove(val)
                made_change = True
        if len(self.candidates) == 1:
            self.set_value(self.candidates.pop())
        return made_change


class Board:
    """Board class
    A board has a matrix of tiles
    """

    def __init__(self):
        """The empty board"""
        # Row/Column structure: Each row contains columns
        self.tiles: List[List[Tile]] = []
        for row in range(NROWS):
            cols = []
            for col in range(NCOLS):
                cols.append(Tile(row, col))
            self.tiles.append(cols)

        # create an alias for each group for easy access.
        self.groups: List[List[Tile]] = []

        # adding rows to groups
        for row in self.tiles:
            self.groups.append(row)

        # adding columns to groups
        for i in range(NROWS):
            arr = []
            for j in range(NCOLS):
                arr.append(self.tiles[j][i])
            self.groups.append(arr)

        # adding blocks to groups
        for block_row in range(SIZE):
            for block_col in range(SIZE):
                group = []
                for row in range(SIZE):
                    for col in range(SIZE):
                        row_addr = (SIZE * block_row) + row
                        col_addr = (SIZE * block_col) + col
                        group.append(self.tiles[row_addr][col_addr])
                self.groups.append(group)

    def set_tiles(self, tile_values: Sequence[Sequence[str]]) -> None:
        """Set the tile values a list of lists or a list of strings"""
        for row_num in range(NROWS):
            for col_num in range(NCOLS):
                tile = self.tiles[row_num][col_num]
                tile.set_value(tile_values[row_num][col_num])

    def __str__(self) -> str:
        """
        In Sadman Sudoku format
        :return: A string of the Board.
        """
        return "\n".join(self.as_list())

    def as_list(self) -> List[str]:
        """Convert (store) Tile values in a format
        compatible with set_tiles.
        """
        row_syms = []
        for row in self.tiles:
            values = [str(tile.value) for tile in row]
            row_syms.append("".join(values))
        return row_syms

    def is_consistent(self) -> bool:
        """
        Check if the board as a whole is consistent
        according to sudoku rules.
        :return: True if the board is consistent and False otherwise.
        """
        for group in self.groups:
            values = [tile.value for tile in group if tile.value != UNKNOWN]
            if len(values) != len(set(values)):
                return False
        return True

    def is_complete(self) -> bool:
        """Check if the board has no tiles with value == UNKNOWN.
        This is different from is_consistent as we don't check
        for validity.
        :return: True if all tiles have value other than UNKNOWN, False
            otherwise.
        """
        for row in self.tiles:
            for tile in row:
                if tile.value == UNKNOWN:
                    return False
        return True

    def min_choice_tile(self) -> Tile:
        """Returns a tile with value UNKNOWN and minimum number of candidates.

        Precondition: There is at least one tile with value UNKNOWN.

        :return: The tile with the least number of candidates.
        """
        minimum_tile = None
        for group in self.groups:
            for tile in group:
                if tile.value == UNKNOWN:
                    if minimum_tile is None:
                        minimum_tile = tile
                        continue
                    if len(tile.candidates) < len(minimum_tile.candidates):
                        minimum_tile = tile
        return minimum_tile

    def obvious_single(self) -> bool:
        """Eliminate candidates and check for sole remaining possibilities.
        We check all rows, columns and blocks for candidates values that we can remove.
        If we find a value that we can remove then we remove it by calling tile.remove_candidates()
        and we return True. Otherwise, we return False.
        Recall the tile.remove_candidates() will assign the tile a value, if it has only one
        remaining value in candidates.

        :return: True if we crossed off at least one candidate. False if we made no progress.
        """
        made_change = False
        for group in self.groups:
            used_values = set()
            for tile in group:
                if tile.value != UNKNOWN:
                    used_values.add(tile.value)
            for tile in group:
                made_change = tile.remove_candidates(used_values) or made_change
        return made_change

    def hidden_single(self) -> bool:
        """Check for a hidden candidate.

        Suppose that after applying the hidden single tactic to eliminate some candidates,
        all the unknown tiles still have at least two candidate values.
        But suppose only one of those tiles has candidate value 3. Even though the tile
        that has candidate value 3 may have other candidate values, we know it must
        hold the 3 because there is no other place to put it.

        :return: True changed the value of at least one tile, False if we made no change at all.
        """
        for group in self.groups:
            available_choices = set(CHOICES)
            for tile in group:
                if tile.value in available_choices:
                    available_choices.discard(tile.value)

            for value in available_choices:
                count = 0
                candidate_tile = None
                for tile in group:
                    if value in tile.candidates:
                        count += 1
                        candidate_tile = tile
                if count == 1:
                    candidate_tile.set_value(value)
                    return True
        return False

    def solve_using_obvious_singles(self) -> None:
        """Repeat solution tactics until we
        dont make any progress whether
        the board is solved or not.
        """
        progress = True
        while progress:
            progress = self.obvious_single()

    def solve_using_obvious_and_hidden_singles(self) -> None:
        """repeat solution tactics until we
        dont make any progress whether
        the board is solved or not.
        """
        progress = True
        while progress:
            progress = self.obvious_single()
            self.hidden_single()

    def solve_using_guess_and_check(self) -> bool:
        """General solver; guess-and-check
        combined with obvious_single and hidden_single.
        """
        self.solve_using_obvious_and_hidden_singles()
        if self.is_complete() and self.is_consistent():
            return True

        original_state = self.as_list()
        least_candidate_tile = self.min_choice_tile()
        for candidate_value in least_candidate_tile.candidates:
            least_candidate_tile.set_value(candidate_value)
            if self.solve_using_guess_and_check():
                return True

        self.set_tiles(original_state)
        return False
