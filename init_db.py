import psycopg2
from psycopg2.sql import SQL
from dotenv import load_dotenv
import os

def init_database():
    # Load environment variables
    load_dotenv()
    conn_string = os.getenv("DATABASE_URL")
    
    try:
        # Connect to NeonDB
        conn = psycopg2.connect(conn_string)
        cursor = conn.cursor()
        
        # Enable pgvector extension
        cursor.execute("CREATE EXTENSION IF NOT EXISTS vector")
        
        # Create table with schema
        create_table_query = SQL("""
            CREATE TABLE IF NOT EXISTS bible_embeddings (
                id SERIAL PRIMARY KEY,
                book VARCHAR(50),
                chapter INTEGER,
                start_verse INTEGER,
                end_verse INTEGER,
                version VARCHAR(20),
                parent_document_id UUID,
                chunk_text TEXT,
                embedding VECTOR(384),
                tags VARCHAR[]
            )
        """)
        cursor.execute(create_table_query)
        
        conn.commit()
        print("Database initialized successfully!")
        
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    init_database()