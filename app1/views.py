from django.shortcuts import render, redirect
from app1.models import Board
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from app1.forms import ChessMoveForm, JoinForm, LoginForm
import re

def get_piece_type(piece):
    piece_map = {
        '&#9812;': 'K', '&#9813;': 'Q', '&#9814;': 'R', '&#9815;': 'B', '&#9816;': 'N', '&#9817;': 'P',
        '&#9818;': 'k', '&#9819;': 'q', '&#9820;': 'r', '&#9821;': 'b', '&#9822;': 'n', '&#9823;': 'p'
    }
    return piece_map.get(piece, None)

def is_white_piece(piece):
    return piece in ['&#9812;', '&#9813;', '&#9814;', '&#9815;', '&#9816;', '&#9817;']

def is_black_piece(piece):
    return piece in ['&#9818;', '&#9819;', '&#9820;', '&#9821;', '&#9822;', '&#9823;']

def square_to_coords(square):
    if len(square) != 2:
        return None
    col = ord(square[0]) - ord('a')
    row = int(square[1]) - 1
    return (col, row) if 0 <= col <= 7 and 0 <= row <= 7 else None

def coords_to_square(col, row):
    return f"{chr(ord('a') + col)}{row + 1}"

def get_piece_at(user, location, board_dict=None):
    if board_dict:
        return board_dict.get(location)
    try:
        record = Board.objects.get(user=user, location=location)
        return record.piece
    except Board.DoesNotExist:
        return None

def is_path_clear(user, from_square, to_square, board_dict=None):
    from_coords = square_to_coords(from_square)
    to_coords = square_to_coords(to_square)
    
    if not from_coords or not to_coords:
        return False
    
    col_diff = to_coords[0] - from_coords[0]
    row_diff = to_coords[1] - from_coords[1]
    
    col_step = 0 if col_diff == 0 else (1 if col_diff > 0 else -1)
    row_step = 0 if row_diff == 0 else (1 if row_diff > 0 else -1)
    
    current_col, current_row = from_coords
    current_col += col_step
    current_row += row_step
    
    while current_col != to_coords[0] or current_row != to_coords[1]:
        square = coords_to_square(current_col, current_row)
        if get_piece_at(user, square, board_dict):
            return False
        current_col += col_step
        current_row += row_step
    
    return True

def is_valid_move(user, from_square, to_square, board_dict=None):
    from_piece = get_piece_at(user, from_square, board_dict)
    to_piece = get_piece_at(user, to_square, board_dict)
    
    if not from_piece:
        return False, "No piece at source square"
    
    if to_piece and is_white_piece(from_piece) == is_white_piece(to_piece):
        return False, "Cannot capture your own piece"
    
    from_coords = square_to_coords(from_square)
    to_coords = square_to_coords(to_square)
    
    if not from_coords or not to_coords:
        return False, "Invalid square coordinates"
    
    col_diff = abs(to_coords[0] - from_coords[0])
    row_diff = abs(to_coords[1] - from_coords[1])
    
    piece_type = get_piece_type(from_piece)
    if not piece_type:
        return False, "Unknown piece type"
    
    if piece_type.lower() == 'p':
        direction = -1 if is_white_piece(from_piece) else 1
        start_row = 6 if is_white_piece(from_piece) else 1
        
        if col_diff == 0 and not to_piece:
            if row_diff == 1 and to_coords[1] == from_coords[1] + direction:
                return True, "Valid pawn move"
            elif row_diff == 2 and from_coords[1] == start_row and to_coords[1] == from_coords[1] + 2 * direction:
                return True, "Valid pawn move"
        
        elif col_diff == 1 and row_diff == 1 and to_piece and to_coords[1] == from_coords[1] + direction:
            return True, "Valid pawn capture"
        
        return False, "Invalid pawn move"
    
    elif piece_type.lower() == 'r':
        if (col_diff == 0 or row_diff == 0) and is_path_clear(user, from_square, to_square, board_dict):
            return True, "Valid rook move"
        return False, "Invalid rook move"
    
    elif piece_type.lower() == 'b':
        if col_diff == row_diff and is_path_clear(user, from_square, to_square, board_dict):
            return True, "Valid bishop move"
        return False, "Invalid bishop move"
    
    elif piece_type.lower() == 'q':
        if ((col_diff == 0 or row_diff == 0 or col_diff == row_diff) and 
            is_path_clear(user, from_square, to_square, board_dict)):
            return True, "Valid queen move"
        return False, "Invalid queen move"
    
    elif piece_type.lower() == 'k':
        if col_diff <= 1 and row_diff <= 1:
            return True, "Valid king move"
        return False, "Invalid king move"
    
    elif piece_type.lower() == 'n':
        if (col_diff == 2 and row_diff == 1) or (col_diff == 1 and row_diff == 2):
            return True, "Valid knight move"
        return False, "Invalid knight move"
    
    return False, "Unknown piece type"

