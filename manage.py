from yaml import get_src_yaml, check_src_yaml, sl_src_yaml, update_yaml
from cli import cli_print, cli_table
from conf import get_aasy_config
from tool import get_strftime, get_matches

# 初始化
def manage_init(act: int):
    # 尝试获取yaml文件内容
    global yaml_data
    yaml_data = get_src_yaml()
    if not yaml_data:
        return
    
    global canc_code, yaml_md, yaml_cat, yaml_typ, yaml_url, yaml_app
    canc_code = get_aasy_config("cancel_code")
    yaml_md = yaml_data["metadata"]
    yaml_cat = yaml_data["category"]
    yaml_typ = yaml_data["codetype"]
    yaml_url = yaml_data["url"]
    yaml_app = yaml_data["app"]
    
    # 跳转对应页面
    if act == 1:
        app_overview_page()
    elif act == 2:
        app_search_page()
    elif act == 3:
        app_add_page()
        
# 应用概览
def app_overview_page():
    while True:
        # 表格1：元数据
        tab_cont = [yaml_md[i] for i in yaml_md]
        tab_cont[1] = get_strftime(tab_cont[1])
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
        tab_cont = [[index + 1, cat, count] for (index, cat), count in zip(enumerate(yaml_cat), cat_count)]
        tab_cont += ["/d", [0, "Total", tot_cat_count]]
        tab_2 = cli_table(
                head = ["id", "category", "count"],
                cont = tab_cont
                )
                
        tab_2_len = len(tab_cont)

        # 整合表格并打印，询问是否继续
        while True:
            cli_print([
                "/cs",
                tab_1,
                tab_2
                ])
            if tot_cat_count == 0:
                cli_print([
                "",
                "No apps found.",
                "/ps"
                ])
                return
            cli_print([
                "",
                "Enter id to view category details,",
                f"or enter {canc_code} to exit."
                ])
            act = input().strip().lower()
            if act == canc_code or not act:
                return
            try:
                act = int(act)
            except:
                continue
            if not 0 <= act <= tab_2_len:
                continue
        
            # 表格3：分类详情一览
            if act == 0:
                tab_title = "All Apps"
                tab_head = ["id", "app", "category"]
                tab_cont = [[index + 1, app, yaml_cat[yaml_app[app]["cat_id"]]] for index, app in enumerate(yaml_app)]
                tab_cont = []
                
                row_num = 1
                for index, cat in enumerate(yaml_cat):
                    app_count = len(tab_cont)
                    for app in yaml_app:
                        if yaml_app[app]["cat_id"] == index:
                            tab_cont.append([row_num, app, cat])
                            row_num += 1
                    # 如果一个分类中有至少一个应用，添加分隔线
                    if len(tab_cont) > app_count:
                        tab_cont.append("/d")
            else:
                cat_name = yaml_cat[act - 1]
                tab_title = f"Apps from Category: {cat_name}"
                tab_head = ["id", "app"]
                tab_cont = []
                for app in yaml_app:
                    if yaml_app[app]["cat_id"] == act - 1:
                        tab_cont.append([len(tab_cont) + 1, app])
            tab_3 = cli_table(
                    title = tab_title,
                    head = tab_head,
                    cont = tab_cont
                    )
            
            tab_3_app = [row[1] for row in tab_cont if not row == "/d"]
            tab_3_len = len(tab_3_app)
                        
            # 打印表格，询问是否继续
            while True:
                cli_print([
                    "/cs",
                    tab_3,
                    "",
                    "Enter id to view app details,",
                    f"or enter {canc_code} to exit."
                    ])
                act = input().strip().lower()
                if act == canc_code or not act:
                    break
                try:
                    act = int(act)
                except:
                    continue
                if not 1 <= act <= tab_3_len:
                    continue
                    
                # 显示应用详情
                app_name = tab_3_app[act - 1]
                app_detail = {app_name: yaml_app[app_name]}
                cli_print([
                    "/cs",
                    app_info_tab(app_detail),
                    "/ps"
                    ])

