from abc import ABC, abstractmethod


class BaseAgent(ABC):
    @abstractmethod
    def choose_move(self, board):
        """Return a legal move without altering the position."""
