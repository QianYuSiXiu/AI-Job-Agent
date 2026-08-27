# 统一异常处理函数
# 这样不需要每个Node都try-except，抛出异常，直接封装

def handle_agent_error(node_name, error):

    print("====================")
    print(f"{node_name}发生异常")
    print(error)
    print("====================")

    return {
        "error_message":
            f"{node_name}执行失败:{str(error)}"
    }