# 应用搜索
def app_search_page():
    while True:
        cli_print([
            "/cs",
            "Please enter the name of the app to search for.",
            f"or enter {canc_code} to exit."
            ])
        app_name = input().strip()
        if app_name.lower() == canc_code or not app_name:
            return
        results = search_app(app_name)
        # 无结果
        if not results:
            cli_print([
                "/cs",
                "No apps found.",
                "/ps"
                ])
            continue
        
        # 有结果，准备搜索结果表格
        tab_cont = [[index + 1, r] for index, r in enumerate(results)]
        result_tab = cli_table(
            title = f"Search Results for: {app_name}",
            head = ["id", "app"], 
            cont = tab_cont
            )
            
        result_tab_len = len(tab_cont)
        result_tab_app = [row[1] for row in tab_cont]
        
        # 显示结果，询问是否继续
        while True:
            cli_print([
                "/cs",
                result_tab,
                "Enter id to view app details,",
                f"or enter {canc_code} to exit."
                ])
            act = input().strip().lower()
            if act == canc_code or not act:
                break
            try:
                act = int(act)
            except:
                continue
            if not 1 <= act <= result_tab_len:
                continue
                
            # 显示应用详情
            app_name = result_tab_app[act - 1]
            app_detail = {app_name: yaml_app[app_name]}
            cli_print([
                "/cs",
                app_info_tab(app_detail),
                "/ps"
                ])

# 应用添加
def app_add_page():
    ''' 后续简化以下代码 '''
    # 询问应用名称
    while True:
        cli_print([
            "/cs",
            "Please enter the name of the new app.",
            "The name must be 2 ~ 64 characters long.",
            f"Enter {canc_code} to cancel."
            ])
        app_name = input().strip()
        '''调试功能：跳过应用添加，直接执行更新'''
        if app_name.lower() == "/update":
            update_yaml(yaml_data)
            update_md()
            return
        if app_name.lower() == canc_code or not app_name:
            return
        if not 2 <= len(app_name) <= 64:
            continue
        # 确认是否已存在同名应用，有则提醒
        if {app_name} <= set(yaml_app):
            cli_print([
                "/cs",
                f"'{app_name}' already exists. It will be replaced. Continue? (y/n)"
                ])
            if not input().strip().lower() == 'y':
                continue
        break
        
    # 根据输入的应用名app_name初始化新应用信息字典app_info
    app_info = {app_name: {}}
    
    # 准备分类表格，询问分类编号
    tab = cli_table(
        title = "App Categories",
        head = ["id", "category"],
        cont = [[index + 1, cat] for index, cat in enumerate(yaml_cat)]
        )
    
    while True:
        cli_print([
            "/cs",
            app_info_tab(app_info),
            tab,
            "Please enter the category id.",
            f"Enter {canc_code} to cancel."
            ])
        app_cat = input().strip().lower()
        if app_cat == canc_code:
            return
        try:
            app_cat = int(app_cat)
        except:
            continue
        if not 1 <= app_cat <= len(yaml_cat):
            continue
        app_info[app_name]["cat_id"] = app_cat - 1
        break
    
    # 准备类型表格，询问应用类型
    tab = cli_table(
        title = "App Code Types",
        head = ["id", "codetype"],
        cont = [[index + 1, typ] for index, typ in enumerate(yaml_typ)]
        )
        
    while True:
        cli_print([
            "/cs",
            app_info_tab(app_info),
            tab,
            "Please enter the code type id.",
            f"Enter {canc_code} to cancel."
            ])
        app_typ = input().strip().lower()
        if app_typ == canc_code:
            return
        try:
            app_typ = int(app_typ)
        except:
            continue
        if not 1 <= app_typ <= len(yaml_typ):
            continue
        app_info[app_name]["typ_id"] = app_typ - 1
        break
    
    # 询问F-Droid, Github和官网链接
    for url in yaml_url:
        while True:
            cli_print([
                "/cs",
                app_info_tab(app_info),
                f"Please enter the {url} url; leave blank if none.",
                f"Enter {canc_code} to cancel."
                ])
            app_url = input().strip()
            if app_url.lower() == canc_code:
                return
            if not app_url:
                break
            if not 8 <= len(app_url) <= 64:
                continue
            app_info[app_name][url] = app_url
            break
            
    # 应当至少输入一条链接，否则取消
    if not len(app_info[app_name]) > 2:
        cli_print(["/cs", "Canceled.", "You should at least enter one url.", "/ps"])
        return
    
    # 最终确认
    cli_print([
        "/cs",
        app_info_tab(app_info),
        "Please confirm the details above are correct. (y/n)"
        ])
    if not input().strip().lower() == 'y':
        cli_print([
            "/cs",
            "Canceled.",
            "/ps"
            ])
        return
    
    # 更新yaml_data
    yaml_data["app"][app_name] = app_info[app_name]
    update_yaml(yaml_data)
        
    # 更新README.md
    update_md()
    
    cli_print([
    "/cs",
    "Success.",
    "/ps"
    ])
    
    return
    
