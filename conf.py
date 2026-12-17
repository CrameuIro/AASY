aasy_config = {
"cancel_code": "/e", # cancel_code 不得包含大写字母
"src_yaml_path": "aasy_source.yaml",
"bad_yaml_path": "CORRUPTED_aasy_source.yaml",
"src_yaml_template": {
    'metadata': {'author': '', 'update_time': ''},
    'category': ['ACGN', 'AppStores', 'EmulationTools', 'FileManagement', 'MediaEntertainment', 'Root & Modules', 'SocialCommunication', 'Study & Office', 'SystemCustomization', 'SystemTools', 'UtilityTools'],
    'codetype': ['closed', 'open'],
    'url': ['f-droid', 'github', 'official'],
    'app': {}
    },
"plain_readme_path": "docs/plain_README.md"
}

# 获取aasy配置
def get_aasy_config(key = ""):
    if key:
        return aasy_config[key]
    else:
        return aasy_config