# file_tree = get_file_tree(r"../static/uploaded_images")
import os
def get_file_tree(path):
    file_tree = []
    for root, dirs, files in os.walk(path):
        for name in files:
            file_tree.append(os.path.relpath(os.path.join(root, name)))
    return file_tree
print(os.getcwd())
print(get_file_tree(r"static\uploaded_images"))
print(os.path.exists(r"static\uploaded_images"))