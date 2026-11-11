from sqlalchemy import inspect
from backend.database import engine

inspector = inspect(engine)

for table in inspector.get_table_names():
    print(f"\nTABLE: {table}")

    columns = inspector.get_columns(table)
    for column in columns:
        required = "Required" if not column["nullable"] else "Optional"
        print(f" Column: {column['name']} ({required})")

    foreign_keys = inspector.get_foreign_keys(table)
    for fk in foreign_keys:
        print(
            f" Foreign key: {fk['constrained_columns']}"
            f"-> {fk['referred_table']}"
        )

    unique_constraints = inspector.get_unique_constraints(table)
    for constraint in unique_constraints:
        print(f" Unique: {constraint['column_names']}")

print("\nUNIQUE INDEXES:")

for table in inspector.get_table_names():
    for index in inspector.get_indexes(table):
        if index["unique"]:
            print(f"{table}: {index['column_names']}")