#!/usr/bin/env python3
"""
Simple DBMS - A lightweight SQL database management system
Supports basic SQL operations: CREATE TABLE, INSERT, SELECT, UPDATE, DELETE, DROP TABLE
"""

import json
import os
import re
from typing import Dict, List, Any, Optional
from datetime import datetime


class StorageManager:
    """Handles file-based storage for tables"""
    
    def __init__(self, db_dir: str = "database"):
        self.db_dir = db_dir
        if not os.path.exists(db_dir):
            os.makedirs(db_dir)
    
    def save_table(self, table_name: str, schema: Dict, data: List[Dict]):
        """Save table schema and data to file"""
        table_file = os.path.join(self.db_dir, f"{table_name}.json")
        table_data = {
            "schema": schema,
            "data": data,
            "created_at": datetime.now().isoformat()
        }
        with open(table_file, 'w') as f:
            json.dump(table_data, f, indent=2)
    
    def load_table(self, table_name: str) -> Optional[Dict]:
        """Load table schema and data from file"""
        table_file = os.path.join(self.db_dir, f"{table_name}.json")
        if not os.path.exists(table_file):
            return None
        with open(table_file, 'r') as f:
            return json.load(f)
    
    def table_exists(self, table_name: str) -> bool:
        """Check if table file exists"""
        table_file = os.path.join(self.db_dir, f"{table_name}.json")
        return os.path.exists(table_file)
    
    def delete_table(self, table_name: str) -> bool:
        """Delete table file"""
        table_file = os.path.join(self.db_dir, f"{table_name}.json")
        if os.path.exists(table_file):
            os.remove(table_file)
            return True
        return False
    
    def list_tables(self) -> List[str]:
        """List all tables in database"""
        tables = []
        for file in os.listdir(self.db_dir):
            if file.endswith('.json'):
                tables.append(file[:-5])  # Remove .json extension
        return tables


