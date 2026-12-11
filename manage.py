from yaml import get_src_yaml, check_src_yaml, sl_src_yaml, update_yaml
from cli import cli_print, cli_table
from conf import get_aasy_config
import time
import difflib

# 应用概览
def app_overview_page():
    canc_code = get_aasy_config("cancel_code")
    
    yaml_data = get_src_yaml()
    if not yaml_data:
        return

    yaml_md = yaml_data["metadata"]
    yaml_cat = yaml_data["category"]
    yaml_app = yaml_data["app"]

    while True:
        # 表格1：元数据
        tab_cont = [yaml_md[i] for i in yaml_md]
        ''' 后续：把时间戳处理交给 init.py 的新函数处理，可自定义时间显示格式'''
        tab_cont[1] = time.strftime("%H:%M %d/%m/%Y", time.localtime(tab_cont[1]))
        tab_cont = [tab_cont]
        tab_1 = cli_table(
                head = [i for i in yaml_md],
                cont = tab_cont
                )
        
        # 表格2：应用分类计数
        cat_count = []
        tot_cat_count = 0
        for cat in yaml_cat:
            cat_count.append(0)
        for app in yaml_app:
            cat_id = yaml_app[app]["cat_id"]
            cat_count[cat_id] += 1
            tot_cat_count += 1
        '''
        # 表格2：模拟柱状图
        barc_onetwenty = tot_cat_count // 20
        barc_cat_count = []
        barc_tot_cat_count = f"■■■■■■■■■■■■■■■■■■■■ {tot_cat_count}"
        for cat in cat_count:
            barc = ""
            for times in range (0, cat // barc_onetwenty):
                barc += "■"
            while len(barc) < 20:
                barc += "□"
            barc_cat_count.append(f"{barc} {cat}")
        '''
        
        tab_cont = [[index + 1, cat, count] for (index, cat), count in zip(enumerate(yaml_cat), cat_count)]
        tab_cont += ["/d", [0, "Total", tot_cat_count]]
        tab_2 = cli_table(
                head = ["id", "category", "count"],
                cont = tab_cont
                )

        # 整合表格并打印
        tab_list = ["/cs", tab_1, tab_2]
        tab_amount = len(tab_list)
        cli_print(tab_list)
        
        # 询问是否继续
        if tot_cat_count == 0:
            cli_print(["", "No apps found.", "/ps"])
            return
        cli_print(["", "Enter id to view category details,", f"or enter {canc_code} to exit."])
        action = input().strip().lower()
        if action == canc_code:
            return
        try:
            action = int(action)
        except:
            continue
        if not 0 <= action <= len(yaml_cat):
            continue
        
        # 表格3：分类详情一览
        if action == 0:
            tab_title = "All Apps"
            tab_head = ["id", "app", "category"]
            tab_cont = [[index + 1, app, yaml_cat[yaml_app[app]["cat_id"]]] for index, app in enumerate(yaml_app)]
            tab_cont = []
            for index, cat in enumerate(yaml_cat):
                app_count = len(tab_cont)
                for app in yaml_app:
                    if yaml_app[app]["cat_id"] == index:
                        tab_cont.append([len(tab_cont) + 1, app, cat])
                # 如果一个分类中有至少一个应用，添加分隔线
                if len(tab_cont) > app_count:
                    tab_cont.append("/d")
        else:
            cat_name = yaml_cat[action - 1]
            tab_title = f"Apps from Category: {cat_name}"
            tab_head = ["id", "app"]
            tab_cont = []
            for app in yaml_app:
                if yaml_app[app]["cat_id"] == action - 1:
                    tab_cont.append([len(tab_cont) + 1, app])
        tab_3 = cli_table(
                title = tab_title,
                head = tab_head,
                cont = tab_cont
                )
                    
        # 打印表格
        cli_print(["/cs", tab_3, "", "/ps"])
    

# 应用搜索
def app_search_page():
    canc_code = get_aasy_config("cancel_code")
    
    yaml_data = get_src_yaml()
    if not yaml_data:
        return
    
    global yaml_app
    yaml_app = yaml_data["app"]

    while True:
        cli_print(["/cs", "Please enter the name of the app to search for.", f"or enter {canc_code} to exit."])
        app_name = input().strip()
        if app_name.lower() == canc_code:
            return
        results = search_app(app_name)
        # 无结果
        if not results:
            cli_print(["/cs", "No apps found.", "/ps"])
            break
        
        # 有结果，准备搜索结果表格
        tab_cont = [[index + 1, r] for index, r in enumerate(results)]
        result_tab = cli_table(
            title = f"Search Results for: {app_name}",
            head = ["id", "app"], 
            cont = tab_cont
            )
            
        cli_print(["/cs", result_tab, "/ps"])
        ''' 后续加入查看应用详情'''
    
    
    
    return

