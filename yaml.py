from ruamel.yaml import YAML
from conf import get_aasy_config
import os, re
from cli import cli_print,cli_exit, cli_table
from tool import get_timestamp

# 读取应用来源yaml文件。若有误返回False
def get_src_yaml():
    global src_yaml_path
    src_yaml_path = get_aasy_config("src_yaml_path")
    
    # 先检查yaml文件
    error_report = check_src_yaml()
    if error_report:
        # 有误，返回空值
        show_yaml_error(error_report)
        sl_src_yaml()
        return
    else:
        # 无误，返回yaml内容
        yaml = YAML(typ="safe")
        src_yaml_path = get_aasy_config("src_yaml_path")
        with open(src_yaml_path, "r", encoding="utf-8") as f:
            yaml_data = yaml.load(f)
        return yaml_data
        
# 检查yaml完整性
def check_src_yaml():
    # 1. 文件不存在
    if not os.path.exists(src_yaml_path):
        return [1]
    
    # 读取yaml以继续检查内容
    yaml = YAML(typ="safe")
    try:
        with open(src_yaml_path, "r", encoding="utf-8") as f:
            yaml_data = yaml.load(f)
    except Exception:
        # 2. yaml解析出错
        return [2]
    
    # 3. yaml内容出错，此时返回是一个长度为3的列表，三项分别为：错误信号3、期望值、实际值
    ''' yaml = {...} 键与值类型完全匹配'''
    target = yaml_data
    expected = {
        "metadata": dict,
        "category": list,
        "codetype": list,
        "url": list,
        "app": dict
        }
        
    if not isinstance(target, dict):
        # 返回报告
        required = {}
        for key, val in expected.items():
            required[key] = val.__name__
        actual = type(target).__name__
        
        return [3, required, actual]
    if not (target and expected.keys() == target.keys() and (all(isinstance(target[key], expected[key]) for key in expected))):
        # 返回报告
        required = {}
        for key, val in expected.items():
            required[key] = val.__name__
        actual = {}
        for key, val in target.items():
            actual[key] = type(val).__name__

        return [3, required, actual]
        
    ''' "metadata": {...} 至少包含author, update_time键'''
    target = yaml_data["metadata"]
    expected = ["author", "update_time"]
    if not set(expected) <= target.keys():
        # 返回报告
        required = f"metadata must include {list(expected)}."
        actual = [key for key in target.keys()]
        return [3, required, actual]
        
    ''' "category": [...] 项数 >= 2
        "codetype": [...] 项数 >= 2
        "url": [...] 项数 >= 2
    '''
    min_list = [2, 2, 2]
    target_list = ["category", "codetype", "url"]
    for target, min_count in zip(target_list, min_list):
        if len(yaml_data[target]) < min_count:
            # 返回报告
            required = {}
            for target, min_count in zip(target_list, min_list):
                required[target] = min_count
            actual = {}
            for target in (target_list):
                actual[target] = len(yaml_data[target])
            return [4, required, actual]
        
    ''' "app": {"app_name": {...}} 是字典，至少包含cat_id, typ_id键，且对应值在范围内 '''
    target = yaml_data["app"]
    expected = ["cat_id", "typ_id"]
    max_id_list = [len(yaml_data["category"]) - 1, len(yaml_data["codetype"]) - 1]
    for app_name, attr in target.items():
        if not isinstance(attr, dict):
            # 返回报告
            required = "Attributes of each app must be dict."
            actual = f"Attributes of {app_name} is a(n) {type(attr).__name__}."
            return [3, required, actual]
        if not set(expected) <= attr.keys():
            # 返回报告
            required = f"Attributes of each app must include {expected}."
            actual = f"Attribute(s) of {app_name}: {[key for key in attr.keys()]}."
            return [3, required, actual]

        for exp, max_id_count in zip(expected, max_id_list):
            exp_id = attr[exp]
            if not (isinstance(exp_id, int) and 0 <= exp_id <= max_id_count):
                # 返回报告
                required = {}
                for exp, max_id_count in zip(expected, max_id_list):
                    required[exp] = f"[0, {max_id_count}]"
                actual = {}
                for exp in (expected):
                    exp_id = attr[exp]
                    actual[exp] = exp_id
                error_app = app_name
                
                return [5, required, actual, error_app]

            
    # 检查无误
    return

