class MeterReading:
    def __init__(self, month, value):
        self.month = month
        self.value = value


class ElectricityMeter:
    def __init__(self):
        self._readings = []

    def add_reading(self, month, value):
        for item in self._readings:
            if item.month == month:
                raise ValueError(f"Показания за месяц '{month}' уже добавлены")
        if self._readings and value < self._readings[-1].value:
            raise ValueError(
                f"Новое показание ({value}) не может быть меньше предыдущего ({self._readings[-1].value})"
            )
        self._readings.append(MeterReading(month, value))

    def get_monthly_consumption(self, month):
        for i, item in enumerate(self._readings):
            if item.month == month:
                if i == 0:
                    return 0
                return item.value - self._readings[i - 1].value
        raise ValueError(f"Месяц '{month}' не найден")

    def get_average_consumption(self):
        if len(self._readings) < 2:
            return 0.0
        consumptions = [
            self._readings[i].value - self._readings[i - 1].value
            for i in range(1, len(self._readings))
        ]
        return sum(consumptions) / len(consumptions)

    def get_max_consumption_month(self):
        if len(self._readings) < 2:
            return None
        max_month = self._readings[1].month
        max_value = self._readings[1].value - self._readings[0].value
        for i in range(2, len(self._readings)):
            diff = self._readings[i].value - self._readings[i - 1].value
            if diff > max_value:
                max_value = diff
                max_month = self._readings[i].month
        return max_month, max_value

    def get_all_readings(self):
        return list(self._readings)


def main():
    meter = ElectricityMeter()

    meter.add_reading("Январь", 1200)
    meter.add_reading("Февраль", 1380)
    meter.add_reading("Март", 1610)
    meter.add_reading("Апрель", 1750)

    print("Показания счётчика:")
    for record in meter.get_all_readings():
        print(f"  {record.month}: {record.value} кВт·ч")

    try:
        meter.add_reading("Май", 1700)
    except ValueError as error:
        print(f"\nОшибка при добавлении: {error}")

    march_consumption = meter.get_monthly_consumption("Март")
    print(f"\nРасход за Март: {march_consumption} кВт·ч")

    avg_consumption = meter.get_average_consumption()
    print(f"Средний расход за месяц: {avg_consumption:.2f} кВт·ч")

    max_result = meter.get_max_consumption_month()
    if max_result:
        print(f"Месяц с максимальным расходом: {max_result[0]} ({max_result[1]} кВт·ч)")


if __name__ == "__main__":
    main()
