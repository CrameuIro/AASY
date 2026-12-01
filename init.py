aasy_config = {
"cancel_code": "/e",
"src_yaml_path": "aasy_source.yaml",
"bad_yaml_path": "CORRUPTED_aasy_source.yaml",
"src_yaml_template": {'metadata': {'author': '', 'update_time': ''},
'category': ['ACGN', 'AppStores', 'EmulationTools', 'FileManagement', 'MediaEntertainment', 'Root & Modules', 'SocialCommunication', 'Study & Office', 'SystemCustomization', 'SystemTools', 'UtilityTools'], 'codetype': ['closed', 'open'], 'app': {}}
}

# 获取aasy配置
def get_aasy_config(key = ""):
    if key:
        return aasy_config[key]
    else:
        return aasy_config