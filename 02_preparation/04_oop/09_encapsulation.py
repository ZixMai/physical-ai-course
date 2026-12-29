class Employee:
    vacation_days = 28

    def __init__(self, first_name, second_name, gender):
        self.first_name = first_name
        self.second_name = second_name
        self.gender = gender
        self.remaining_vacation_days = self.vacation_days

        self._employee_id = self.__generate_employee_id()

    def __generate_employee_id(self):
        return hash(self.first_name + self.second_name + self.gender)

    def consume_vacation(self, days):
        self.remaining_vacation_days -= days

    def get_vacation_details(self):
        return f'Остаток отпускных дней: {self.remaining_vacation_days}.'


class FullTimeEmployee(Employee):
    def __init__(self, first_name, second_name, gender, salary):
        super().__init__(first_name, second_name, gender)
        self.__salary = salary

    def __get_vacation_salary(self):
        return self.__salary * 0.8

    def get_unpaid_vacation(self, start_date, days):
        return (f'Начало неоплачиваемого отпуска: {start_date}, '
                f'продолжительность: {days} дней.')


class PartTimeEmployee(Employee):
    vacation_days = 14


full_time_employee = FullTimeEmployee('Роберт', 'Крузо', 'м', 50000)
print(full_time_employee.get_unpaid_vacation('2023-07-01', 5))
part_time_employee = PartTimeEmployee('Алёна', 'Пятницкая', 'ж')
part_time_employee.consume_vacation(3)
print(part_time_employee.get_vacation_details())
