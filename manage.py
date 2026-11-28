from yaml import get_src_yaml, check_src_yaml, sl_src_yaml
from cli import cli_print, cli_table
import time

# 应用概览
def app_overview():
    yaml_data = get_src_yaml()
    if not yaml_data:
        return
    #print(yaml_data)
    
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
    return