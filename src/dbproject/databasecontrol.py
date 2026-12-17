class DatabaseVersionControl:
    def __init__(self, conn):
        self.conn = conn
                
    def init_database(self):
        schema_list = [
            {"version": 1, "fn": self._schema_v1},
            {"version": 2, "fn": self._schema_v2},
            #{"version": 3, "fn": self._schema_v3}
        ]
        
        self._ensure_info_table_exists()
        current_version = self._get_version()
        
        for schema in schema_list:
            if current_version < schema["version"]:
                schema["fn"]()
                self._set_version(schema["version"])
        
    def _ensure_info_table_exists(self):
        with self.conn:
            self.conn.execute("""
            CREATE TABLE IF NOT EXISTS info (
                key TEXT PRIMARY KEY,
                value TEXT  
            )
        """)

    def _get_version(self):
        result = self.conn.execute(
            "SELECT value FROM info WHERE key = ?",
            ("current_version",)
        )
        row = result.fetchone()
        return int(row[0]) if row else 0

    def _set_version(self, version):
        self.conn.execute(
            "INSERT OR REPLACE INTO info (key, value) VALUES (?, ?)",
            ("current_version", str(version))    
        )
        self.conn.commit()
                
    # Migration functions for database versions
    def _schema_v1(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS tools (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_type TEXT,
                machine_name TEXT,
                manufacturer TEXT,
                model TEXT
            )
        """
        )
        self.conn.commit()

    # Added Materials table and material_group column to tools table
    def _schema_v2(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS materials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT,
                name TEXT
            )
        """
        )
        self.conn.execute(
        "ALTER TABLE tools ADD COLUMN material_group TEXT" 
        )
        self.conn.commit() 

    def _schema_v3(self):
        pass

class CRUD:
    def __init__(self, conn):
            self.conn = conn
    
    def create_row(self, table: str, data: dict):
        
        columns = ", ".join(f'"{column}"' for column in data.keys())
        
        values = tuple(data.values())
        
        with self.conn:
            self.conn.execute(
                f"INSERT INTO {table} ({columns}) VALUES ({', '.join(['?' for _ in values])})",
                values
            )

    def read_all(self, table: str):
        result = self.conn.execute(f"SELECT * FROM {table}")
        return result.fetchall()

    def read_row(self, table: str, row_id: str) -> list | None:
        result = self.conn.execute(
            f"SELECT * FROM {table} WHERE id = ?",
            (row_id,)
        )
        return result.fetchone()
    
    def read_cell(self, table: str, column: str, value: str, target_column: str):
        result = self.conn.execute(
            f"SELECT {target_column} FROM {table} WHERE {column} = ?",
            (value,)
        )
        return result.fetchall()
    
    def update_row(self, table: str, row_id: str, columns: list, values: list):
        columns_sql = ', '.join(
            [f"{column} = ?" for column in columns]
        )
        values.append(row_id)
        sql = f"UPDATE {table} SET {columns_sql} WHERE id = ?"
        
        with self.conn:
            self.conn.execute(sql, values)
        

    def delete(self, table: str, row_id: str):
        with self.conn:
            self.conn.execute(
                f"DELETE FROM {table} WHERE id = ?",
                (row_id,)
            )