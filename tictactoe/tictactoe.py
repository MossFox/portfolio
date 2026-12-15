"""
Tic Tac Toe Player
"""

import math
import copy

X = "X"
O = "O"
EMPTY = None


def initial_state():
    """
    Returns starting state of the board.
    """
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    """
    Returns player who has the next turn on a board.
    """
    #If the board state is equal to initial state, then return X as it's turn
    if board == initial_state():
        return X
    
    else:
        countX = 0
        countO = 0
        for i in board:
            for j in i:
                if j == X:
                    countX += 1
                if j == O:
                    countO +=1
        if countX != countO:
            return O
        if countX == countO:
            return X


def actions(board):
    print("Actions")
    """
    Returns set of all possible actions (i, j) available on the board.
    """
    actions = set()

    for i, row in enumerate(board):
        for j, cell in enumerate(row):
            if cell == EMPTY:
                actions.add((i, j))

    return actions




def result(board, action):
    print("Results")
    """
    Returns the board that results from making move (i, j) on the board.
    """
    board2 = copy.deepcopy(board)
    if action[0] > 2 or action[0] < 0 or action[1] > 2 or action[1] < 0:
        raise ValueError("Incorrect action")
    
    elif board2[action[0]][action[1]] == EMPTY:
        board2[action[0]][action[1]] = player(board)

    else:
        raise ValueError("Incorrect action")
    
    return board2


def winner(board):
    print("Winner")
    """
    Returns the winner of the game, if there is one.
    """
    for i in board:
        if i[0] == i[1] == i[2] != EMPTY:
            player = i[0]
            return player
    for i in range(3):
        if board[0][i] == board[1][i] == board[2][i] != EMPTY:
            player = board[0][i]
            return player
    if board[0][0] == board[1][1] == board[2][2] != EMPTY or board[0][2] == board[1][1] == board[2][0] != EMPTY:
        player = board[1][1]
        return player
    else:
        return None



def terminal(board):
    print("Terminal")
    """
    Returns True if game is over, False otherwise.
    """

    if winner(board) != None:
        return True
    
    for i in board:
        for j in i:
            if j == EMPTY:
                return False
    
    return True





def utility(board):
    print("Utility")
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """
    if terminal(board):
        player = winner(board)
        if player == X:
            return 1
        elif player == O:
            return -1
        else:
            print("TIE!")
            return 0


def minimax(board):
    print("Minimax")
    """
    Returns the optimal action for the current player on the board.
    """

    if terminal(board):
        return None

    best_action = None

    alpha = -float('inf')
    beta = float('inf')
    

        
    if player(board) == X:
        best_value = -float('inf')
        for action in actions(board):
            v = min_value(result(board, action), alpha, beta)
            if v > best_value:
                best_value = v
                best_action = action
            alpha = max(alpha, best_value)

    if player(board) == O:
        best_value = float('inf')
        for action in actions(board):
            v = max_value(result(board, action), alpha, beta)
            if v < best_value:
                best_value = v
                best_action = action
            beta = min(beta, best_value)
    return best_action


def min_value(board, alpha, beta):
    if terminal(board) == True:
        return utility(board)
    
    v = float('inf')

    for action in actions(board):
        v = min(v, max_value(result(board, action), alpha, beta))
        beta = min(beta, v) # updates the beta variable as it's a more global variabel
        if beta <= alpha:
            return v
    return v
    
def max_value(board, alpha, beta):
    if terminal(board) == True:
        return utility(board)
    
    v = -float('inf')
    
    for action in actions(board):
        v = max(v, min_value(result(board, action), alpha, beta))
        alpha = max(alpha, v)
        if alpha >= beta:
            return v
    return v

