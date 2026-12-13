from cli import cli_print, cli_exit, artistic_font
from manage import manage_init

# 主菜单
def main_menu():
    while True:
        cli_print([
            "/cs",
            artistic_font("AASY"),
            "1) App Overview",
            "2) Search Apps",
            "3) Add Apps",
            "0) Exit",
            ""
            ])
        try:
            act = int(input().strip())
        except Exception:
            continue
        
        cli_print(["/cs"])
        if act == 0:
            cli_exit()
        # 应用管理功能
        elif act in [1, 2, 3]:
            manage_init(act)

if __name__ == '__main__':
    main_menu()