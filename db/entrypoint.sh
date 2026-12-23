#!/bin/bash
set -e

# اجرای SQL Server در پس‌زمینه
/opt/mssql/bin/sqlservr &
SQLSERVER_PID=$!

# منتظر ماندن تا SQL Server آماده بشه
echo "Waiting for SQL Server to be ready..."
for i in {1..60}; do
    if /opt/mssql-tools/bin/sqlcmd -S localhost -U sa -P "$MSSQL_SA_PASSWORD" -Q "SELECT 1" > /dev/null 2>&1; then
        echo "SQL Server is ready!"
        break
    fi
    echo "Waiting... ($i/60)"
    sleep 2
done

# اجرای اسکریپت init.sql
echo "Running init.sql..."
/opt/mssql-tools/bin/sqlcmd -S localhost -U sa -P "$MSSQL_SA_PASSWORD" -i /docker-entrypoint-initdb.d/init.sql
echo "init.sql completed!"

# منتظر ماندن برای پروسه SQL Server
wait $SQLSERVER_PID