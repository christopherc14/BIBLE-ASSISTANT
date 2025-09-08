import pandas as pd
import psycopg2
from psycopg2.extras import execute_batch
import ast
from dotenv import load_dotenv
import os

def insert_embeddings():
    try:
        # Load environment variables
        load_dotenv()
        conn_string = os.getenv("DATABASE_URL")
        if not conn_string:
            raise ValueError("DATABASE_URL not found in .env file")
        
        # Load CSV
        df = pd.read_csv("bible_embeddings.csv")
        print(f"Loaded {len(df)} rows from bible_embeddings.csv")
        
        # Connect to NeonDB
        conn = psycopg2.connect(conn_string)
        cursor = conn.cursor()
        
        # Prepare insert query
        query = """
            INSERT INTO bible_embeddings (
                book, chapter, start_verse, end_verse, version,
                parent_document_id, chunk_text, tags, embedding
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        # Convert data to tuples
        data = []
        for _, row in df.iterrows():
            try:
                # Parse embedding as list
                embedding = ast.literal_eval(row['embedding'])
                # Ensure tags is a list
                tags = ast.literal_eval(row['tags']) if isinstance(row['tags'], str) else row['tags']
                data.append((
                    row['book'],
                    row['chapter'],
                    row['start_verse'],
                    row['end_verse'],
                    row['version'],
                    row['parent_document_id'],
                    row['chunk_text'],
                    tags,
                    embedding
                ))
            except (ValueError, SyntaxError) as e:
                print(f"Error parsing row {row.name}: {e}")
                continue
        
        # Batch insert
        execute_batch(cursor, query, data, page_size=1000)
        
        # Commit
        conn.commit()
        print(f"Inserted {len(data)} rows into bible_embeddings")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"Error inserting data: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        raise

if __name__ == "__main__":
    insert_embeddings()