# 应用添加
def app_add_page():
    canc_code = get_aasy_config("cancel_code")
    
    yaml_data = get_src_yaml()
    if not yaml_data:
        return

    yaml_cat = yaml_data["category"]
    yaml_typ = yaml_data["codetype"]
    yaml_app = yaml_data["app"]
    yaml_url = yaml_data["url"]
    
    ''' app_name 新应用名称
    app_info 用于列表展示的新应用信息
    std_app_info 用于最终写入的标准格式的新应用信息，不包含应用名
    '''
    global app_name, app_info
    app_name = ""
    app_info = {"category": "", "codetype": ""}
    for url in yaml_url:
        app_info[url + " url"] = ""
    std_app_info = {}
    
    ''' 后续简化以下代码 '''
    
    
    # 询问应用名称
    while True:
        cli_print(["/cs", "Please enter the name of the new app.", "The name must be 2 ~ 64 characters long.", f"Enter {canc_code} to cancel."])
        app_name = input().strip()
        if app_name.lower() == canc_code:
            return
        if not 2 <= len(app_name) <= 64:
            continue
        # 确认是否已存在同名应用，有则提醒
        if {app_name} <= set(yaml_app):
            cli_print(["/cs", f"'{app_name}' already exists. It will be replaced. Continue? (y/n)"])
            if not input().strip().lower() == 'y':
                continue
        break
    
    # 准备分类表格
    tab = cli_table(
        title = "App Categories",
        head = ["id", "category"],
        cont = [[index + 1, cat] for index, cat in enumerate(yaml_cat)]
        )
    
    # 询问分类编号
    while True:
        cli_print(["/cs", app_info_tab(), tab, "Please enter the category id.", f"Enter {canc_code} to cancel."])
        app_cat = input().strip().lower()
        if app_cat == canc_code:
            return
        try:
            app_cat = int(app_cat)
        except:
            continue
        if not 1 <= app_cat <= len(yaml_cat):
            continue
            
        app_info["category"] = yaml_cat[app_cat - 1]
        std_app_info["cat_id"] = app_cat - 1
        break
    
    # 准备类型表格
    tab = cli_table(
        title = "App Code Types",
        head = ["id", "codetype"],
        cont = [[index + 1, typ] for index, typ in enumerate(yaml_typ)]
        )
        
    # 询问应用类型
    while True:
        cli_print(["/cs", app_info_tab(), tab, "Please enter the code type id.", f"Enter {canc_code} to cancel."])
        app_typ = input().strip().lower()
        if app_typ == canc_code:
            return
        try:
            app_typ = int(app_typ)
        except:
            continue
        if not 1 <= app_typ <= len(yaml_typ):
            continue
            
        app_info["codetype"] = yaml_typ[app_typ - 1]
        std_app_info["typ_id"] = app_typ - 1
        break
    
    # 询问 F-Droid, Github, 官网链接
    for url in yaml_url:
        while True:
            cli_print(["/cs", app_info_tab(), f"Please enter the {url} url; leave blank if none.", f"Enter {canc_code} to cancel."])
            app_url = input().strip()
            if app_url.lower() == canc_code:
                return
            if not app_url:
                break
            if not 8 <= len(app_url) <= 64:
                continue
            std_app_info[url] = app_url
            app_info[url + " url"] = app_url
            break
    
    # 最终确认
    cli_print(["/cs", app_info_tab(), "Please confirm the details above are correct. (y/n)"])
    if not input().strip().lower() == 'y':
        cli_print(["/cs", "Canceled.", "/ps"])
        return
    
    # 更新yaml_data
    yaml_data["app"][app_name] = std_app_info
    update_yaml(yaml_data)
    cli_print(["/cs", "Success.", "/ps"])
    return
    
# app_add_page() 生成新应用信息表格
''' 后续改成通用函数，输入app字典生成表格'''
def app_info_tab():
    tab_cont = []
    for key, val in app_info.items():
        tab_cont.append([key, val])
        # 在codetype行后添加分隔线
        if key == "codetype":
            tab_cont.append("/d")
    tab = cli_table(
        head = ["name", app_name],
        title = "New App Details",
        cont = tab_cont
        )
    return tab

# 搜索应用
def search_app(app_name: str):
    substr_mat = []
    for app in yaml_app:
        if app_name.casefold() in app.casefold():
            substr_mat.append(app)
    app_map = {app.casefold(): app for app in yaml_app}
    fuzzy_mat = difflib.get_close_matches(app_name, app_map.keys())
    fuzzy_mat = [app_map[f] for f in fuzzy_mat]
    matches = substr_mat + fuzzy_mat
    
    # 去重
    matches = list(set(matches))
    # 按长度排序
    matches = sorted(matches, key = lambda m: len(m))
    return matches