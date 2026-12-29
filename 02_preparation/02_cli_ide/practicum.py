"""Проверка работы PrettyTable на учебных данных."""
from prettytable import PrettyTable

table = PrettyTable(["Захваты", "Попытки", "Доля, %"])
for count, total in [(0, 10), (5, 10), (10, 10)]:
    table.add_row([count, total, round(100 * count / total)])
print(table)
