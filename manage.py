from yaml import get_src_yaml, check_src_yaml, sl_src_yaml
from cli import cli_print, cli_table
from init import get_aasy_config
import time

# 应用概览
def app_overview():
    yaml_data = get_src_yaml()
    if not yaml_data:
        return
    
    yaml_md = yaml_data["metadata"]
    yaml_cat = yaml_data["category"]
    yaml_app = yaml_data["app"]
    
    # 表格1：元数据
    tab1_head = [i for i in yaml_md]
    tab1_cont = [yaml_md[i] for i in yaml_md]
    tab1_cont[1] = time.strftime("%H:%M %d/%m/%Y", time.localtime(tab1_cont[1]))
    tab1_cont = [tab1_cont]
    # 表格2：分类计数
    tab2_head = ["category", "count"]
    cat_count = []
    for i in yaml_cat:
        cat_count.append(0)
    for i in yaml_app:
        cat_id = yaml_app[i]["cat_id"]
        cat_count[cat_id] += 1
    tab2_cont = [[cat, count] for cat, count in zip(yaml_cat, cat_count)]
    
    # 整合表格
    tab_list = [cli_table(head = tab1_head, cont = tab1_cont), cli_table(head = tab2_head, cont = tab2_cont)]
    tab_amount = len(tab_list)
    cli_print(tab_list + ["", "Show more? (y/n)"])
    action = input().strip().lower()
    if action != "y":
        return
    
    # 附加表格：各分类应用一览
    for cat_index, cat_name in enumerate(yaml_cat):
        tab_head = [cat_name]
        tab_cont = []
        for app in yaml_app:
            if yaml_app[app]["cat_id"] == cat_index:
                tab_cont.append([app])
        if tab_cont:
            tab_list.append(cli_table(head = tab_head, cont = tab_cont))
    if not len(tab_list) > tab_amount:
        tab_list.append("\nNo more details.")
    cli_print(["/cs"] + tab_list + ["", "/ps"])

# 应用搜索
def app_search():
    return

# 应用添加
def app_add():
    canc_code = get_aasy_config("cancel_code")
    
    # 用一个变量和一个字典存储新应用信息
    global app_name, app_info
    app_name = ""
    app_info = {"category": "", "codetype": "", "f-droid url": "", "github url": "", "official url": ""}
    # 输入应用名称
    while True:
        cli_print(["/cs", "Please enter the name of the new app.", "The name must be 2 ~ 64 characters long.", f"Enter {canc_code} to cancel."])
        app_name = input().strip()
        if app_name == canc_code:
            return
        if 2 <= len(app_name) <= 64:
            break
    
    yaml_data = get_src_yaml()
    if not yaml_data:
        return
    # 获取category列表
    cat_list = yaml_data["category"]
    cli_print(["/cs", app_info_tab(), cli_table(head = ["id", "category"], title = "App Categories", cont = [[index, cat] for index, cat in enumerate(cat_list)]), "Please enter the category ID to which the new app belongs."])
    input() # 这里继续
    
    
    
    
    return
    
# 生成新应用信息表格
def app_info_tab():
    tab = cli_table(head = ["name", app_name], title = "New App Details", cont = [[key, val] for key, val in app_info.items()])
    return tab