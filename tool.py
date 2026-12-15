import time
import difflib

def get_strftime(timestamp: int):
    strftime = time.strftime("%H:%M %d/%m/%Y", time.localtime(timestamp))
    return strftime
    
def get_timestamp():
    timestamp = int(time.time())
    return timestamp
    
def get_matches(name: str, cont: list):
    substr_mat = []
    cont_map = {item.casefold(): item for item in cont}
    
    for item in cont_map:
        if name.casefold() in item:
            substr_mat.append(cont_map[item])
    fuzzy_mat = difflib.get_close_matches(name, cont_map.values())
    input(f"substr_mat = {substr_mat}/nfuzzy_mat = {fuzzy_mat}")
    matches = substr_mat + fuzzy_mat
    
    # 去重
    matches = list(set(matches))
    # 按长度排序
    matches = sorted(matches, key = lambda m: len(m))
    
    return matches