# 显示yaml错误详情
def show_yaml_error(report: list):
    signal = report[0]
    title_above_2 = f"'{src_yaml_path}' content error."
    if signal == 1:
        info = f"'File {src_yaml_path}' not found."
    if signal == 2:
        info = f"Unable to parse file '{src_yaml_path}'."
    if signal == 3:
        info = cli_table(head = ["required", report[1]], title = title_above_2, cont = [["actual", report[2]]])
    if signal == 4:
        tab_head = ["required"]
        for key, val in report[1].items():
            tab_head.append(f"len({key}) >= {val}")
        tab_cont = ["actual"]
        for key, val in report[2].items():
            tab_cont.append(f"len({key}) = {val}")
        info = cli_table(head = tab_head, title = title_above_2, cont = [tab_cont])
    if signal == 5:
        tab_head = ["required"]
        for key, val in report[1].items():
            tab_head.append(f"{key} = {val}")
        tab_cont = ["actual"]
        for key, val in report[2].items():
            tab_cont.append(f"{key} = {val}")
        info = cli_table(head = tab_head, title = f"{title_above_2}\napp: {report[3]}", cont = [tab_cont])
        
    cli_print(["/cs"] + [info])
    
# 没有可用的应用来源yaml文件，备份旧的&创建新的。
def sl_src_yaml():
    bad_yaml_path = get_aasy_config("bad_yaml_path")
    
    # 这里询问用户是否继续
    cli_print(["", f"A valid '{src_yaml_path}' file is required.", f"Would you like to create a new '{src_yaml_path}' file?", f"If one already exists, the original one will be renamed to '{bad_yaml_path}'.", "(y/n)"])
    if not input().strip().lower() == 'y':
        return
        
    # 检查文件是否存在
    if os.path.exists(src_yaml_path):
        # A. 备份旧的
        try:
            os.replace(src_yaml_path, bad_yaml_path)
        except:
            cli_print(["/cs", f"Unable to rename {src_yaml_path}."])
            return
        
    # B. 创建新的
    yaml_data = get_aasy_config("src_yaml_template")
    yaml = YAML()
    
    # 要求用户先输入名称
    canc_code = get_aasy_config("cancel_code")
    while True:
        cli_print(["/cs", "Please provide a name for creating the new file.", "You may use uppercase and lowercase letters and numbers; the name must be 2 ~ 16 characters long.", f"Enter {canc_code} to cancel."])
        md_author = input().strip()
        if md_author.lower() == canc_code:
            return
        # 满足条件，继续
        if re.fullmatch(r'[a-zA-Z0-9]{2,16}', md_author):
            break
    
    # 完善metadata信息并写入yaml文件
    yaml_data["metadata"]["author"] = md_author
    update_yaml(yaml_data)


# 把当前的yaml_data写入yaml文件
def update_yaml(yaml_data: dict):
    yaml = YAML()
    
    # 更新时间
    yaml_data["metadata"]["update_time"] = get_timestamp()
    
    # 应用排序：把yaml_data["app"]的每个键值对通过items()拆开为(应用名, 详情)二元组，使用每个二元组的第0项（即原字典的键）小写来排序，最后合并二元组列表为字典
    yaml_data["app"] = dict(sorted(yaml_data["app"].items(), key = lambda item: item[0].casefold()))

    # 写入新文件
    with open(src_yaml_path, 'w', encoding = 'utf-8') as f:
        yaml.dump(yaml_data, f)