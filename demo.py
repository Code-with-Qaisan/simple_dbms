#!/usr/bin/env python3
"""
Demo script showing how to use the DBMS programmatically
"""

from dbms import DatabaseEngine

def main():
    # Create database instance
    db = DatabaseEngine()
    
    print("=== Simple DBMS Demo ===\n")
    
    # Create a table
    print("1. Creating 'employees' table...")
    result = db.execute("""
        CREATE TABLE employees (
            id INTEGER,
            name TEXT,
            age INTEGER,
            salary REAL,
            department TEXT
        )
    """)
    print(f"   {result.get('message', result.get('error'))}\n")
    
    # Insert some data
    print("2. Inserting employee records...")
    employees = [
        (1, "Alice Johnson", 28, 75000.0, "Engineering"),
        (2, "Bob Smith", 35, 85000.0, "Marketing"),
        (3, "Charlie Brown", 42, 95000.0, "Engineering"),
        (4, "Diana Prince", 29, 70000.0, "HR"),
        (5, "Eve Wilson", 31, 80000.0, "Marketing")
    ]
    
    for emp in employees:
        result = db.execute(f"""
            INSERT INTO employees (id, name, age, salary, department)
            VALUES ({emp[0]}, '{emp[1]}', {emp[2]}, {emp[3]}, '{emp[4]}')
        """)
        print(f"   Inserted: {emp[1]}")
    print()
    
    # Select all employees
    print("3. Selecting all employees:")
    result = db.execute("SELECT * FROM employees")
    if "data" in result:
        for row in result["data"]:
            print(f"   {row}")
    print()
    
    # Select with WHERE clause
    print("4. Employees in Engineering department:")
    result = db.execute("SELECT name, salary FROM employees WHERE department = 'Engineering'")
    if "data" in result:
        for row in result["data"]:
            print(f"   {row['name']}: ${row['salary']:,.2f}")
    print()
    
    # Select with ORDER BY
    print("5. Employees sorted by salary (descending):")
    result = db.execute("SELECT name, salary FROM employees ORDER BY salary DESC")
    if "data" in result:
        for row in result["data"]:
            print(f"   {row['name']}: ${row['salary']:,.2f}")
    print()
    
    # Update
    print("6. Giving Alice a raise...")
    result = db.execute("UPDATE employees SET salary = 80000.0 WHERE name = 'Alice Johnson'")
    print(f"   {result.get('message', result.get('error'))}\n")
    
    # Verify update
    print("7. Alice's updated record:")
    result = db.execute("SELECT * FROM employees WHERE name = 'Alice Johnson'")
    if "data" in result:
        for row in result["data"]:
            print(f"   {row}\n")
    
    # Delete
    print("8. Removing employee with id 4...")
    result = db.execute("DELETE FROM employees WHERE id = 4")
    print(f"   {result.get('message', result.get('error'))}\n")
    
    # Final count
    print("9. Final employee count:")
    result = db.execute("SELECT * FROM employees")
    print(f"   Total employees: {result.get('count', 0)}\n")
    
    print("=== Demo Complete ===")
    print("\nNote: All data is stored in the 'database/' directory")

if __name__ == "__main__":
    main()

