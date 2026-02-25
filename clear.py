import pickle
import json
import sys
import os
import shutil
import uuid
from werkzeug.security import generate_password_hash
def clear_name():
    output = open("data.txt", "wb")
    USERS = []
    user = {
        "name": "admin",
        "password": generate_password_hash("123"),
        "id": uuid.uuid4()
    }
    USERS.append(user)
    output = open("data.txt", "wb")
    pickle.dump(USERS, output)
    output.close()
def clear_auth():
    with open('./static/name.json', 'r') as file:
        data = json.load(file)
    data["id"] = ["admin"]
    with open('./static/name.json', 'w') as file:
        json.dump(data, file, indent=4)
def clear_articles():
    current_directory = os.path.dirname(os.path.abspath(__file__))
    save_directory = os.path.join(current_directory, 'static', 'save')
    if os.path.exists(save_directory):
        for filename in os.listdir(save_directory):
            file_path = os.path.join(save_directory, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)
    else:
        print ("??")
    save_directory = os.path.join(current_directory, 'static', 'uploaded_images')
    if os.path.exists(save_directory):
        for filename in os.listdir(save_directory):
            file_path = os.path.join(save_directory, filename)
            if os.path.isfile(file_path):
                os.remove(file_path)  
while True:
    choice = input("Choose? (0: quit, 1: clear_user, 2: clear_auth, 3: clear_articles, 4:clear_all): ")
    if choice == "0":
        sys.exit()
    if choice == "1":
        clear_name()
        print("Success!")
    if choice == "2":
        clear_auth()
        print("Success!")
    if choice == "3":
        clear_articles()
    if choice == "4":
       confirm = input("sure clear all?")
       if confirm == "yes":
            clear_auth()
            clear_articles
            clear_name()
            print("Success!")
       else:
            print("""type "yes""")
