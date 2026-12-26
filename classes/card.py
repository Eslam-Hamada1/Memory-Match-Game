from enum import Enum, auto

class CardState(Enum):
    HIDDEN = auto()
    REVEALED = auto()
    MATCHED = auto()

class Card:
    def __init__(self, value):
        self.value = value
        self.__state = CardState.HIDDEN

    def reveal(self):
        if self.__state != CardState.HIDDEN:
            return False
        self.__state = CardState.REVEALED
        return True

    def hide(self):
        if self.__state != CardState.REVEALED:
            return False
        self.__state = CardState.HIDDEN
        return True

    def match(self):
        if self.__state != CardState.REVEALED:
            return False
        self.__state = CardState.MATCHED
        return True

    def matches(self, other):
        return self is not other and self.value == other.value

    def is_hidden(self):
        return self.__state == CardState.HIDDEN

    def is_revealed(self):
        return self.__state == CardState.REVEALED

    def is_matched(self):
        return self.__state == CardState.MATCHED
    