class SQLParser:
    """Simple SQL parser for basic SQL commands"""
    
    @staticmethod
    def parse_create_table(query: str) -> Dict:
        """Parse CREATE TABLE statement"""
        pattern = r'CREATE\s+TABLE\s+(\w+)\s*\((.*?)\)'
        match = re.search(pattern, query, re.IGNORECASE | re.DOTALL)
        if not match:
            raise ValueError("Invalid CREATE TABLE syntax")
        
        table_name = match.group(1)
        columns_str = match.group(2).strip()
        
        # Parse column definitions
        schema = {}
        for col_def in columns_str.split(','):
            col_def = col_def.strip()
            parts = col_def.split()
            col_name = parts[0]
            col_type = parts[1].upper() if len(parts) > 1 else 'TEXT'
            schema[col_name] = col_type
        
        return {"command": "CREATE_TABLE", "table": table_name, "schema": schema}
    
    @staticmethod
    def parse_insert(query: str) -> Dict:
        """Parse INSERT statement"""
        pattern = r'INSERT\s+INTO\s+(\w+)\s*\((.*?)\)\s*VALUES\s*\((.*?)\)'
        match = re.search(pattern, query, re.IGNORECASE | re.DOTALL)
        if not match:
            raise ValueError("Invalid INSERT syntax")
        
        table_name = match.group(1)
        columns = [c.strip() for c in match.group(2).split(',')]
        values_str = match.group(3).strip()
        
        # Parse values
        values = []
        in_quotes = False
        current = ""
        for char in values_str:
            if char == "'" or char == '"':
                in_quotes = not in_quotes
                current += char
            elif char == ',' and not in_quotes:
                values.append(current.strip())
                current = ""
            else:
                current += char
        if current:
            values.append(current.strip())
        
        # Clean values
        cleaned_values = []
        for v in values:
            v = v.strip()
            if v.startswith("'") and v.endswith("'"):
                cleaned_values.append(v[1:-1])
            elif v.startswith('"') and v.endswith('"'):
                cleaned_values.append(v[1:-1])
            else:
                # Try to convert to number
                try:
                    if '.' in v:
                        cleaned_values.append(float(v))
                    else:
                        cleaned_values.append(int(v))
                except ValueError:
                    cleaned_values.append(v)
        
        return {
            "command": "INSERT",
            "table": table_name,
            "columns": columns,
            "values": cleaned_values
        }
    
    @staticmethod
    def parse_select(query: str) -> Dict:
        """Parse SELECT statement"""
        # Extract SELECT columns
        select_match = re.search(r'SELECT\s+(.*?)\s+FROM', query, re.IGNORECASE)
        if not select_match:
            raise ValueError("Invalid SELECT syntax")
        
        columns_str = select_match.group(1).strip()
        columns = [c.strip() for c in columns_str.split(',')] if columns_str != '*' else ['*']
        
        # Extract table name
        from_match = re.search(r'FROM\s+(\w+)', query, re.IGNORECASE)
        if not from_match:
            raise ValueError("Invalid SELECT syntax - missing FROM clause")
        
        table_name = from_match.group(1)
        
        # Extract WHERE clause
        where_clause = None
        where_match = re.search(r'WHERE\s+(.*?)(?:\s+ORDER\s+BY|$)', query, re.IGNORECASE)
        if where_match:
            where_clause = where_match.group(1).strip()
        
        # Extract ORDER BY clause
        order_by = None
        order_match = re.search(r'ORDER\s+BY\s+(\w+)(?:\s+(ASC|DESC))?', query, re.IGNORECASE)
        if order_match:
            order_by = {
                "column": order_match.group(1),
                "direction": order_match.group(2).upper() if order_match.group(2) else "ASC"
            }
        
        return {
            "command": "SELECT",
            "columns": columns,
            "table": table_name,
            "where": where_clause,
            "order_by": order_by
        }
    
    @staticmethod
    def parse_update(query: str) -> Dict:
        """Parse UPDATE statement"""
        pattern = r'UPDATE\s+(\w+)\s+SET\s+(.*?)(?:\s+WHERE\s+(.*))?$'
        match = re.search(pattern, query, re.IGNORECASE | re.DOTALL)
        if not match:
            raise ValueError("Invalid UPDATE syntax")
        
        table_name = match.group(1)
        set_clause = match.group(2).strip()
        where_clause = match.group(3).strip() if match.group(3) else None
        
        # Parse SET clause
        updates = {}
        for assignment in set_clause.split(','):
            assignment = assignment.strip()
            if '=' in assignment:
                key, value = assignment.split('=', 1)
                key = key.strip()
                value = value.strip()
                # Remove quotes if present
                if (value.startswith("'") and value.endswith("'")) or (value.startswith('"') and value.endswith('"')):
                    value = value[1:-1]
                else:
                    try:
                        if '.' in value:
                            value = float(value)
                        else:
                            value = int(value)
                    except ValueError:
                        pass
                updates[key] = value
        
        return {
            "command": "UPDATE",
            "table": table_name,
            "updates": updates,
            "where": where_clause
        }
    
    @staticmethod
    def parse_delete(query: str) -> Dict:
        """Parse DELETE statement"""
        pattern = r'DELETE\s+FROM\s+(\w+)(?:\s+WHERE\s+(.*))?$'
        match = re.search(pattern, query, re.IGNORECASE | re.DOTALL)
        if not match:
            raise ValueError("Invalid DELETE syntax")
        
        table_name = match.group(1)
        where_clause = match.group(2).strip() if match.group(2) else None
        
        return {
            "command": "DELETE",
            "table": table_name,
            "where": where_clause
        }
    
    @staticmethod
    def parse_drop_table(query: str) -> Dict:
        """Parse DROP TABLE statement"""
        pattern = r'DROP\s+TABLE\s+(\w+)'
        match = re.search(pattern, query, re.IGNORECASE)
        if not match:
            raise ValueError("Invalid DROP TABLE syntax")
        
        return {"command": "DROP_TABLE", "table": match.group(1)}
    
    @staticmethod
    def parse(query: str) -> Dict:
        """Parse SQL query and return command dictionary"""
        query = query.strip()
        if not query:
            raise ValueError("Empty query")
        
        query_upper = query.upper()
        
        if query_upper.startswith('CREATE TABLE'):
            return SQLParser.parse_create_table(query)
        elif query_upper.startswith('INSERT INTO'):
            return SQLParser.parse_insert(query)
        elif query_upper.startswith('SELECT'):
            return SQLParser.parse_select(query)
        elif query_upper.startswith('UPDATE'):
            return SQLParser.parse_update(query)
        elif query_upper.startswith('DELETE FROM'):
            return SQLParser.parse_delete(query)
        elif query_upper.startswith('DROP TABLE'):
            return SQLParser.parse_drop_table(query)
        else:
            raise ValueError(f"Unsupported SQL command: {query.split()[0]}")


