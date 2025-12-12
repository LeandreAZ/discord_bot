import random
import asyncio
import time

class MemoryGame:
    def __init__(self, owner_id: int, rows: int, cols: int):
        self.owner_id = owner_id
        self.rows = rows
        self.cols = cols
        self.total = rows * cols

        base_emojis = [
            "\U0001F34E","\U0001F34C","\U0001F347","\U0001F349","\U0001F352","\U0001F95D","\U0001F34D","\U0001F951",
            "\U0001F351","\U0001F348","\U0001F353","\U0001F350","\U0001F96D","\U0001F34B","\U0001F34A","\U0001F95C",
            "\U0001F954","\U0001F955","\U0001F33D","\U0001F966","\U0001F346","\U0001F96C","\U0001F951","\U0001F952",
            "\U0001F345","\U0001F34F"
        ]

        self.empty_index = None
        if self.total % 2 != 0:
            self.empty_index = self.total // 2

        self.board = [None] * self.total
        card_positions = [i for i in range(self.total) if i != self.empty_index]
        needed_pairs = len(card_positions) // 2
        chosen = base_emojis[:needed_pairs]
        pairs = chosen * 2
        random.shuffle(pairs)
        for pos, emoji in zip(card_positions, pairs):
            self.board[pos] = emoji

        self.revealed = [False] * self.total
        if self.empty_index is not None:
            self.revealed[self.empty_index] = True

        self.first_choice = None
        self.second_choice = None
        self.attempts = 0
        self.lock = asyncio.Lock()
        self.start_time = time.time()
