import typer
from app.database import create_db_and_tables, get_session, drop_all
from app.models import User
from fastapi import Depends
from sqlmodel import select
from sqlalchemy.exc import IntegrityError
from sqlmodel import select
from sqlalchemy import or_

cli = typer.Typer()

@cli.command()
def initialize():
    '''
    Initialize the database: drop all tables, create new tables, and add a default user (bob).
    '''
    with get_session() as db:
        drop_all()
        create_db_and_tables()
        bob = User('bob', 'bob@mail.com', 'bobpass')
        db.add(bob)
        db.commit()
        db.refresh(bob)
        print("Database Initialized")

@cli.command()
def get_user(username: str = typer.Argument(..., help = "The name of the user you want to get data on.")):
    '''   
    Retrieve and display user data if the given user is found.
    
    Args:
        username (str): Name of the desired user to get data on.
    '''
    with get_session() as db:
        user = db.exec(select(User).where(User.username == username)).first()
        if not user:
            print(f'{username} not found!')
            return
        print(user)

@cli.command()
def get_all_users():
    '''
    Retrieve and display user data for all users if there are users.
    '''
    with get_session() as db:
        all_users = db.exec(select(User)).all()
        if not all_users:
            print("No users found")
        else:
            for user in all_users:
                print(user)

@cli.command()
def change_email(username: str = typer.Argument(..., help = "Username of the user whose email you wish to change."),
                 new_email: str = typer.Argument(..., help = "The new email that you want to change the old one to.")):
    '''
    Change the email of an existing user to a new one.
    
    Args:
        username (str): Username of the user whose email you wish to change.
        new_email (str): The new email that you want to change the old one to.       
    '''
    with get_session() as db:
        user = db.exec(select(User).where(User.username == username)).first()
        if not user:
            print(f'{username} not found! Unable to update email.')
            return
        user.email = new_email
        db.add(user)
        db.commit()
        print(f"Updated {user.username}'s email to {user.email}")

@cli.command()
def create_user(username: str = typer.Argument(..., help = "Name of the user, must be unique."),
                email: str = typer.Argument(..., help = "Email of the user, must be unique."),
                password: str = typer.Argument(..., help = "Password to secure the user.")):
    '''
    Create a new user and add them to the database.
    
    Args:
        username (str): Name of the user, must be unique.
        email (str): Email of the user, must be unique.
        password (str): Password to secure the user.
    '''
    with get_session() as db:
        new_user = User(username, email, password)
        try:
            db.add(new_user)
            db.commit()
        except IntegrityError as e:
            db.rollback()
            print(e.orig)
            print("Username or email already taken!")
        else:
            print(new_user)

@cli.command()
def delete_user(username: str = typer.Argument(..., help = "Username of the desired user you want to delete.")):
    '''
    Delete a desired user from the database.
    
    Args:
        username (str): Username of the desired user you want to delete.
    '''
    with get_session() as db:
        user = db.exec(select(User).where(User.username == username)).first()
        if not user:
            print(f'{username} not found! Unable to delete user.')
            return
        db.delete(user)
        db.commit()
        print(f'{username} deleted')

@cli.command()
def search_user(query: str = typer.Argument(help = "Username/email or substring of the username/email of the user/s you want to get data on.")):
    '''
    Search for a user using a partial match of their username or email.
    
    Args:
        query (str): Username/email or substring of the username/email of the user/s you want to get data on.
    '''
    with get_session() as db:
        found_users = select(User).where(or_(User.username.contains(query), User.email.contains(query)))
        results = db.exec(found_users).all()
        if not results:
            print(f"No users found matching '{query}'")
        else:
            print(f"User/s found matching '{query}':")
            for user in results:
                print(user)

@cli.command()
def list_users(limit: int = typer.Option(10, help = "Number of users to display (default 10)"),
               offset: int = typer.Option(0, help = "Number of users to skip (default 0)")):
    '''
    List users from the database with pagination.

    Args:
        limit (int): Maximum number of users to display. Default is 10.
        offset (int): Number of users to skip from the start. Default is 0.
    '''
    with get_session() as db:
        found_users = select(User).offset(offset).limit(limit)
        results = db.exec(found_users).all()
        if not results:
            print("No users found in given limit or offset")
        else:
            print(f"Showing user/s {offset + 1} to {offset + len(results)}:")
            for user in results:
                print(user)

if __name__ == "__main__":
    cli()