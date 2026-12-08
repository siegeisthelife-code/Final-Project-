# KingScript
# Chess in the terminal. White pieces are uppercase, black are lowercase.
# The board is a list of lists. Row 0 is rank 8, so white prints on the bottom.
# Castling and en passant are not in this version. A pawn that reaches the
# last rank promotes, and you pick q, r, b, or n.

import random


ROOK_DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
BISHOP_DIRS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
KNIGHT_JUMPS = [
    (1, 2), (2, 1), (-1, 2), (-2, 1),
    (1, -2), (2, -1), (-1, -2), (-2, -1),
]


def starting_board():
    board = []
    board.append(list("rnbqkbnr"))
    board.append(["p"] * 8)
    for _ in range(4):
        board.append(["."] * 8)
    board.append(["P"] * 8)
    board.append(list("RNBQKBNR"))
    return board


def on_board(row, col):
    return 0 <= row < 8 and 0 <= col < 8


def square_name(row, col):
    files = "abcdefgh"
    rank = 8 - row
    return files[col] + str(rank)


def square_rc(text):
    files = "abcdefgh"
    if len(text) != 2:
        return None
    file_ch = text[0]
    rank_ch = text[1]
    if file_ch not in files:
        return None
    if rank_ch not in "12345678":
        return None
    col = files.index(file_ch)
    row = 8 - int(rank_ch)
    return row, col


def print_board(board):
    print()
    print("  a b c d e f g h")
    for row in range(8):
        rank = 8 - row
        print(str(rank) + " " + " ".join(board[row]))
    print()


def show_history(history):
    if len(history) == 0:
        return
    print("Moves so far:")
    i = 0
    number = 1
    while i < len(history):
        white_move = history[i]
        if i + 1 < len(history):
            black_move = history[i + 1]
            print(str(number) + ".", white_move + ",", black_move)
        else:
            print(str(number) + ".", white_move)
        i = i + 2
        number = number + 1


def copy_board(board):
    new_board = []
    for row in board:
        new_board.append(row[:])
    return new_board


def slide(board, row, col, directions, attacking):
    white = board[row][col].isupper()
    moves = []
    for dr, dc in directions:
        r = row + dr
        c = col + dc
        while on_board(r, c):
            target = board[r][c]
            if target == ".":
                moves.append((r, c))
            else:
                # stop at the first piece. capturing your own piece is not a move,
                # but an attack still counts that square so pins and checks work.
                if attacking or target.isupper() != white:
                    moves.append((r, c))
                break
            r = r + dr
            c = c + dc
    return moves


def pawn_moves(board, row, col, attacking=False):
    white = board[row][col].isupper()
    if white:
        direction = -1
        start_row = 6
    else:
        direction = 1
        start_row = 1

    moves = []
    if attacking:
        for dc in (-1, 1):
            r = row + direction
            c = col + dc
            if on_board(r, c):
                moves.append((r, c))
        return moves

    one = row + direction
    if on_board(one, col) and board[one][col] == ".":
        moves.append((one, col))
        two = row + 2 * direction
        if row == start_row and board[two][col] == ".":
            moves.append((two, col))

    for dc in (-1, 1):
        r = row + direction
        c = col + dc
        if not on_board(r, c):
            continue
        target = board[r][c]
        if target != "." and target.isupper() != white:
            moves.append((r, c))
    return moves


def rook_moves(board, row, col, attacking=False):
    return slide(board, row, col, ROOK_DIRS, attacking)


def knight_moves(board, row, col, attacking=False):
    white = board[row][col].isupper()
    moves = []
    for dr, dc in KNIGHT_JUMPS:
        r = row + dr
        c = col + dc
        if not on_board(r, c):
            continue
        target = board[r][c]
        if target == "." or attacking or target.isupper() != white:
            moves.append((r, c))
    return moves


def bishop_moves(board, row, col, attacking=False):
    return slide(board, row, col, BISHOP_DIRS, attacking)


def queen_moves(board, row, col, attacking=False):
    straight = rook_moves(board, row, col, attacking)
    diagonal = bishop_moves(board, row, col, attacking)
    return straight + diagonal


def king_moves(board, row, col, attacking=False):
    white = board[row][col].isupper()
    moves = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            r = row + dr
            c = col + dc
            if not on_board(r, c):
                continue
            target = board[r][c]
            if target == "." or attacking or target.isupper() != white:
                moves.append((r, c))
    return moves


