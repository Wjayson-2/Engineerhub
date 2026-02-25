# from turtle import clear
# import time
from flask import  jsonify, render_template, send_from_directory, g, Flask, request, url_for, redirect,make_response
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired, EqualTo
import pickle
import uuid
import json
from werkzeug.security import check_password_hash, generate_password_hash
from flask_login import current_user, login_required, UserMixin, LoginManager, login_user, logout_user
import os

 # from werkzeug.security import generate_password_hash

# from flask import render_template, redirect, url_for, request
# from flask_login import login_user

# from flask_login import LoginManager

# from flask_login import UserMixin  # 引入用户基类

# from flask import g
# from flask import render_template, url_for
# from werkzeug.security import generate_password_hash

# from flask import Flask, request, jsonify

# from flask import redirect, url_for
# from flask_login import logout_user
def get_articles():
    static_folder = os.path.join(app.root_path, 'static/save')  # static 文件夹的路径
    return [f[:-5] for f in os.listdir(static_folder) if f.endswith('.html')]
app = Flask(__name__)  # 创建 Flask 应用

app.secret_key = 'abc'  # 设置表单交互密钥

login_manager = LoginManager()  # 实例化登录管理对象
login_manager.init_app(app)  # 初始化应用
login_manager.login_view = 'login'  # 设置用户登录视图函数 endpoint


def add_filename_to_html(file_path):
    # 获取文件名
    file_name = os.path.basename(file_path)

    # 打开并读取原始HTML文件
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()

    # 在文件开头添加 <h2>文件名</h2>
    modified_content = f'<h2>{file_name}</h2>\n' + content

    # 将修改后的内容写回文件
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(modified_content)
USERS = []

input = open("data.txt", "rb")
USERS = pickle.load(input)
input.close()
@app.route('/photo')
def photo():
    return app.send_static_file('jmh.jpg')

@app.route('/read')
def read():
    articles = get_articles()  # 获取所有文章文件名
    if current_user.is_authenticated:
        name = current_user.username
    else:
        name="0"
    return render_template('articles.html', articles=articles,name=name)

