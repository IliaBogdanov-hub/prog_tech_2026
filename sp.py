
from IPython import embed
import pandas as pd
from time import time

import settings
from intro import intro
from letopisets import Letopisets


start = time()

intro()

# Создаём Летописца
letopisets = Letopisets()

# Получаем список атрибутов
columns = letopisets.get_columns()
print(columns)

# Собираем метаданные
records = letopisets.collect(settings.DATADIR)

# Сохраняем метаданные в SQLite
letopisets.save_to_db(records)

# Формируем DataFrame
df = pd.DataFrame(records, columns=columns)

for _, row in df.iterrows():
    print("\n")
    print(f"Файл: {row['path']}")
    print(row.dropna().to_string())

print(f"Итого обработано: {len(records)} файлов.")
print(f"Время работы: {time()-start} секунд.")

embed()