def piece_moves(board, row, col, attacking=False):
    kind = board[row][col].lower()
    if kind == "p":
        return pawn_moves(board, row, col, attacking)
    if kind == "r":
        return rook_moves(board, row, col, attacking)
    if kind == "n":
        return knight_moves(board, row, col, attacking)
    if kind == "b":
        return bishop_moves(board, row, col, attacking)
    if kind == "q":
        return queen_moves(board, row, col, attacking)
    if kind == "k":
        return king_moves(board, row, col, attacking)
    return []


def find_king(board, white):
    if white:
        looking = "K"
    else:
        looking = "k"
    for row in range(8):
        for col in range(8):
            if board[row][col] == looking:
                return row, col
    return None


def in_check(board, white):
    spot = find_king(board, white)
    if spot is None:
        return True
    king_row, king_col = spot
    for row in range(8):
        for col in range(8):
            piece = board[row][col]
            if piece == ".":
                continue
            if piece.isupper() == white:
                continue
            attacks = piece_moves(board, row, col, True)
            if (king_row, king_col) in attacks:
                return True
    return False


def needs_promotion(board, row, col, end_row):
    piece = board[row][col]
    if piece.lower() != "p":
        return False
    if piece.isupper() and end_row == 0:
        return True
    if piece.islower() and end_row == 7:
        return True
    return False


def apply_move(board, r1, c1, r2, c2, promo):
    new_board = copy_board(board)
    piece = new_board[r1][c1]
    new_board[r1][c1] = "."
    if piece.lower() == "p" and (r2 == 0 or r2 == 7):
        if promo is None:
            promo = "q"
        if piece.isupper():
            piece = promo.upper()
        else:
            piece = promo.lower()
    new_board[r2][c2] = piece
    return new_board


def all_legal_moves(board, white):
    legal = []
    for row in range(8):
        for col in range(8):
            piece = board[row][col]
            if piece == ".":
                continue
            if piece.isupper() != white:
                continue
            for r2, c2 in piece_moves(board, row, col):
                # try the move on a copy. if your king is still safe, keep it.
                nxt = apply_move(board, row, col, r2, c2, "q")
                if not in_check(nxt, white):
                    legal.append((row, col, r2, c2))
    return legal


def result_text(board, white_turn):
    legal = all_legal_moves(board, white_turn)
    if len(legal) > 0:
        return None
    if in_check(board, white_turn):
        if white_turn:
            return "Checkmate. Black wins."
        return "Checkmate. White wins."
    return "Stalemate. The game is a draw."


def format_move(r1, c1, r2, c2, promo):
    text = square_name(r1, c1) + " " + square_name(r2, c2)
    if promo:
        text = text + " " + promo
    return text


def parse_input(text):
    text = text.strip().lower()
    if text in ("save", "quit", "resign"):
        return text
    text = text.replace("-", " ")
    parts = text.split()
    if len(parts) == 1 and len(parts[0]) >= 4:
        chunk = parts[0]
        extra = None
        if len(chunk) == 5 and chunk[4] in "qrbn":
            extra = chunk[4]
            chunk = chunk[:4]
        if len(chunk) != 4:
            return None
        parts = [chunk[:2], chunk[2:]]
        if extra is not None:
            parts.append(extra)
    if len(parts) != 2 and len(parts) != 3:
        return None
    start = square_rc(parts[0])
    end = square_rc(parts[1])
    if start is None or end is None:
        return None
    promo = None
    if len(parts) == 3:
        if parts[2] not in ("q", "r", "b", "n"):
            return None
        promo = parts[2]
    return ("move", start[0], start[1], end[0], end[1], promo)


def ask_promo():
    while True:
        pick = input("Promote to q, r, b, or n: ").strip().lower()
        if pick in ("q", "r", "b", "n"):
            return pick
        print("Type q, r, b, or n.")


def replay_moves(move_lines):
    board = starting_board()
    white = True
    history = []
    for line in move_lines:
        parsed = parse_input(line)
        if not isinstance(parsed, tuple):
            return None
        kind, r1, c1, r2, c2, promo = parsed
        if kind != "move":
            return None
        legal = all_legal_moves(board, white)
        if (r1, c1, r2, c2) not in legal:
            return None
        promoted = needs_promotion(board, r1, c1, r2)
        if promoted and promo is None:
            promo = "q"
        if not promoted:
            promo = None
        board = apply_move(board, r1, c1, r2, c2, promo)
        history.append(format_move(r1, c1, r2, c2, promo))
        white = not white
    return board, white, history