class DatabaseEngine:
    """Main database engine that executes SQL commands"""
    
    def __init__(self, db_dir: str = "database"):
        self.storage = StorageManager(db_dir)
        self.parser = SQLParser()
    
    def execute(self, query: str) -> Any:
        """Execute SQL query"""
        try:
            parsed = self.parser.parse(query)
            command = parsed["command"]
            
            if command == "CREATE_TABLE":
                return self._create_table(parsed)
            elif command == "INSERT":
                return self._insert(parsed)
            elif command == "SELECT":
                return self._select(parsed)
            elif command == "UPDATE":
                return self._update(parsed)
            elif command == "DELETE":
                return self._delete(parsed)
            elif command == "DROP_TABLE":
                return self._drop_table(parsed)
            else:
                raise ValueError(f"Unknown command: {command}")
        except Exception as e:
            return {"error": str(e)}
    
    def _create_table(self, parsed: Dict) -> Dict:
        """Create a new table"""
        table_name = parsed["table"]
        if self.storage.table_exists(table_name):
            return {"error": f"Table '{table_name}' already exists"}
        
        schema = parsed["schema"]
        self.storage.save_table(table_name, schema, [])
        return {"message": f"Table '{table_name}' created successfully"}
    
    def _insert(self, parsed: Dict) -> Dict:
        """Insert data into table"""
        table_name = parsed["table"]
        table_data = self.storage.load_table(table_name)
        if not table_data:
            return {"error": f"Table '{table_name}' does not exist"}
        
        schema = table_data["schema"]
        columns = parsed["columns"]
        values = parsed["values"]
        
        if len(columns) != len(values):
            return {"error": "Number of columns does not match number of values"}
        
        # Create row
        row = {}
        for col, val in zip(columns, values):
            if col not in schema:
                return {"error": f"Column '{col}' does not exist"}
            row[col] = val
        
        # Add missing columns with None
        for col in schema:
            if col not in row:
                row[col] = None
        
        table_data["data"].append(row)
        self.storage.save_table(table_name, schema, table_data["data"])
        return {"message": "Row inserted successfully"}
    
    def _select(self, parsed: Dict) -> Dict:
        """Select data from table"""
        table_name = parsed["table"]
        table_data = self.storage.load_table(table_name)
        if not table_data:
            return {"error": f"Table '{table_name}' does not exist"}
        
        data = table_data["data"]
        columns = parsed["columns"]
        where_clause = parsed["where"]
        order_by = parsed["order_by"]
        
        # Apply WHERE clause
        if where_clause:
            data = self._apply_where(data, where_clause)
        
        # Select columns
        if columns == ['*']:
            result = data
        else:
            result = []
            for row in data:
                new_row = {}
                for col in columns:
                    if col not in row:
                        return {"error": f"Column '{col}' does not exist"}
                    new_row[col] = row.get(col)
                result.append(new_row)
        
        # Apply ORDER BY
        if order_by:
            col = order_by["column"]
            reverse = order_by["direction"] == "DESC"
            result.sort(key=lambda x: x.get(col, 0), reverse=reverse)
        
        return {"data": result, "count": len(result)}
    
    def _apply_where(self, data: List[Dict], where_clause: str) -> List[Dict]:
        """Apply WHERE clause filtering"""
        # Simple WHERE clause parser (supports =, !=, <, >, <=, >=)
        operators = ['!=', '<=', '>=', '=', '<', '>']
        filtered = []
        
        for row in data:
            match = False
            for op in operators:
                if op in where_clause:
                    parts = where_clause.split(op, 1)
                    if len(parts) == 2:
                        col = parts[0].strip()
                        val = parts[1].strip()
                        
                        # Remove quotes
                        if (val.startswith("'") and val.endswith("'")) or (val.startswith('"') and val.endswith('"')):
                            val = val[1:-1]
                        else:
                            try:
                                if '.' in val:
                                    val = float(val)
                                else:
                                    val = int(val)
                            except ValueError:
                                pass
                        
                        row_val = row.get(col)
                        
                        if op == '=' and row_val == val:
                            match = True
                        elif op == '!=' and row_val != val:
                            match = True
                        elif op == '<' and row_val < val:
                            match = True
                        elif op == '>' and row_val > val:
                            match = True
                        elif op == '<=' and row_val <= val:
                            match = True
                        elif op == '>=' and row_val >= val:
                            match = True
                        break
            
            if match:
                filtered.append(row)
        
        return filtered
    
    def _update(self, parsed: Dict) -> Dict:
        """Update data in table"""
        table_name = parsed["table"]
        table_data = self.storage.load_table(table_name)
        if not table_data:
            return {"error": f"Table '{table_name}' does not exist"}
        
        updates = parsed["updates"]
        where_clause = parsed["where"]
        data = table_data["data"]
        
        updated_count = 0
        for row in data:
            should_update = True
            if where_clause:
                should_update = self._row_matches_where(row, where_clause)
            
            if should_update:
                for key, value in updates.items():
                    if key not in table_data["schema"]:
                        return {"error": f"Column '{key}' does not exist"}
                    row[key] = value
                updated_count += 1
        
        self.storage.save_table(table_name, table_data["schema"], data)
        return {"message": f"{updated_count} row(s) updated successfully"}
    
    def _row_matches_where(self, row: Dict, where_clause: str) -> bool:
        """Check if row matches WHERE clause"""
        operators = ['!=', '<=', '>=', '=', '<', '>']
        for op in operators:
            if op in where_clause:
                parts = where_clause.split(op, 1)
                if len(parts) == 2:
                    col = parts[0].strip()
                    val = parts[1].strip()
                    
                    if (val.startswith("'") and val.endswith("'")) or (val.startswith('"') and val.endswith('"')):
                        val = val[1:-1]
                    else:
                        try:
                            if '.' in val:
                                val = float(val)
                            else:
                                val = int(val)
                        except ValueError:
                            pass
                    
                    row_val = row.get(col)
                    
                    if op == '=' and row_val == val:
                        return True
                    elif op == '!=' and row_val != val:
                        return True
                    elif op == '<' and row_val < val:
                        return True
                    elif op == '>' and row_val > val:
                        return True
                    elif op == '<=' and row_val <= val:
                        return True
                    elif op == '>=' and row_val >= val:
                        return True
        return False
    
    def _delete(self, parsed: Dict) -> Dict:
        """Delete data from table"""
        table_name = parsed["table"]
        table_data = self.storage.load_table(table_name)
        if not table_data:
            return {"error": f"Table '{table_name}' does not exist"}
        
        where_clause = parsed["where"]
        data = table_data["data"]
        
        if not where_clause:
            return {"error": "DELETE without WHERE clause is not allowed for safety"}
        
        original_count = len(data)
        data = [row for row in data if not self._row_matches_where(row, where_clause)]
        deleted_count = original_count - len(data)
        
        self.storage.save_table(table_name, table_data["schema"], data)
        return {"message": f"{deleted_count} row(s) deleted successfully"}
    
    def _drop_table(self, parsed: Dict) -> Dict:
        """Drop a table"""
        table_name = parsed["table"]
        if not self.storage.table_exists(table_name):
            return {"error": f"Table '{table_name}' does not exist"}
        
        self.storage.delete_table(table_name)
        return {"message": f"Table '{table_name}' dropped successfully"}


