import psycopg2
from dotenv import load_dotenv
import os

def create_hnsw_index():
    try:
        # Load environment variables
        load_dotenv()
        conn_string = os.getenv("DATABASE_URL")
        if not conn_string:
            raise ValueError("DATABASE_URL not found in .env file")
        
        # Connect to NeonDB
        conn = psycopg2.connect(conn_string)
        cursor = conn.cursor()
        
        # Create HNSW index
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS bible_embeddings_hnsw_idx
            ON bible_embeddings
            USING hnsw (embedding vector_cosine_ops)
            WITH (m = 16, ef_construction = 64)
        """)
        
        # Commit
        conn.commit()
        print("Created HNSW index on embedding column")
        
        # Verify index creation
        cursor.execute("""
            SELECT indexname, indexdef 
            FROM pg_indexes 
            WHERE tablename = 'bible_embeddings' 
            AND indexname = 'bible_embeddings_hnsw_idx'
        """)
        index_info = cursor.fetchone()
        if index_info:
            print(f"Index verified: {index_info[0]} - {index_info[1]}")
        else:
            print("Warning: Index not found")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"Error creating index: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        raise

if __name__ == "__main__":
    create_hnsw_index()