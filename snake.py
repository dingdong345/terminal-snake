#!/usr/bin/env python3
"""A small terminal Snake game."""

import curses
import random
import time
from typing import List, Tuple


Point = Tuple[int, int]


def place_apple(snake: List[Point], height: int, width: int) -> Point:
    available = [
        (row, column)
        for row in range(1, height - 1)
        for column in range(1, width - 1)
        if (row, column) not in snake
    ]
    return random.choice(available) if available else snake[0]


def place_bonus(snake: List[Point], apple: Point, height: int, width: int) -> Point:
    available = [
        (row, column)
        for row in range(1, height - 1)
        for column in range(1, width - 1)
        if (row, column) not in snake and (row, column) != apple
    ]
    return random.choice(available) if available else apple


def draw_border(screen: curses.window, height: int, width: int) -> None:
    screen.border()


def show_menu(screen: curses.window) -> bool:
    screen.nodelay(False)
    screen.clear()
    height, width = screen.getmaxyx()
    title = "TERMINAL SNAKE"
    options = ("Start Game", "Quit")
    selected = 0
    screen.addstr(max(1, height // 2 - 2), max(0, (width - len(title)) // 2), title,
                  curses.A_BOLD)

    while True:
        for index, option in enumerate(options):
            label = f"[{option[0]}]" if index == selected else f" {option} "
            attribute = curses.A_REVERSE if index == selected else curses.A_NORMAL
            screen.addstr(
                height // 2 + index,
                max(0, (width - len(label)) // 2),
                label,
                attribute,
            )
        screen.addstr(
            min(height - 1, height // 2 + len(options) + 2),
            max(0, (width - 21) // 2),
            "Arrows + Enter | S/Q",
        )
        screen.refresh()
        key = screen.getch()
        if key == curses.KEY_UP:
            selected = (selected - 1) % len(options)
        elif key == curses.KEY_DOWN:
            selected = (selected + 1) % len(options)
        elif key in (curses.KEY_ENTER, 10, 13):
            return selected == 0
        elif key in (ord("s"), ord("S")):
            return True
        elif key in (ord("q"), ord("Q"), 27):
            return False


def play(screen: curses.window) -> str:
    curses.curs_set(0)
    screen.nodelay(True)
    screen.keypad(True)

    height, width = screen.getmaxyx()
    if height < 12 or width < 30:
        screen.nodelay(False)
        screen.clear()
        screen.addstr(0, 0, "Terminal too small. Please resize it to at least 30x12.")
        screen.getch()
        return "quit"

    snake = [
        (height // 2, width // 2),
        (height // 2, width // 2 - 1),
        (height // 2, width // 2 - 2),
    ]
    direction = (0, 1)
    apple = place_apple(snake, height, width)
    bonus = None
    bonus_expires_at = 0.0
    next_bonus_score = 10
    score = 0
    game_over = False
    screen.clear()
    draw_border(screen, height, width)
    screen.refresh()

    key_directions = {
        curses.KEY_UP: (-1, 0),
        curses.KEY_DOWN: (1, 0),
        curses.KEY_LEFT: (0, -1),
        curses.KEY_RIGHT: (0, 1),
        ord("w"): (-1, 0),
        ord("s"): (1, 0),
        ord("a"): (0, -1),
        ord("d"): (0, 1),
    }

    while True:
        now = time.monotonic()
        if bonus is not None and now >= bonus_expires_at:
            bonus = None

        for row in range(1, height - 1):
            screen.addstr(row, 1, " " * (width - 2))
        screen.addstr(0, 1, " " * (width - 2))
        screen.addstr(0, 2, f" Score: {score} ")
        screen.addch(apple[0], apple[1], "A", curses.color_pair(2) | curses.A_BOLD)
        if bonus is not None:
            seconds_left = max(0, int(bonus_expires_at - now + 0.999))
            screen.addstr(0, 14, f" Blue bonus: {seconds_left}s ")
            screen.addch(bonus[0], bonus[1], "O", curses.color_pair(3) | curses.A_BOLD)
        screen.addch(snake[0][0], snake[0][1], "@", curses.color_pair(1) | curses.A_BOLD)
        for row, column in snake[1:]:
            screen.addch(row, column, "#", curses.color_pair(1) | curses.A_BOLD)
        screen.noutrefresh()
        curses.doupdate()

        if game_over:
            message = f"Game over! Score: {score} — R: restart, M: menu, Q: quit"
            screen.nodelay(False)
            screen.addstr(height // 2, max(1, (width - len(message)) // 2), message)
            screen.refresh()
            key = screen.getch()
            if key in (ord("r"), ord("R")):
                return play(screen)
            if key in (ord("m"), ord("M")):
                return "menu"
            if key in (ord("q"), ord("Q"), 27):
                return "quit"
            continue

        key = screen.getch()
        if key in (ord("q"), ord("Q"), 27):
            return "quit"
        if key in key_directions:
            new_direction = key_directions[key]
            if new_direction != (-direction[0], -direction[1]):
                direction = new_direction

        head_row, head_column = snake[0]
        new_head = (head_row + direction[0], head_column + direction[1])
        hits_wall = not (1 <= new_head[0] < height - 1 and 1 <= new_head[1] < width - 1)
        hits_self = new_head in snake[:-1]
        if hits_wall or hits_self:
            game_over = True
            continue

        snake.insert(0, new_head)
        if bonus is not None and new_head == bonus:
            score += 5
            bonus = None
            bonus_expires_at = 0.0
            snake.pop()
        elif new_head == apple:
            score += 1
            apple = place_apple(snake, height, width)
        else:
            snake.pop()

        if bonus is None and score >= next_bonus_score:
            bonus = place_bonus(snake, apple, height, width)
            bonus_expires_at = time.monotonic() + 15
            next_bonus_score += 10

        # Terminal cells are taller than they are wide, so vertical movement
        # appears faster unless it uses a slightly longer delay.
        time.sleep(0.14 if direction[0] else 0.09)


def main() -> None:
    def run(screen: curses.window) -> None:
        curses.start_color()
        curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
        curses.init_pair(3, curses.COLOR_BLUE, curses.COLOR_BLACK)

        while show_menu(screen):
            if play(screen) == "quit":
                break

    curses.wrapper(run)


if __name__ == "__main__":
    main()