@login_required(login_url='/login/')
def home(request):
    page_data = { "rows": [], "chess_form": ChessMoveForm }
    error_message = None
    
    if (Board.objects.filter(user=request.user).count() == 0) or \
    (request.method == 'POST' and 'new_game' in request.POST):
        newGame(request)
    elif (request.method == 'POST' and 'move' in request.POST):
        chess_form = ChessMoveForm(request.POST)
        if (chess_form.is_valid()):
            from_square = chess_form.cleaned_data["from_square"]
            to_square = chess_form.cleaned_data["to_square"]
            
            is_valid, validation_message = is_valid_move(request.user, from_square, to_square)
            
            if is_valid:
                try:
                    piece_record = Board.objects.get(user=request.user, location=from_square)
                    Board.objects.filter(user=request.user, location=to_square).delete()
                    Board(user=request.user, location=to_square, piece=piece_record.piece).save()
                    Board.objects.filter(user=request.user, location=from_square).delete()
                except Board.DoesNotExist:
                    error_message = f"No piece at {from_square}"
                    page_data["chess_form"] = chess_form
            else:
                error_message = validation_message
                page_data["chess_form"] = chess_form
        else:
            page_data["chess_form"] = chess_form

    if error_message:
        page_data["error_message"] = error_message

    cols = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
    for row in range(8, 0, -1):
        row_data = {}
        for col in cols:
            location = f"{col}{row}"
            try:
                record = Board.objects.get(user=request.user, location=location)
                row_data[location] = record.piece
            except Board.DoesNotExist:
                row_data[location] = "&nbsp;"
        page_data.get("rows").append(row_data)

    return render(request, 'app1/home.html', page_data)

def rules(request):
    return render(request, 'app1/rules.html')

def about(request):
    return render(request, 'app1/about.html')

def history(request):
    return render(request, 'app1/history.html')

def newGame(request):
    initial_board = {
        "a8": "&#9820;", "b8": "&#9822;", "c8": "&#9821;", "d8": "&#9819;", 
        "e8": "&#9818;", "f8": "&#9821;", "g8": "&#9822;", "h8": "&#9820;",
        "a7": "&#9823;", "b7": "&#9823;", "c7": "&#9823;", "d7": "&#9823;", 
        "e7": "&#9823;", "f7": "&#9823;", "g7": "&#9823;", "h7": "&#9823;",
        "a2": "&#9817;", "b2": "&#9817;", "c2": "&#9817;", "d2": "&#9817;", 
        "e2": "&#9817;", "f2": "&#9817;", "g2": "&#9817;", "h2": "&#9817;",
        "a1": "&#9814;", "b1": "&#9816;", "c1": "&#9815;", "d1": "&#9813;", 
        "e1": "&#9812;", "f1": "&#9815;", "g1": "&#9816;", "h1": "&#9814;"
    }
    
    Board.objects.filter(user=request.user).delete()
 
    for location, piece in initial_board.items():
        Board(user=request.user, location=location, piece=piece).save()

def join(request):
    if (request.method == "POST"):
        join_form = JoinForm(request.POST)
        if (join_form.is_valid()):
            user = join_form.save()
            user.set_password(user.password)
            user.save()
            return redirect("/")
        else:
            page_data = { "join_form": join_form }
            return render(request, 'app1/join.html', page_data)
    else:
        page_data = { "join_form": JoinForm }
        return render(request, 'app1/join.html', page_data)

def user_login(request):
    if (request.method == 'POST'):
        login_form = LoginForm(request.POST)
        if login_form.is_valid():
            # First get the username and password supplied
            username = login_form.cleaned_data["username"]
            password = login_form.cleaned_data["password"]
            # Django's built-in authentication function:
            user = authenticate(username=username, password=password)
            # If we have a user
            if user:
                #Check it the account is active
                if user.is_active:
                    # Log the user in.
                    login(request,user)
                    # Send the user back to homepage
                    return redirect("/")
                else:
                    # If account is not active:
                    return HttpResponse("Your account is not active.")
            else:
                print("Someone tried to login and failed.")
                print("They used username: {} and password: {}".format(username,password))
                return render(request, 'app1/login.html', {"login_form": LoginForm})
    else:
        #Nothing has been provided for username or password.
        return render(request, 'app1/login.html', {"login_form": LoginForm})

@login_required(login_url='/login/')    
def user_logout(request):
    # Log out the user.
    logout(request)
    # Return to homepage.
    return redirect("/")
