from cli import cli_print, cli_exit, artistic_font
from manage import app_overview_page, app_search_page, app_add_page

# 主菜单
def main_menu():
    while True:
        cli_print(["/cs", artistic_font("AASY"), "1) App Overview", "2) Search Apps", "3) Add Apps", "0) Exit", ""])
        action = input().strip()
        cli_print(["/cs"])
        if action == "0":
            cli_exit()
        elif action == "1":
            app_overview_page()
        elif action == "2":
            app_search_page()
        elif action == "3":
            app_add_page()

if __name__ == '__main__':
    main_menu()