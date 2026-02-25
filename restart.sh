#!/bin/bash

# 提示输入密码，并使用 sudo 执行 systemctl 命令
sudo systemctl restart myproject.service
sudo service nginx restart
if sudo systemctl restart myproject.service; then
    echo "myproject.service 重启成功"
else
    echo "myproject.service 重启失败"
    exit 1
fi

# 执行第二个命令并检查是否成功
if sudo service nginx restart; then
    echo "nginx 重启成功"
else
    echo "nginx 重启失败"
    exit 1
fi

# 脚本完成后退出
exit 0