def main():
    """Main CLI interface"""
    print("=" * 60)
    print("Simple DBMS - SQL Database Management System")
    print("=" * 60)
    print("Type 'HELP' for commands, 'EXIT' to quit")
    print("=" * 60)
    
    db = DatabaseEngine()
    
    while True:
        try:
            query = input("\nSQL> ").strip()
            
            if not query:
                continue
            
            if query.upper() == 'EXIT':
                print("Goodbye!")
                break
            
            if query.upper() == 'HELP':
                print("\nSupported SQL Commands:")
                print("  CREATE TABLE table_name (col1 TYPE, col2 TYPE, ...)")
                print("  INSERT INTO table_name (col1, col2, ...) VALUES (val1, val2, ...)")
                print("  SELECT * FROM table_name [WHERE condition] [ORDER BY col [ASC|DESC]]")
                print("  UPDATE table_name SET col1=val1, col2=val2 [WHERE condition]")
                print("  DELETE FROM table_name WHERE condition")
                print("  DROP TABLE table_name")
                print("\nSpecial Commands:")
                print("  HELP - Show this help message")
                print("  EXIT - Exit the program")
                continue
            
            result = db.execute(query)
            
            if "error" in result:
                print(f"ERROR: {result['error']}")
            elif "message" in result:
                print(result["message"])
            elif "data" in result:
                data = result["data"]
                if data:
                    # Print header
                    headers = list(data[0].keys())
                    print("\n" + " | ".join(headers))
                    print("-" * (len(" | ".join(headers))))
                    # Print rows
                    for row in data:
                        values = [str(row.get(h, "NULL")) for h in headers]
                        print(" | ".join(values))
                    print(f"\n({result['count']} row(s))")
                else:
                    print("(0 rows)")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"ERROR: {str(e)}")


if __name__ == "__main__":
    main()

