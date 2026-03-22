import streamlit as st
import random
import time

st.set_page_config(page_title="Nim Game vs AI", layout="centered")

# -----------------------------
# Custom CSS
# -----------------------------
st.markdown("""
<style>
.main-title {
    text-align: center;
    font-size: 40px;
    font-weight: 700;
    margin-bottom: 10px;
}
.turn-box-player {
    background-color: #d1fae5;
    color: #065f46;
    padding: 12px 16px;
    border-radius: 12px;
    text-align: center;
    font-weight: 700;
    font-size: 20px;
    margin-bottom: 12px;
}
.turn-box-ai {
    background-color: #fee2e2;
    color: #991b1b;
    padding: 12px 16px;
    border-radius: 12px;
    text-align: center;
    font-weight: 700;
    font-size: 20px;
    margin-bottom: 12px;
}
.score-card {
    background-color: #f3f4f6;
    color: #111827;
    padding: 14px;
    border-radius: 14px;
    text-align: center;
    font-size: 18px;
    font-weight: 700;
    margin-bottom: 10px;
    border: 1px solid #d1d5db;
}
.pile-card {
    background-color: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 14px;
    padding: 14px;
    text-align: center;
    margin-bottom: 10px;
}
.pile-title {
    font-size: 20px;
    font-weight: 700;
    margin-bottom: 8px;
}
.pile-count {
    font-size: 18px;
    font-weight: 600;
    margin-top: 8px;
}
.center-text {
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Session state
# -----------------------------
def init_game():
    if "piles" not in st.session_state:
        st.session_state.piles = [3, 4, 5]
    if "turn" not in st.session_state:
        st.session_state.turn = "Player"
    if "message" not in st.session_state:
        st.session_state.message = "Your Turn"
    if "game_over" not in st.session_state:
        st.session_state.game_over = False
    if "winner" not in st.session_state:
        st.session_state.winner = None
    if "selected_pile" not in st.session_state:
        st.session_state.selected_pile = 0
    if "difficulty" not in st.session_state:
        st.session_state.difficulty = "Medium"
    if "player_score" not in st.session_state:
        st.session_state.player_score = 0
    if "ai_score" not in st.session_state:
        st.session_state.ai_score = 0

def reset_board():
    st.session_state.piles = [3, 4, 5]
    st.session_state.turn = "Player"
    st.session_state.message = "Your Turn"
    st.session_state.game_over = False
    st.session_state.winner = None
    st.session_state.selected_pile = 0

def full_reset():
    reset_board()
    st.session_state.player_score = 0
    st.session_state.ai_score = 0

init_game()

# -----------------------------
# Game logic
# -----------------------------
def is_game_over(piles):
    return sum(piles) == 0

def nim_sum(piles):
    result = 0
    for pile in piles:
        result ^= pile
    return result

def random_move(piles):
    valid = [i for i, p in enumerate(piles) if p > 0]
    idx = random.choice(valid)
    remove = random.randint(1, piles[idx])
    return idx, remove

def best_move(piles):
    xor_value = nim_sum(piles)
    if xor_value != 0:
        for i, pile in enumerate(piles):
            target = pile ^ xor_value
            if target < pile:
                return i, pile - target
    return random_move(piles)

def ai_move_by_level(piles, level):
    if level == "Easy":
        return random_move(piles)
    if level == "Medium":
        return best_move(piles) if random.random() < 0.5 else random_move(piles)
    return best_move(piles)

def player_move(pile_index, remove):
    if st.session_state.game_over or st.session_state.turn != "Player":
        return

    piles = st.session_state.piles

    if pile_index < 0 or pile_index >= len(piles):
        st.session_state.message = "Invalid pile selected."
        return

    if piles[pile_index] == 0:
        st.session_state.message = "That pile is empty."
        return

    if remove < 1 or remove > piles[pile_index]:
        st.session_state.message = "Invalid number of stones."
        return

    piles[pile_index] -= remove

    if is_game_over(piles):
        st.session_state.game_over = True
        st.session_state.winner = "Player"
        st.session_state.player_score += 1
        st.session_state.message = "You Win!"
    else:
        st.session_state.turn = "AI"
        st.session_state.message = "AI Turn"

def ai_move():
    if st.session_state.turn != "AI" or st.session_state.game_over:
        return

    time.sleep(0.8)

    pile_index, remove = ai_move_by_level(
        st.session_state.piles,
        st.session_state.difficulty
    )
    st.session_state.piles[pile_index] -= remove

    if is_game_over(st.session_state.piles):
        st.session_state.game_over = True
        st.session_state.winner = "AI"
        st.session_state.ai_score += 1
        st.session_state.message = f"AI removed {remove} stone(s) from Pile {pile_index + 1}. AI Wins!"
    else:
        st.session_state.turn = "Player"
        st.session_state.message = f"AI removed {remove} stone(s) from Pile {pile_index + 1}. Your Turn"

# -----------------------------
# UI
# -----------------------------
st.markdown('<div class="main-title">Nim Game: You vs AI</div>', unsafe_allow_html=True)

top1, top2 = st.columns([2, 1])

with top1:
    if st.session_state.turn == "Player" and not st.session_state.game_over:
        st.markdown('<div class="turn-box-player">Your Turn</div>', unsafe_allow_html=True)
    elif st.session_state.turn == "AI" and not st.session_state.game_over:
        st.markdown('<div class="turn-box-ai">AI Turn</div>', unsafe_allow_html=True)
    else:
        if st.session_state.winner == "Player":
            st.markdown('<div class="turn-box-player">You Win!</div>', unsafe_allow_html=True)
        elif st.session_state.winner == "AI":
            st.markdown('<div class="turn-box-ai">AI Wins!</div>', unsafe_allow_html=True)

with top2:
    st.session_state.difficulty = st.selectbox(
        "Level",
        ["Easy", "Medium", "Hard"],
        index=["Easy", "Medium", "Hard"].index(st.session_state.difficulty)
    )

score1, score2 = st.columns(2)
with score1:
    st.markdown(
        f'<div class="score-card">Player Score<br>{st.session_state.player_score}</div>',
        unsafe_allow_html=True
    )
with score2:
    st.markdown(
        f'<div class="score-card">AI Score<br>{st.session_state.ai_score}</div>',
        unsafe_allow_html=True
    )

btn1, btn2 = st.columns(2)
with btn1:
    if st.button("New Round", use_container_width=True):
        reset_board()
        st.rerun()
with btn2:
    if st.button("Reset Score", use_container_width=True):
        full_reset()
        st.rerun()

st.markdown("### Piles")

c1, c2, c3 = st.columns(3)
pile_cols = [c1, c2, c3]

for i, col in enumerate(pile_cols):
    pile = st.session_state.piles[i]
    stones = "🪨 " * pile if pile > 0 else "—"
    with col:
        st.markdown(
            f"""
            <div class="pile-card">
                <div class="pile-title">Pile {i + 1}</div>
                <div>{stones}</div>
                <div class="pile-count">{pile} stone(s)</div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.markdown("### Make Your Move")

options = [f"Pile {i + 1} ({p} stone{'s' if p != 1 else ''})" for i, p in enumerate(st.session_state.piles)]
selected_label = st.selectbox(
    "Choose Pile",
    options,
    index=min(st.session_state.selected_pile, len(options) - 1)
)
selected_index = options.index(selected_label)
st.session_state.selected_pile = selected_index

max_remove = st.session_state.piles[selected_index]

left, right = st.columns(2)

with left:
    if max_remove > 0:
        remove_count = st.number_input(
            "No. of stones to remove",
            min_value=1,
            max_value=max_remove,
            value=1,
            step=1
        )
    else:
        remove_count = 0
        st.warning("This pile is empty.")

with right:
    st.write("")
    st.write("")
    move_disabled = (
        max_remove == 0
        or st.session_state.game_over
        or st.session_state.turn != "Player"
    )
    if st.button("Play Move", disabled=move_disabled, use_container_width=True):
        player_move(selected_index, int(remove_count))
        st.rerun()

if st.session_state.message:
    st.caption(st.session_state.message)

if st.session_state.turn == "AI" and not st.session_state.game_over:
    ai_move()
    st.rerun()