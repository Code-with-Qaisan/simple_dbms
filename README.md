# Simple DBMS - SQL Database Management System

A lightweight, file-based SQL database management system written in Python. This project demonstrates core database concepts including SQL parsing, data storage, and query execution.

## Features

- ✅ **CREATE TABLE** - Define table schemas with column types
- ✅ **INSERT** - Add data to tables
- ✅ **SELECT** - Query data with WHERE and ORDER BY clauses
- ✅ **UPDATE** - Modify existing records
- ✅ **DELETE** - Remove records (with WHERE clause for safety)
- ✅ **DROP TABLE** - Remove tables
- ✅ File-based storage (JSON format)
- ✅ Interactive CLI interface

## Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd DBMS
```

2. Make sure you have Python 3.6+ installed:
```bash
python --version
```

3. Run the database:
```bash
python dbms.py
```

## Usage

### Starting the Database

```bash
python dbms.py
```

### Example SQL Commands

#### Create a Table
```sql
CREATE TABLE students (id INTEGER, name TEXT, age INTEGER, grade REAL)
```

#### Insert Data
```sql
INSERT INTO students (id, name, age, grade) VALUES (1, 'Alice', 20, 85.5)
INSERT INTO students (id, name, age, grade) VALUES (2, 'Bob', 21, 90.0)
INSERT INTO students (id, name, age, grade) VALUES (3, 'Charlie', 19, 78.5)
```

#### Select Data
```sql
SELECT * FROM students
SELECT name, grade FROM students WHERE age > 19
SELECT * FROM students ORDER BY grade DESC
```

#### Update Data
```sql
UPDATE students SET grade = 95.0 WHERE name = 'Alice'
UPDATE students SET age = 22 WHERE id = 2
```

#### Delete Data
```sql
DELETE FROM students WHERE id = 3
```

#### Drop Table
```sql
DROP TABLE students
```

## Project Structure

```
DBMS/
├── dbms.py          # Main database engine and CLI
├── database/        # Storage directory (created automatically)
│   └── *.json      # Table files
├── README.md        # This file
├── requirements.txt # Python dependencies
└── .gitignore      # Git ignore file
```

## How It Works

1. **SQL Parser**: Parses SQL queries using regular expressions
2. **Storage Manager**: Handles file-based storage using JSON format
3. **Database Engine**: Executes parsed queries and manages data operations
4. **CLI Interface**: Provides an interactive command-line interface

## Supported Data Types

- `INTEGER` - Whole numbers
- `REAL` - Floating point numbers
- `TEXT` - Strings

## Limitations

- Basic SQL parser (not a full SQL implementation)
- No JOIN operations
- No transactions or rollback
- No indexes (full table scans)
- Single database instance
- No user authentication

## Example Session

```
SQL> CREATE TABLE products (id INTEGER, name TEXT, price REAL)
Table 'products' created successfully

SQL> INSERT INTO products (id, name, price) VALUES (1, 'Laptop', 999.99)
Row inserted successfully

SQL> INSERT INTO products (id, name, price) VALUES (2, 'Mouse', 29.99)
Row inserted successfully

SQL> SELECT * FROM products
id | name | price
------------------------
1 | Laptop | 999.99
2 | Mouse | 29.99

(2 row(s))

SQL> SELECT name, price FROM products WHERE price > 50
name | price
---------------
Laptop | 999.99

(1 row(s))
```

## Contributing

Feel free to fork this project and add features like:
- JOIN operations
- Indexes for faster queries
- Transaction support
- Multiple databases
- Better error handling
- SQL injection prevention

## License

This project is open source and available for educational purposes.

## Author

Created as a DBMS project for GitHub.

