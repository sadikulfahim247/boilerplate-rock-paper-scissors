# RPS.py
# Strategy: identify the opponent bot from its behaviour and counter it.
# The four bots are deterministic functions of the game history:
#   quincy  - fixed 5-move cycle
#   kris    - plays the move that beats your last move
#   mrugesh - plays the move that beats your most frequent move in the last 10
#   abbey   - predicts your next move from your history and plays the move that beats it

# IDEAL[x] = the move that beats x
IDEAL = {'R': 'P', 'P': 'S', 'S': 'R'}


def _most_frequent(seq):
    return max(set(seq), key=seq.count)


def _abbey_move(my_moves):
    """Replicate abbey's move given the player's moves so far.
    Abbey counts pairs of consecutive moves, predicts the player's next move
    as the move most often played after the player's last move, and returns
    the move that beats that prediction. Abbey's own history starts with 'R'
    (its substitute for the empty first move), so the pair counts are taken
    over ['R'] + my_moves."""
    seq = ['R'] + list(my_moves)
    pair_counts = {}
    for a, b in zip(seq, seq[1:]):
        pair_counts[(a, b)] = pair_counts.get((a, b), 0) + 1
    last = seq[-1]
    best = 'R'
    best_count = pair_counts.get((last, 'R'), 0)
    for move in ('P', 'S'):
        count = pair_counts.get((last, move), 0)
        if count > best_count:
            best = move
            best_count = count
    return IDEAL[best]


def player(prev_play, opponent_history=[], my_history=[]):
    # A new match starts with prev_play == "".
    if prev_play == "":
        opponent_history.clear()
        my_history.clear()
        my_history.append("R")
        return "R"

    opponent_history.append(prev_play)
    n = len(opponent_history)

    # ---- score each bot hypothesis over the recent games ----
    window = min(n, 20)
    scores = {"kris": 0, "mrugesh": 0, "quincy": 0, "abbey": 0}
    counts = {"kris": 0, "mrugesh": 0, "quincy": 0, "abbey": 0}
    for j in range(max(1, n - window), n):
        # opponent_history[j] is the bot's move in game j+1;
        # my_history[j-1] is my move in game j.
        counts["kris"] += 1
        if opponent_history[j] == IDEAL[my_history[j - 1]]:
            scores["kris"] += 1
        counts["mrugesh"] += 1
        mf = _most_frequent(my_history[max(0, j - 10):j])
        if opponent_history[j] == IDEAL[mf]:
            scores["mrugesh"] += 1
        if j >= 5:
            counts["quincy"] += 1
            if opponent_history[j] == opponent_history[j - 5]:
                scores["quincy"] += 1
        counts["abbey"] += 1
        if opponent_history[j] == _abbey_move(my_history[:j]):
            scores["abbey"] += 1

    guess = None
    best_name = None
    best_rate = 0.0
    for name in ("kris", "mrugesh", "quincy", "abbey"):
        if counts[name] >= 3:
            rate = scores[name] / counts[name]
            if rate > best_rate:
                best_rate = rate
                best_name = name
    if best_name is not None and best_rate >= 0.8:
        if best_name == "kris":
            guess = IDEAL[my_history[-1]]
        elif best_name == "mrugesh":
            guess = IDEAL[_most_frequent(my_history[-10:])]
        elif best_name == "quincy":
            guess = opponent_history[-5]
        else:
            guess = _abbey_move(my_history)

    # ---- learned-table fallbacks ----
    if guess is None:
        table = {}
        for i in range(2, n):
            key = (my_history[i - 2], my_history[i - 1])
            table.setdefault(key, []).append(opponent_history[i])
        if n >= 2:
            key = (my_history[-2], my_history[-1])
            if key in table and len(table[key]) >= 2:
                cand = _most_frequent(table[key])
                if table[key].count(cand) / len(table[key]) >= 0.6:
                    guess = cand
    if guess is None:
        table = {}
        for i in range(2, n):
            key = (opponent_history[i - 2], opponent_history[i - 1])
            table.setdefault(key, []).append(opponent_history[i])
        if n >= 2:
            key = (opponent_history[-2], opponent_history[-1])
            if key in table and len(table[key]) >= 2:
                cand = _most_frequent(table[key])
                if table[key].count(cand) / len(table[key]) >= 0.6:
                    guess = cand
    if guess is None:
        guess = _most_frequent(opponent_history)

    move = IDEAL[guess]
    my_history.append(move)
    return move