# 生成应用信息表格
'''
输入字典格式同yaml应用字典格式：
app_info = {app_name: {"cat_id": ..., "typ_id": ..., ...}}
实例化之前需要有全局变量yaml_cat和yaml_typ
'''
def app_info_tab(info: dict):
    (name, detail), = info.items()
    tab_cont = []
    
    # 添加category行和code type行
    attr_map = {
        "cat_id": ["category", yaml_cat],
        "typ_id": ["code type", yaml_typ]
        }
    
    for attr, row in attr_map.items():
        try:
            row_name = row[0]
            row_cont = row[1][detail[attr]]
            tab_cont.append([row_name, row_cont])
        except KeyError:
            continue
        
    # 在codetype行后添加分隔线
    tab_cont.append("/d")
    
    # 添加其他行
    for attr, val in detail.items():
        if not attr in attr_map.keys():
            tab_cont.append([attr, val])
        
    tab = cli_table(
        head = ["name", name],
        title = "App Details",
        cont = tab_cont
        )
    return tab

# 搜索应用
def search_app(name: str):
    if not name:
        return []
    
    app_list = [app for app in yaml_app]
    matches = get_matches(name, app_list)

    # 最多保留前20项
    matches = [m for index, m in enumerate(matches) if index < 20]
    
    return matches

# 更新README.md
def update_md():
    # 重新给yaml_app赋值以刷新变更
    yaml_app = yaml_data["app"]
    
    # 标题部分
    title = [
        "## Open-Source Apps Preview",
        "\n",
        "### Contents",
        "\n"
        ]
    
    # 目录部分
    contents = []
    for cat in yaml_cat:
        std_cat = ""
        for char in cat:
            if not char.strip():
                std_cat += "-"
            else:
                std_cat += char.lower()
        contents += [f"* [{cat}](#{std_cat})"]
        contents.append("\n")
        
    # 主体部分
    main = []
    app_amount = 0
    
    for index, typ in enumerate(yaml_typ):
        if typ == "open":
            target_typ_id = index
            break
            
    for index, cat in enumerate(yaml_cat):
        # 分类名做小标题
        main += [f"### {cat}", "\n", "[Back to Top](#contents)", "\n"]

        for app in yaml_app:
            cat_id = yaml_app[app]["cat_id"]
            typ_id = yaml_app[app]["typ_id"]
            if cat_id == index and typ_id == target_typ_id:
                app_amount += 1
                # 添加应用
                main += [f"| {app_amount} | {app} |", "\n", "| - | - |"]
                for attr_id, attr in enumerate(yaml_app[app]):
                    if attr_id > 1:
                        attr_name = attr.upper()
                        attr_cont = yaml_app[app][attr]
                        main += f"\n| {attr_name} | {attr_cont}"
                main.append("\n\n")
    
    # 合并三部分
    new_sec_list = title + contents + main
    
    # 转化为字符串
    new_sec = ""
    for row in new_sec_list:
        new_sec += row
    
    # 获取原README文档路径
    plain_readme_path = get_aasy_config("plain_readme_path")
    
    # 拼接内容
    with open(plain_readme_path, "r", encoding="utf-8") as f:
        base_sec = f.read()
        
    full_sec = base_sec + new_sec
    
    # 写入README.md
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(full_sec)