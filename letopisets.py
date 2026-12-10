
import sqlite3
from datetime import datetime, date
from pathlib import Path
from tqdm import tqdm

import info
from vseved import Vseved


class Letopisets:

    def __init__(self):
        self.db_path = "sp.sqlite3"

    # Получение списка всех атрибутов
    def get_columns(self):
        columns = []

        for name in dir(info):
            if name.startswith("get_"):
                func = getattr(info, name)

                for attr in func.attr:
                    if attr not in columns:
                        columns.append(attr)

        return columns

    # Получение метаданных одного файла
    def get_file_metadata(self, path):
        result = info.get_default(path)

        ext = Path(path).suffix.lower().lstrip(".")
        func_name = f"get_{ext}"

        func = getattr(info, func_name, info.get_unknown)

        try:
            metadata = func(path)
            result.update(metadata)

        except Exception as error:
            print(f"Ошибка обработки {path}: {error}")

        return result

    # Сбор метаданных всех файлов
    def collect(self, data_dir):
        records = []
        v = Vseved()

        for path in tqdm(v.provedi(data_dir)):
            metadata = self.get_file_metadata(path)
            records.append(metadata)

        return records

    # Подготовка значений для SQLite
    def prepare_value(self, value):
        if isinstance(value, datetime):
            return value.isoformat(sep=" ")

        if isinstance(value, date):
            return value.isoformat()

        if isinstance(value, list):
            return ", ".join(str(item) for item in value)

        return value

    # Сохранение метаданных в базу данных
    def save_to_db(self, records):
        columns = self.get_columns()

        con = sqlite3.connect(self.db_path)

        try:
            cur = con.cursor()
            cur.execute("BEGIN")

            # Удаляем старую таблицу
            cur.execute("DROP TABLE IF EXISTS letopis")

            # Создаём структуру новой таблицы
            column_definitions = []

            for column in columns:
                if column == "path":
                    column_definitions.append(
                        "path TEXT PRIMARY KEY"
                    )
                else:
                    column_definitions.append(column)

            cur.execute(
                f"CREATE TABLE letopis ({', '.join(column_definitions)})"
            )

            # Формируем SQL-запрос
            column_names = ", ".join(columns)
            placeholders = ", ".join(["?"] * len(columns))

            query = (
                f"INSERT OR REPLACE INTO letopis "
                f"({column_names}) VALUES ({placeholders})"
            )

            # Подготавливаем записи
            rows = []

            for record in records:
                row = []

                for column in columns:
                    value = record.get(column)
                    row.append(self.prepare_value(value))

                rows.append(row)

            # Записываем все данные
            cur.executemany(query, rows)

            con.commit()

        except Exception:
            con.rollback()
            raise

        finally:
            con.close()

        print(f"Сохранено в базе данных: {len(records)} файлов.")
