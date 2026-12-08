def create_meter():
    return []


def add_reading(readings, month, value):
    for item in readings:
        if item["month"] == month:
            raise ValueError(f"Показания за месяц '{month}' уже добавлены")
    if readings and value < readings[-1]["value"]:
        raise ValueError(
            f"Новое показание ({value}) не может быть меньше предыдущего ({readings[-1]['value']})"
        )
    readings.append({"month": month, "value": value})


def get_monthly_consumption(readings, month):
    for i, item in enumerate(readings):
        if item["month"] == month:
            if i == 0:
                return 0
            return item["value"] - readings[i - 1]["value"]
    raise ValueError(f"Месяц '{month}' не найден")


def get_average_consumption(readings):
    if len(readings) < 2:
        return 0.0
    consumptions = [
        readings[i]["value"] - readings[i - 1]["value"]
        for i in range(1, len(readings))
    ]
    return sum(consumptions) / len(consumptions)


def get_max_consumption_month(readings):
    if len(readings) < 2:
        return None
    max_month = readings[1]["month"]
    max_value = readings[1]["value"] - readings[0]["value"]
    for i in range(2, len(readings)):
        diff = readings[i]["value"] - readings[i - 1]["value"]
        if diff > max_value:
            max_value = diff
            max_month = readings[i]["month"]
    return max_month, max_value


def main():
    meter = create_meter()

    add_reading(meter, "Январь", 1200)
    add_reading(meter, "Февраль", 1380)
    add_reading(meter, "Март", 1610)
    add_reading(meter, "Апрель", 1750)

    print("Показания счётчика:")
    for record in meter:
        print(f"  {record['month']}: {record['value']} кВт·ч")

    try:
        add_reading(meter, "Май", 1700)
    except ValueError as error:
        print(f"\nОшибка при добавлении: {error}")

    march_consumption = get_monthly_consumption(meter, "Март")
    print(f"\nРасход за Март: {march_consumption} кВт·ч")

    avg_consumption = get_average_consumption(meter)
    print(f"Средний расход за месяц: {avg_consumption:.2f} кВт·ч")

    max_result = get_max_consumption_month(meter)
    if max_result:
        print(f"Месяц с максимальным расходом: {max_result[0]} ({max_result[1]} кВт·ч)")


if __name__ == "__main__":
    main()