@app.route('/api/users/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    global USERS
    user_to_delete = next((user for user in USERS if str(user['id']) == user_id), None)

    if not user_to_delete:
        return jsonify({"error": "用户不存在"}), 404

    if user_to_delete['name'] == 'admin':
        return jsonify({"error": "无法删除管理员"}), 403

    USERS = [user for user in USERS if str(user['id']) != user_id]
    return jsonify({"message": f"用户 {user_to_delete['name']} 已删除", "users": USERS})



@app.route('/api/users', methods=['GET'])
def get_users():
    usernames = [{"id": user["id"], "name": user["name"]} for user in USERS]
    return jsonify({"users": usernames})

@app.route('/article/<filename>')
def article(filename):
    # 假设文章文件都保存在 static 文件夹下
    return send_from_directory(os.path.join(app.root_path, 'static/save'), filename+".html")
def create_user(user_name, password):
    """创建一个用户"""
    user = {
        "name": user_name,
        "password": generate_password_hash(password),
        "id": uuid.uuid4()
    }
    USERS.append(user)
    output = open("data.txt", "wb")
    pickle.dump(USERS, output)
    output.close()


def get_user(user_name):
    """根据用户名获得用户记录"""
    for user in USERS:
        if user.get("name") == user_name:
            return user
    return None





class User(UserMixin):
    """用户类"""

    def __init__(self, user):
        self.username = user.get("name")
        self.password_hash = user.get("password")
        self.id = user.get("id")

    def verify_password(self, password):
        """密码验证"""
        if self.password_hash is None:
            return False
        return check_password_hash(self.password_hash, password)

    def get_id(self):
        """获取用户ID"""
        return self.id

    @staticmethod
    def get(user_id):

        """根据用户ID获取用户实体，为 login_user 方法提供支持"""
        if not user_id:
            return None
        for user in USERS:
            if user.get('id') == user_id:
                return User(user)
        return None


@login_manager.user_loader  # 定义获取登录用户的方法
def load_user(user_id):
    return User.get(user_id)





# ...

class LoginForm(FlaskForm):
    """登录表单类"""
    username = StringField('用户名', validators=[DataRequired()])
    password = PasswordField('密码', validators=[DataRequired()])




@app.before_request
def add_global_login_status():
    """增加全局变量 is_logged_in"""
    g.is_logged_in = current_user.is_authenticated

# ...
@app.route('/login/', methods=('GET', 'POST'))  # 登录
def login():
    form = LoginForm()
    emsg = None
    if form.validate_on_submit():
        user_name = form.username.data
        password = form.password.data
        user_info = get_user(user_name)  # 从用户数据中查找用户记录
        if user_info is None:
            emsg = "用户名或密码密码有误"
        else:
            user = User(user_info)  # 创建用户实体
            if user.verify_password(password):  # 校验密码
                login_user(user)  # 创建用户 Session
                return redirect(request.args.get('next') or url_for('main'))
            else:
                emsg = "用户名或密码密码有误"
    return render_template('index_login.html', form=form, emsg=emsg)



# ...
# tasks = []
# input_task = open("task.txt", "rb")
# tasks = pickle.load(input_task)
# input_task.close()




# 定义保存目录
SAVE_DIR = "static/save"

# 确保保存目录存在
if not os.path.exists(SAVE_DIR):
    os.makedirs(SAVE_DIR)
@app.route('/upload/', methods=['POST'])
def upload_file():
    try:

        # 获取上传的文件
        file = request.files.get('upload')
        if not file:
            return jsonify({"uploaded": 0, "error": {"message": "未选择文件"}})

        # 检查文件类型（可选）
        if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
            return jsonify({"uploaded": 0, "error": {"message": "文件类型不支持"}})

        # 保存文件
        upload_path = 'static/uploaded_images'  # 定义保存路径
        if not os.path.exists(upload_path):
            os.makedirs(upload_path)

        file_path = os.path.join(upload_path, file.filename)
        file.save(file_path)
        # 返回成功响应
        return jsonify({"uploaded": 1, "url": f"/{file_path}"})
    except Exception as e:
        # 处理错误
        return jsonify({"uploaded": 0, "error": {"message": str(e)}})

@app.errorhandler(404)  # 传入错误码作为参数状态
def error_date(error):  # 接受错误作为参数
    return render_template("404.html"), 404

@app.route("/conrad", methods=['GET', 'POST'])
def conrad():
    return render_template("conrad.html")

@app.route("/en", methods=['GET', 'POST'])

def en():
    if g.is_logged_in:
        name = current_user.username
    else:
        name= '0'
    articles = get_articles()  # 获取所有文章文件名

    return render_template("index_en.html",articles=articles, name=name)

@app.route('/save', methods=['POST'])
def save_content():
    try:
        data = request.get_json()
        title = data.get('title', '').strip()
        title = "".join(c if c.isalnum() or c in " _-" else "_" for c in title)
        content = data.get('content', '')
        name=current_user.username
        content ="""<!DOCTYPE HTML>
<html>

<head>
  <title>Engineer hub</title>
  <meta name="description" content="website description" />
  <meta name="keywords" content="website keywords, website keywords" />
  <meta http-equiv="content-type" content="text/html; charset=UTF-8" />
  <link rel="stylesheet" type="text/css" href="../static/css/style.css" />
  <!-- modernizr enables HTML5 elements and feature detects -->
  <script type="text/javascript" src="../static/js/modernizr-1.5.min.js"></script>
</head>

<body>
  <div id="main">
    <header>
      <div id="logo"><h1>Engineer_<a href="#">hub</a></h1></div>
      <nav>
        <ul class="lavaLampWithImage" id="lava_menu">
          <li class="current"><a href="/">Home</a></li>

        </ul>
      </nav>
    </header>
    <div id="site_content">
      <div id="sidebar_container">
        <div class="sidebar">
          <h3>Latest News</h3>
          <h4>New Website Launched</h4>
          <h5>January 1st, 2025</h5>
          <p>2025 sees the redesign of our website. Take a look around and let us know what you think.<br/><a href="/">Read more</a></p>
        </div>

      </div>
      <div id="content">\n"""+"<h2>" + title + "</h2>\n"+"<h3>" + "By:" + name + "</h3>\n<h4>" + content + """</h4>\n</div>
    </div>

  </div>
  <!-- javascript at the bottom for fast page loading -->
  <script type="../static/text/javascript" src="../static/js/jquery.min.js"></script>
  <script type="../static/text/javascript" src="../static/js/jquery.easing.min.js"></script>
  <script type="../static/text/javascript" src="../static/js/jquery.lavalamp.min.js"></script>
  <script type="../static/text/javascript" src="../static/js/jquery.kwicks-1.5.1.js"></script>
  <script type="../static/text/javascript">
    $(document).ready(function() {
      $('#images').kwicks({
        max : 600,
        spacing : 2
      });
    });
  </script>
  <script type="text/javascript">
    $(function() {
      $("#lava_menu").lavaLamp({
        fx: "backout",
        speed: 700
      });
    });

    var d = new Date();
    document.getElementById('year').innerHTML = d.getFullYear();
  </script>
</body>
</html>
"""


        # 获取前端发送的内容
        # 确定保存文件的编号
        existing_files = os.listdir(SAVE_DIR)
        existing_files = [f for f in existing_files if f.endswith('.html')]
        new_file_number = len(existing_files) + 1
        new_file_name = f"{title}.html"
        new_file_path = os.path.join(SAVE_DIR, new_file_name)


        if title:
        # 保存内容到新文件
            with open(new_file_path, 'w', encoding='utf-8') as file:
                file.write(content)
        if not title:
            return jsonify({"success": False, "message": "标题或内容不能为空"})
        # 返回成功信息
        return jsonify({'success': True, 'filename': new_file_name})
    except Exception as e:
        # 错误处理
        return jsonify({'success': False, 'message': str(e)})


    # 获取 save_images 文件夹中的所有文件和子文件夹



def get_file_tree(path):
    file_tree = {}
    for root, dirs, files in os.walk(path):
        for name in files:
            subdir = os.path.relpath(root, path)
            if subdir == ".":
                subdir = ""
            if subdir not in file_tree:
                file_tree[subdir] = []
            file_tree[subdir].append(name)
    return file_tree


@app.route("/", methods=['GET', 'POST'])

def main():
    if g.is_logged_in:
        name = current_user.username
    else:
        name= '0'
    articles = get_articles()  # 获取所有文章文件名

    return render_template("index.html",articles=articles, name=name)


completed_tasks = []
user_completed_tasks = []


# 番茄钟
# @app.route('/timer')
# @login_required
# def timer():
#     return render_template('index_3.html')
#
#
@app.route('/get_file_tree')
def get_file_tree_json():
    folder_path = r"static\uploaded_images"

    if not os.path.exists(folder_path):
        print("(file not found)")
        return jsonify([])  # 文件夹不存在时返回空列表

    file_tree = get_file_tree(folder_path)
    return jsonify(file_tree)
@app.route('/write')
@login_required
def write():
    if g.is_logged_in:
        name = current_user.username
    else:
        name= '0'
    file_tree = get_file_tree(r"static\uploaded_images")
    with open('./static/name.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
        list=data.get('id', [])
    response = make_response(render_template('dashboard.html',name=name,file_tree=file_tree))
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, private'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response



# @app.route("/update", methods=['POST'])
# @login_required
# def update_website():
#     name = current_user.username
#     task_index = int(request.form.get("index"))
#     user_completed_tasks.append({"task": tasks[task_index]["task"], "user": name})
#     del tasks[task_index]
#     return jsonify({"success": True})





# ...
@app.route('/logout')  # 登出
@login_required
def logout():
    logout_user()
    return redirect(url_for('main'))
# 文件路径
JSON_FILE_PATH = os.path.join(app.static_folder, 'name.json')

# 读取 JSON 文件
def read_json():
    with open(JSON_FILE_PATH, 'r') as f:
        return json.load(f)

# 写入 JSON 文件
def write_json(data):
    with open(JSON_FILE_PATH, 'w') as f:
        json.dump(data, f, indent=4)

@login_required
@app.route('/manage', methods=['GET'])
def manage():
    if g.is_logged_in:
        name = current_user.username
    else:
        name= '0'
    usernames = [user.get("name") for user in USERS]
    return render_template("tables.html", name=name, usernames=usernames)

@login_required
@app.route('/add', methods=['GET'])
def add():
    with open('./static/name.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
        list=data.get('id', [])
    if g.is_logged_in:
        name = current_user.username
    else:
        name= '0'
    if name not in list:
        return redirect(url_for('main'))
    response = make_response(render_template('tables.html',name=name))
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, private'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

# 获取当前的 id 列表
@login_required
@app.route('/get_names', methods=['GET'])
def get_names():
    data = read_json()
    return jsonify(data)

# 添加新名字



@login_required
@app.route('/add_name', methods=['POST'])
def add_name():
    new_name = request.json.get('name')
    if new_name:
        if get_user(new_name)!=None:
            data = read_json()
            if new_name not in data["id"]:
                data['id'].append(new_name)
                write_json(data)
                return jsonify({"message": "Name added successfully!"}), 200
    return jsonify({"message": "Name not provided/Name not exist/Name already added"}), 400

# 删除名字
@login_required
@app.route('/delete_name', methods=['POST'])
def delete_name():
    name_to_delete = request.json.get('name')
    if name_to_delete:
        data = read_json()
        if name_to_delete in data['id']:
            data['id'].remove(name_to_delete)
            write_json(data)
            return jsonify({"message": f"Name {name_to_delete} deleted successfully!"}), 200
        else:
            return jsonify({"message": f"Name {name_to_delete} not found!"}), 404
    return jsonify({"message": "Name not provided!"}), 400

@app.route('/register', methods=['GET', 'POST'])
def register():
    repeat = False
    display = False
    if request.method == 'POST':
        username = request.form.get("username")
        password = request.form.get("password")
        for user in USERS:
            if user["name"] == username:
                repeat = True
                display = True
                break
            else:

                repeat = False
                display = True
        if not repeat:
            create_user(username, password)
    return render_template("index_register.html", repeat=repeat, display=display)


# @app.route('/ranking', methods=['GET', 'POST'])
# @login_required
# def ranking():
#     name = current_user.username
#     ranking_list = []
#     input_ranking = open("ranking.txt", "rb")
#     ranking_list = pickle.load(input_ranking)
#     input_ranking.close()
#     initial_score = 0
#     for user in USERS:
#         output_ranking = open('ranking.txt', 'wb')
#         pickle.dump(ranking_list, output_ranking)
#         output_ranking.close()
#         ranking_list.append({"user": user["name"], "score": initial_score, "rank": 1})
#     for task in user_completed_tasks:
#         for user in ranking_list:
#             if task["user"] == user["user"]:
#                 user["score"] += 200
#     score_lst = []
#     for score in ranking_list:
#         score_lst.append(score["score"])
#     score_lst.sort(reverse=True)
#     for user in ranking_list:
#         user["rank"] = score_lst.index(user["score"]) + 1
#
#     return render_template("ranking.html", ranking_list=ranking_list, user_number=len(USERS) + 1, name=name)


if __name__ == '__main__':
    app.run(host='0.0.0.0')
    



