import os
from pyfiglet import Figlet
import sys
from prettytable import PrettyTable
        
''' 命令行打印，输入列表，依次打印每项。当列表项为以下值时不打印，执行对应功能：
/cs 清屏
/ps 打印“按下回车键继续”消息并等待用户操作
'''
def cli_print(cont: list = [""]):
    for row in cont:
        if row == "/cs":
            os.system('cls' if os.name == 'nt' else 'clear')
        elif row == "/ps":
            input("Press Enter to continue.\n")
        else:
            print(row)
       
''' 生成艺术字
通过这个查看已有字体样式：pyfiglet.FigletFont.getFonts()
'''
def artistic_font(text = "", ffont = "ansi_shadow"):
    f = Figlet(font = ffont)
    return f.renderText(text)

''' 退出命令行'''    
def cli_exit():
    sys.exit(0)
    
''' 生成表格
align为整个表的对齐方式，l: 左对齐, r: 右对齐, c: 居中
cont为表的主体内容，列表的每一项应当为一个列表，对应表格的一行；或者是字符串"/d"，表示添加分隔线'''
def cli_table(head: list = [], title: str = "", align: str = "l", cont: list = []):
    table = PrettyTable(head)
    if title:
        table.title = title
    table.align = align
    if cont:
        for row in cont:
            if row == "/d":
                table.add_divider()
            else:
                table.add_row(row)
    return table