import asyncpg
import os
from typing import List, Dict, Any
import json

class MCPDatabaseTools:
    def __init__(self):
        self.connection = None
    
    async def connect(self):
        """Connect to the database"""
        try:
            self.connection = await asyncpg.connect(
                host=os.getenv("DB_HOST"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD"),
                database=os.getenv("DB_NAME")
            )
            return True
        except Exception as e:
            print(f"Database connection error: {e}")
            return False
    
    async def get_schema(self) -> Dict[str, Any]:
        """Get database schema"""
        try:
            if not self.connection:
                await self.connect()
            
            # Get tables
            tables_query = """
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """
            tables = await self.connection.fetch(tables_query)
            
            schema = {"tables": []}
            
            for table in tables:
                table_name = table['table_name']
                
                # Get columns for each table
                columns_query = """
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_name = $1
                """
                columns = await self.connection.fetch(columns_query, table_name)
                
                table_info = {
                    "name": table_name,
                    "columns": [
                        {
                            "name": col['column_name'],
                            "type": col['data_type'],
                            "nullable": col['is_nullable'] == 'YES'
                        }
                        for col in columns
                    ]
                }
                schema["tables"].append(table_info)
            
            return schema
            
        except Exception as e:
            return {"error": str(e)}
    
    async def read_query(self, query: str) -> List[Dict[str, Any]]:
        """Execute a SELECT query"""
        try:
            if not self.connection:
                await self.connect()
            
            # Validate it's a SELECT query
            if not query.strip().upper().startswith('SELECT'):
                return [{"error": "Only SELECT queries are allowed"}]
            
            result = await self.connection.fetch(query)
            return [dict(row) for row in result]
            
        except Exception as e:
            return [{"error": str(e)}]
    
    async def close(self):
        """Close database connection"""
        if self.connection:
            await self.connection.close()