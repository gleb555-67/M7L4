import pytest
import sqlite3
import os
from unittest.mock import patch

from registration.registration import (
    create_db, add_user, authenticate_user, 
    display_users, user_choice, main
)

@pytest.fixture(autouse=True)
def setup_database():

    db_name = 'users.db'
 
    if os.path.exists(db_name):
        os.remove(db_name)
    
    create_db()
    yield
    
  
    if os.path.exists(db_name):
        os.remove(db_name)



def test_add_user_success():

    result = add_user("testuser", "test@mail.com", "password123")
    assert result is True

def test_add_user_duplicate():

    add_user("testuser", "test@mail.com", "password123")
    # Пытаемся добавить такого же пользователя еще раз
    result = add_user("testuser", "new@mail.com", "newpassword")
    assert result is False

def test_authenticate_user_success():

    add_user("loginuser", "login@mail.com", "securepass")
    assert authenticate_user("loginuser", "securepass") is True

def test_authenticate_user_fail():

    add_user("loginuser", "login@mail.com", "securepass")
    assert authenticate_user("loginuser", "wrongpass") is False
    assert authenticate_user("nouser", "securepass") is False

def test_display_users(capsys):

    add_user("user1", "u1@mail.com", "pass1")
    add_user("user2", "u2@mail.com", "pass2")
    
    display_users()
    
    captured = capsys.readouterr()
    assert "Логин: user1" in captured.out
    assert "Электронная почта: u1@mail.com" in captured.out
    assert "Логин: user2" in captured.out


@patch('builtins.input', return_value='1')
def test_user_choice(mock_input):

    choice = user_choice()
    assert choice == '1'

@patch('builtins.input', side_effect=['1', 'testuser', 'password123'])
def test_main_auth_success(mock_input, capsys):

    add_user("testuser", "test@mail.com", "password123")
    main()
    
    captured = capsys.readouterr()
    assert "Авторизация успешна" in captured.out

@patch('builtins.input', side_effect=['1', 'testuser', 'wrongpass'])
def test_main_auth_fail(mock_input, capsys):

    add_user("testuser", "test@mail.com", "password123")
    main()
    
    captured = capsys.readouterr()
    assert "Неверный логин или пароль" in captured.out

@patch('builtins.input', side_effect=['2', 'newuser', 'new@mail.com', 'newpass'])
def test_main_register(mock_input):

    main()

    assert authenticate_user("newuser", "newpass") is True

@patch('builtins.input', side_effect=['3'])
def test_main_invalid_choice(mock_input, capsys):

    main()
    
    captured = capsys.readouterr()
    assert "Неверный ввод" in captured.out