import pyodbc

print("=" * 50)
print("Testing SQL Server Connection")
print("=" * 50)

# Connection string for Windows Authentication
connection_string = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=LAPTOP\\SQLEXPRESS;"
    "DATABASE=CRM_HCP;"
    "Trusted_Connection=yes;"
)

print(f"\nServer: LAPTOP\\SQLEXPRESS")
print(f"Database: CRM_HCP")
print(f"Auth: Windows Authentication")
print("\nConnecting...")

try:
    # Try to connect
    conn = pyodbc.connect(connection_string, timeout=10)
    print("✅ CONNECTION SUCCESSFUL!\n")
    
    # Get database info
    cursor = conn.cursor()
    
    # Check current database
    cursor.execute("SELECT DB_NAME()")
    db_name = cursor.fetchone()[0]
    print(f"Connected to database: {db_name}")
    
    # Check table exists
    cursor.execute("SELECT COUNT(*) FROM interactions")
    count = cursor.fetchone()[0]
    print(f"Records in interactions table: {count}")
    
    # Show data
    cursor.execute("SELECT id, hcp_name, summary FROM interactions")
    rows = cursor.fetchall()
    
    print("\n📋 Current records:")
    for row in rows:
        print(f"   ID: {row[0]}, Doctor: {row[1]}, Summary: {row[2]}")
    
    conn.close()
    print("\n✅ Database is ready to use!")
    
except pyodbc.OperationalError as e:
    print(f"\n❌ CONNECTION FAILED!")
    print(f"Error: {e}")
    print("\nPossible fixes:")
    print("1. Make sure SQL Server is running")
    print("2. Check if database 'CRM_HCP' exists")
    print("3. Verify ODBC Driver 17 is installed")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")