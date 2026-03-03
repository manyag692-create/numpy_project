import streamlit as st
import numpy as np
import random
import time

st.set_page_config(page_title="Sudoku Pro", layout="centered")

# ------------------ STYLE ------------------
st.markdown("""
<style>
.title {text-align:center;font-size:40px;font-weight:bold;color:#4CAF50;}
.timer {text-align:center;font-size:20px;color:#FF4B4B;}
</style>
""", unsafe_allow_html=True)

st.markdown('<p class="title">🧩 Sudoku Pro</p>', unsafe_allow_html=True)

# ------------------ SOLVER ------------------
def is_safe(board, row, col, num):
    if num in board[row]: return False
    if num in board[:, col]: return False
    start_row, start_col = 3*(row//3), 3*(col//3)
    if num in board[start_row:start_row+3, start_col:start_col+3]: return False
    return True

def solve(board):
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                for num in range(1,10):
                    if is_safe(board,i,j,num):
                        board[i][j] = num
                        if solve(board):
                            return True
                        board[i][j] = 0
                return False
    return True

# ------------------ GENERATOR ------------------
def generate_board(level):
    board = np.zeros((9,9),dtype=int)
    solve(board)

    # Remove cells based on difficulty
    if level == "Easy":
        remove = 30
    elif level == "Medium":
        remove = 40
    else:
        remove = 50

    while remove > 0:
        r = random.randint(0,8)
        c = random.randint(0,8)
        if board[r][c] != 0:
            board[r][c] = 0
            remove -= 1
    return board

# ------------------ SESSION STATE ------------------
if "board" not in st.session_state:
    st.session_state.board = generate_board("Easy")
    st.session_state.start_time = time.time()

# ------------------ LEVEL SELECT ------------------
level = st.selectbox("Select Difficulty", ["Easy","Medium","Hard"])

if st.button("🎲 New Game"):
    st.session_state.board = generate_board(level)
    st.session_state.start_time = time.time()
    st.experimental_rerun()

# ------------------ TIMER ------------------
elapsed = int(time.time() - st.session_state.start_time)
minutes = elapsed // 60
seconds = elapsed % 60

st.markdown(f'<p class="timer">⏱ Time: {minutes:02}:{seconds:02}</p>', unsafe_allow_html=True)

# ------------------ GRID ------------------
board = []

for i in range(9):
    cols = st.columns(9)
    row = []
    for j in range(9):
        value = cols[j].number_input(
            "",
            min_value=0,
            max_value=9,
            value=int(st.session_state.board[i][j]),
            key=f"{i}-{j}"
        )
        row.append(value)
    board.append(row)

board = np.array(board)

# ------------------ VALIDATION ------------------
def is_valid(board):
    for row in board:
        if sorted(row) != list(range(1,10)):
            return False
    for col in board.T:
        if sorted(col) != list(range(1,10)):
            return False
    for i in range(0,9,3):
        for j in range(0,9,3):
            if sorted(board[i:i+3,j:j+3].flatten()) != list(range(1,10)):
                return False
    return True

if st.button("✅ Validate"):
    if is_valid(board):
        st.success("🎉 Congratulations! Sudoku Solved!")
    else:
        st.error("❌ Keep Trying!")

if st.button("🔄 Reset"):
    st.session_state.board = generate_board(level)
    st.session_state.start_time = time.time()
    st.experimental_rerun()