def save_game(history, vs_computer):
    name = input("File name (press enter for save.txt): ").strip()
    if name == "":
        name = "save.txt"
    if not name.endswith(".txt"):
        name = name + ".txt"
    f = open(name, "w")
    if vs_computer:
        f.write("cpu\n")
    else:
        f.write("pvp\n")
    for move in history:
        f.write(move + "\n")
    f.close()
    print("Saved to", name)


def reject_message(board, r1, c1, r2, c2, white_turn):
    piece = board[r1][c1]
    if piece == ".":
        return "Nothing on that square."
    if piece.isupper() != white_turn:
        return "That piece isn't yours."
    if (r2, c2) in piece_moves(board, r1, c1):
        return "That leaves your king in check."
    return "Illegal move."


def play(board, white_turn, history, vs_computer):
    print("Enter moves like e2 e4. You can also type e2e4.")
    print("Commands: save, resign, quit")
    if vs_computer:
        print("You are white. The computer plays black.")

    while True:
        print_board(board)
        show_history(history)
        done = result_text(board, white_turn)
        if done is not None:
            print(done)
            input("Press enter to return to the menu.")
            return

        if in_check(board, white_turn):
            print("Check.")

        if vs_computer and not white_turn:
            legal = all_legal_moves(board, white_turn)
            r1, c1, r2, c2 = random.choice(legal)
            promo = None
            if needs_promotion(board, r1, c1, r2):
                promo = "q"
            text = format_move(r1, c1, r2, c2, promo)
            print("Computer plays", text)
            board = apply_move(board, r1, c1, r2, c2, promo)
            history.append(text)
            white_turn = not white_turn
            continue

        if white_turn:
            raw = input("White's move: ")
        else:
            raw = input("Black's move: ")

        if raw.strip() == "":
            print("Type a move like e2 e4.")
            continue

        parsed = parse_input(raw)
        if parsed is None:
            print("Type a move like e2 e4.")
            continue
        if parsed == "quit":
            print("Back to the menu.")
            return
        if parsed == "save":
            save_game(history, vs_computer)
            continue
        if parsed == "resign":
            if white_turn:
                print("White resigns. Black wins.")
            else:
                print("Black resigns. White wins.")
            input("Press enter to return to the menu.")
            return

        kind, r1, c1, r2, c2, promo = parsed
        legal = all_legal_moves(board, white_turn)
        if (r1, c1, r2, c2) not in legal:
            print(reject_message(board, r1, c1, r2, c2, white_turn))
            continue

        promoted = needs_promotion(board, r1, c1, r2)
        if promoted and promo is None:
            promo = ask_promo()
        if not promoted:
            promo = None

        text = format_move(r1, c1, r2, c2, promo)
        board = apply_move(board, r1, c1, r2, c2, promo)
        history.append(text)
        white_turn = not white_turn


def load_game():
    name = input("File name: ").strip()
    try:
        f = open(name)
        text = f.read()
        f.close()
    except OSError:
        print("Couldn't open that file.")
        return

    lines = []
    for line in text.splitlines():
        if line.strip() != "":
            lines.append(line.strip())
    if len(lines) == 0:
        print("That file is empty.")
        return
    if lines[0] != "pvp" and lines[0] != "cpu":
        print("That file doesn't look like a KingScript save.")
        return

    played = replay_moves(lines[1:])
    if played is None:
        print("That save has a move I couldn't play.")
        return
    board, white_turn, history = played
    play(board, white_turn, history, lines[0] == "cpu")


def main():
    print("KingScript")
    print("Two-player chess in the terminal.")
    while True:
        print()
        print("1) Two players")
        print("2) Play against the computer")
        print("3) Load a saved game")
        print("4) Quit")
        choice = input("Pick one: ").strip().lower()
        if choice == "1":
            play(starting_board(), True, [], False)
        elif choice == "2":
            play(starting_board(), True, [], True)
        elif choice == "3":
            load_game()
        elif choice == "4" or choice == "quit":
            print("Bye.")
            break
        else:
            print("Type 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
